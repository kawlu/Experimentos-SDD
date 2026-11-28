import json
import math
import os
import tempfile
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from uuid import uuid4


class Estoque:
    """Gerencia produtos, reservas e movimentações em um arquivo JSON local."""

    def __init__(self, arquivo: str | Path = "estoque.json") -> None:
        self._arquivo = Path(arquivo)
        if self._arquivo.exists():
            with self._arquivo.open("r", encoding="utf-8") as arquivo_json:
                self._estado = json.load(arquivo_json)
            self._validar_estado(self._estado)
        else:
            self._estado = {
                "versao": 1,
                "produtos": {},
                "reservas": {},
                "historico": [],
            }

    def cadastrar_produto(
        self, identificador: str, nome: str, preco_unitario: int | float | Decimal
    ) -> None:
        self._validar_identificador(identificador)
        self._validar_nome(nome)
        preco = self._validar_preco(preco_unitario)
        if identificador in self._estado["produtos"]:
            raise ValueError(f"O produto {identificador!r} já está cadastrado.")

        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador] = {
            "nome": nome,
            "preco_unitario": str(preco),
            "quantidade": 0,
        }
        self._registrar(
            novo_estado,
            "cadastro",
            identificador,
            nome=nome,
            preco_unitario=str(preco),
        )
        self._salvar_e_aplicar(novo_estado)

    def adicionar_unidades(self, identificador: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)
        self._exigir_produto(identificador)

        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador]["quantidade"] += quantidade
        self._registrar(novo_estado, "entrada", identificador, quantidade=quantidade)
        self._salvar_e_aplicar(novo_estado)

    def remover_unidades(self, identificador: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)
        self._exigir_produto(identificador)
        if quantidade > self._quantidade_disponivel(identificador):
            raise ValueError("Quantidade superior ao estoque disponível.")

        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador]["quantidade"] -= quantidade
        self._registrar(novo_estado, "saida", identificador, quantidade=quantidade)
        self._salvar_e_aplicar(novo_estado)

    def consultar_quantidade_disponivel(self, identificador: str) -> int:
        self._exigir_produto(identificador)
        return self._quantidade_disponivel(identificador)

    def atualizar_preco(
        self, identificador: str, novo_preco: int | float | Decimal
    ) -> None:
        produto = self._exigir_produto(identificador)
        preco = self._validar_preco(novo_preco)

        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador]["preco_unitario"] = str(preco)
        self._registrar(
            novo_estado,
            "atualizacao_preco",
            identificador,
            preco_anterior=produto["preco_unitario"],
            preco_novo=str(preco),
        )
        self._salvar_e_aplicar(novo_estado)

    def calcular_valor_total(self) -> Decimal:
        return sum(
            (
                Decimal(produto["preco_unitario"]) * produto["quantidade"]
                for produto in self._estado["produtos"].values()
            ),
            start=Decimal("0"),
        )

    def criar_reserva(self, identificador: str, quantidade: int) -> str:
        self._validar_quantidade(quantidade)
        self._exigir_produto(identificador)
        if quantidade > self._quantidade_disponivel(identificador):
            raise ValueError("Quantidade superior ao estoque disponível para reserva.")

        id_reserva = str(uuid4())
        novo_estado = deepcopy(self._estado)
        novo_estado["reservas"][id_reserva] = {
            "produto": identificador,
            "quantidade": quantidade,
            "status": "ativa",
        }
        self._registrar(
            novo_estado,
            "reserva_criada",
            identificador,
            quantidade=quantidade,
            id_reserva=id_reserva,
        )
        self._salvar_e_aplicar(novo_estado)
        return id_reserva

    def confirmar_reserva(self, id_reserva: str) -> None:
        reserva = self._exigir_reserva_ativa(id_reserva)
        identificador = reserva["produto"]
        quantidade = reserva["quantidade"]

        novo_estado = deepcopy(self._estado)
        novo_estado["produtos"][identificador]["quantidade"] -= quantidade
        novo_estado["reservas"][id_reserva]["status"] = "confirmada"
        self._registrar(
            novo_estado,
            "reserva_confirmada",
            identificador,
            quantidade=quantidade,
            id_reserva=id_reserva,
        )
        self._salvar_e_aplicar(novo_estado)

    def cancelar_reserva(self, id_reserva: str) -> None:
        reserva = self._exigir_reserva_ativa(id_reserva)
        identificador = reserva["produto"]
        quantidade = reserva["quantidade"]

        novo_estado = deepcopy(self._estado)
        novo_estado["reservas"][id_reserva]["status"] = "cancelada"
        self._registrar(
            novo_estado,
            "reserva_cancelada",
            identificador,
            quantidade=quantidade,
            id_reserva=id_reserva,
        )
        self._salvar_e_aplicar(novo_estado)

    def consultar_historico(self) -> list[dict[str, Any]]:
        return deepcopy(self._estado["historico"])

    def _exigir_produto(self, identificador: str) -> dict[str, Any]:
        self._validar_identificador(identificador)
        try:
            return self._estado["produtos"][identificador]
        except KeyError:
            raise KeyError(f"O produto {identificador!r} não está cadastrado.") from None

    def _exigir_reserva_ativa(self, id_reserva: str) -> dict[str, Any]:
        try:
            reserva = self._estado["reservas"][id_reserva]
        except KeyError:
            raise KeyError(f"A reserva {id_reserva!r} não existe.") from None
        if reserva["status"] != "ativa":
            raise ValueError("A reserva já foi confirmada ou cancelada.")
        return reserva

    def _quantidade_disponivel(self, identificador: str) -> int:
        produto = self._estado["produtos"][identificador]
        reservado = sum(
            reserva["quantidade"]
            for reserva in self._estado["reservas"].values()
            if reserva["produto"] == identificador and reserva["status"] == "ativa"
        )
        return produto["quantidade"] - reservado

    def _registrar(
        self,
        estado: dict[str, Any],
        tipo: str,
        identificador: str,
        **detalhes: Any,
    ) -> None:
        estado["historico"].append(
            {
                "data_hora": datetime.now(timezone.utc).isoformat(),
                "tipo": tipo,
                "produto": identificador,
                **detalhes,
            }
        )

    def _salvar_e_aplicar(self, novo_estado: dict[str, Any]) -> None:
        self._arquivo.parent.mkdir(parents=True, exist_ok=True)
        caminho_temporario: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._arquivo.parent,
                prefix=f".{self._arquivo.name}.",
                suffix=".tmp",
                delete=False,
            ) as arquivo_temporario:
                caminho_temporario = Path(arquivo_temporario.name)
                json.dump(novo_estado, arquivo_temporario, ensure_ascii=False, indent=2)
                arquivo_temporario.flush()
                os.fsync(arquivo_temporario.fileno())
            os.replace(caminho_temporario, self._arquivo)
        finally:
            if caminho_temporario is not None and caminho_temporario.exists():
                caminho_temporario.unlink()
        self._estado = novo_estado

    @staticmethod
    def _validar_identificador(identificador: str) -> None:
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("O identificador deve ser um texto não vazio.")

    @staticmethod
    def _validar_nome(nome: str) -> None:
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome deve ser um texto não vazio.")

    @staticmethod
    def _validar_quantidade(quantidade: int) -> None:
        if type(quantidade) is not int or quantidade <= 0:
            raise ValueError("A quantidade deve ser um número inteiro positivo.")

    @staticmethod
    def _validar_preco(preco: int | float | Decimal) -> Decimal:
        if isinstance(preco, bool) or not isinstance(preco, (int, float, Decimal)):
            raise ValueError("O preço deve ser numérico.")
        if isinstance(preco, float) and not math.isfinite(preco):
            raise ValueError("O preço deve ser finito.")
        try:
            valor = Decimal(str(preco))
        except InvalidOperation:
            raise ValueError("O preço deve ser numérico.") from None
        if not valor.is_finite() or valor < 0:
            raise ValueError("O preço deve ser finito e não negativo.")
        return valor

    @staticmethod
    def _validar_estado(estado: Any) -> None:
        if (
            not isinstance(estado, dict)
            or estado.get("versao") != 1
            or not isinstance(estado.get("produtos"), dict)
            or not isinstance(estado.get("reservas"), dict)
            or not isinstance(estado.get("historico"), list)
        ):
            raise ValueError("O arquivo não contém um estado de estoque válido.")

        reservas_ativas: dict[str, int] = {}
        for id_reserva, reserva in estado["reservas"].items():
            if (
                not isinstance(reserva, dict)
                or reserva.get("status") not in {"ativa", "confirmada", "cancelada"}
                or type(reserva.get("quantidade")) is not int
                or reserva["quantidade"] <= 0
                or not isinstance(reserva.get("produto"), str)
                or reserva.get("produto") not in estado["produtos"]
            ):
                raise ValueError("O arquivo contém uma reserva inválida.")
            if reserva["status"] == "ativa":
                produto = reserva["produto"]
                reservas_ativas[produto] = reservas_ativas.get(produto, 0) + reserva[
                    "quantidade"
                ]

        for produto, dados in estado["produtos"].items():
            if (
                not isinstance(dados, dict)
                or not isinstance(dados.get("nome"), str)
                or type(dados.get("quantidade")) is not int
                or dados["quantidade"] < 0
                or reservas_ativas.get(produto, 0) > dados["quantidade"]
            ):
                raise ValueError("O arquivo contém um produto inválido.")
            try:
                preco = Decimal(dados["preco_unitario"])
            except (InvalidOperation, TypeError):
                raise ValueError("O arquivo contém um preço inválido.") from None
            if not preco.is_finite() or preco < 0:
                raise ValueError("O arquivo contém um preço inválido.")
