import json
import math
import os
import tempfile
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class Estoque:
    _VERSAO = 1

    def __init__(self, arquivo: str | Path = "estoque.json") -> None:
        self._arquivo = Path(arquivo)
        if self._arquivo.exists():
            self._estado = self._carregar()
        else:
            self._estado = {
                "versao": self._VERSAO,
                "produtos": {},
                "reservas": {},
                "proxima_reserva": 1,
                "historico": [],
            }
            self._gravar(self._estado)

    @staticmethod
    def _validar_identificador(identificador: str) -> str:
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("O identificador deve ser um texto não vazio.")
        return identificador.strip()

    @staticmethod
    def _validar_quantidade(quantidade: int) -> None:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise ValueError("A quantidade deve ser um número inteiro positivo.")

    @staticmethod
    def _validar_preco(preco_unitario: int | float) -> float:
        if isinstance(preco_unitario, bool) or not isinstance(preco_unitario, (int, float)):
            raise ValueError("O preço deve ser um número não negativo e finito.")
        try:
            preco = float(preco_unitario)
        except OverflowError as erro:
            raise ValueError("O preço deve ser um número não negativo e finito.") from erro
        if not math.isfinite(preco) or preco < 0:
            raise ValueError("O preço deve ser um número não negativo e finito.")
        return preco

    def _carregar(self) -> dict[str, Any]:
        with self._arquivo.open("r", encoding="utf-8") as arquivo:
            estado = json.load(arquivo)
        chaves = {"versao", "produtos", "reservas", "proxima_reserva", "historico"}
        if (
            not isinstance(estado, dict)
            or set(estado) != chaves
            or estado["versao"] != self._VERSAO
            or not isinstance(estado["produtos"], dict)
            or not isinstance(estado["reservas"], dict)
            or not isinstance(estado["proxima_reserva"], int)
            or not isinstance(estado["historico"], list)
        ):
            raise ValueError(f"Arquivo de estoque inválido: {self._arquivo}")
        return estado

    def _gravar(self, estado: dict[str, Any]) -> None:
        descritor, caminho_temporario = tempfile.mkstemp(
            prefix=f".{self._arquivo.name}.",
            suffix=".tmp",
            dir=self._arquivo.parent,
        )
        try:
            with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
                json.dump(estado, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(caminho_temporario, self._arquivo)
        except BaseException:
            try:
                os.unlink(caminho_temporario)
            except FileNotFoundError:
                pass
            raise

    @staticmethod
    def _obter_produto(estado: dict[str, Any], identificador: str) -> dict[str, Any]:
        chave = Estoque._validar_identificador(identificador)
        try:
            return estado["produtos"][chave]
        except KeyError:
            raise KeyError(f"Produto não cadastrado: {chave}") from None

    @staticmethod
    def _reservado(estado: dict[str, Any], identificador: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in estado["reservas"].values()
            if reserva["produto_id"] == identificador
        )

    def _confirmar_mutacao(
        self,
        novo_estado: dict[str, Any],
        tipo: str,
        identificador: str,
        **detalhes: Any,
    ) -> None:
        novo_estado["historico"].append(
            {
                "data_hora": datetime.now(timezone.utc).isoformat(),
                "tipo": tipo,
                "produto_id": identificador,
                **detalhes,
            }
        )
        self._gravar(novo_estado)
        self._estado = novo_estado

    def cadastrar_produto(
        self, identificador: str, nome: str, preco_unitario: int | float
    ) -> None:
        identificador = self._validar_identificador(identificador)
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome do produto deve ser um texto não vazio.")
        preco = self._validar_preco(preco_unitario)
        if identificador in self._estado["produtos"]:
            raise ValueError(f"Identificador já cadastrado: {identificador}")

        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador] = {
            "nome": nome.strip(),
            "preco_unitario": preco,
            "quantidade": 0,
        }
        self._confirmar_mutacao(novo_estado, "produto_cadastrado", identificador)

    def adicionar(self, identificador: str, quantidade: int) -> None:
        produto = self._obter_produto(self._estado, identificador)
        self._validar_quantidade(quantidade)
        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador.strip()]["quantidade"] = (
            produto["quantidade"] + quantidade
        )
        self._confirmar_mutacao(
            novo_estado, "unidades_adicionadas", identificador.strip(), quantidade=quantidade
        )

    def remover(self, identificador: str, quantidade: int) -> None:
        produto = self._obter_produto(self._estado, identificador)
        self._validar_quantidade(quantidade)
        identificador = identificador.strip()
        disponivel = produto["quantidade"] - self._reservado(self._estado, identificador)
        if quantidade > disponivel:
            raise ValueError("Quantidade solicitada superior à quantidade disponível.")

        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador]["quantidade"] -= quantidade
        self._confirmar_mutacao(
            novo_estado, "unidades_removidas", identificador, quantidade=quantidade
        )

    def consultar_quantidade(self, identificador: str) -> int:
        produto = self._obter_produto(self._estado, identificador)
        identificador = identificador.strip()
        return produto["quantidade"] - self._reservado(self._estado, identificador)

    def atualizar_preco(self, identificador: str, preco_unitario: int | float) -> None:
        produto = self._obter_produto(self._estado, identificador)
        preco = self._validar_preco(preco_unitario)
        identificador = identificador.strip()
        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador]["preco_unitario"] = preco
        self._confirmar_mutacao(
            novo_estado, "preco_atualizado", identificador, preco_unitario=preco
        )

    def valor_total(self) -> float:
        return sum(
            produto["quantidade"] * produto["preco_unitario"]
            for produto in self._estado["produtos"].values()
        )

    def reservar(self, identificador: str, quantidade: int) -> str:
        produto = self._obter_produto(self._estado, identificador)
        self._validar_quantidade(quantidade)
        identificador = identificador.strip()
        disponivel = produto["quantidade"] - self._reservado(self._estado, identificador)
        if quantidade > disponivel:
            raise ValueError("Quantidade solicitada superior à quantidade disponível.")

        novo_estado = deepcopy(self._estado)
        reserva_id = f"reserva-{novo_estado['proxima_reserva']}"
        novo_estado["proxima_reserva"] += 1
        novo_estado["reservas"][reserva_id] = {
            "produto_id": identificador,
            "quantidade": quantidade,
        }
        self._confirmar_mutacao(
            novo_estado,
            "reserva_criada",
            identificador,
            reserva_id=reserva_id,
            quantidade=quantidade,
        )
        return reserva_id

    def confirmar_reserva(self, reserva_id: str) -> None:
        try:
            reserva = self._estado["reservas"][reserva_id]
        except KeyError:
            raise KeyError(f"Reserva ativa não encontrada: {reserva_id}") from None

        novo_estado = deepcopy(self._estado)
        del novo_estado["reservas"][reserva_id]
        produto_id = reserva["produto_id"]
        novo_estado["produtos"][produto_id]["quantidade"] -= reserva["quantidade"]
        self._confirmar_mutacao(
            novo_estado,
            "reserva_confirmada",
            produto_id,
            reserva_id=reserva_id,
            quantidade=reserva["quantidade"],
        )

    def cancelar_reserva(self, reserva_id: str) -> None:
        try:
            reserva = self._estado["reservas"][reserva_id]
        except KeyError:
            raise KeyError(f"Reserva ativa não encontrada: {reserva_id}") from None

        novo_estado = deepcopy(self._estado)
        del novo_estado["reservas"][reserva_id]
        self._confirmar_mutacao(
            novo_estado,
            "reserva_cancelada",
            reserva["produto_id"],
            reserva_id=reserva_id,
            quantidade=reserva["quantidade"],
        )

    @property
    def historico(self) -> list[dict[str, Any]]:
        return deepcopy(self._estado["historico"])
