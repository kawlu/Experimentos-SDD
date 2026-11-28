from __future__ import annotations

import copy
import json
import os
import tempfile
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


class Estoque:
    """Estoque de produtos persistido em um arquivo JSON local."""

    _VERSAO = 1

    def __init__(self, arquivo: str | Path = "estoque.json") -> None:
        self._arquivo = Path(arquivo)
        if self._arquivo.exists():
            self._estado = self._ler_estado()
        else:
            self._estado: dict[str, Any] = {
                "versao": self._VERSAO,
                "produtos": {},
                "reservas": {},
                "proxima_reserva": 1,
                "historico": [],
            }
            self._salvar(self._estado)

    def cadastrar_produto(
        self, identificador: str, nome: str, preco_unitario: int | float | str | Decimal
    ) -> None:
        identificador = self._validar_identificador(identificador)
        nome = self._validar_nome(nome)
        preco = self._validar_preco(preco_unitario)
        if identificador in self._estado["produtos"]:
            raise ValueError(f"Produto já cadastrado: {identificador}")

        novo = copy.deepcopy(self._estado)
        novo["produtos"][identificador] = {
            "nome": nome,
            "preco_unitario": str(preco),
            "quantidade": 0,
            "reservado": 0,
        }
        self._registrar(novo, "cadastro", identificador, preco_unitario=str(preco))
        self._alterar(novo)

    def adicionar(self, identificador: str, quantidade: int) -> None:
        quantidade = self._validar_quantidade(quantidade)
        produto = self._produto(identificador)
        novo = copy.deepcopy(self._estado)
        novo["produtos"][identificador]["quantidade"] = produto["quantidade"] + quantidade
        self._registrar(novo, "entrada", identificador, quantidade=quantidade)
        self._alterar(novo)

    def remover(self, identificador: str, quantidade: int) -> None:
        quantidade = self._validar_quantidade(quantidade)
        produto = self._produto(identificador)
        disponivel = produto["quantidade"] - produto["reservado"]
        if quantidade > disponivel:
            raise ValueError("Quantidade solicitada excede o estoque disponível")

        novo = copy.deepcopy(self._estado)
        novo["produtos"][identificador]["quantidade"] -= quantidade
        self._registrar(novo, "saida", identificador, quantidade=quantidade)
        self._alterar(novo)

    def consultar_quantidade(self, identificador: str) -> int:
        produto = self._produto(identificador)
        return produto["quantidade"] - produto["reservado"]

    def atualizar_preco(
        self, identificador: str, novo_preco: int | float | str | Decimal
    ) -> None:
        produto = self._produto(identificador)
        preco = self._validar_preco(novo_preco)
        novo = copy.deepcopy(self._estado)
        novo["produtos"][identificador]["preco_unitario"] = str(preco)
        self._registrar(novo, "atualizacao_preco", identificador, preco_unitario=str(preco))
        self._alterar(novo)

    def calcular_valor_total(self) -> Decimal:
        return sum(
            (
                Decimal(produto["preco_unitario"]) * produto["quantidade"]
                for produto in self._estado["produtos"].values()
            ),
            start=Decimal("0"),
        )

    def reservar(self, identificador: str, quantidade: int) -> str:
        quantidade = self._validar_quantidade(quantidade)
        produto = self._produto(identificador)
        disponivel = produto["quantidade"] - produto["reservado"]
        if quantidade > disponivel:
            raise ValueError("Quantidade solicitada excede o estoque disponível")

        novo = copy.deepcopy(self._estado)
        reserva_numero = novo["proxima_reserva"]
        reserva_id = f"R{reserva_numero:06d}"
        novo["proxima_reserva"] += 1
        novo["reservas"][reserva_id] = {
            "produto_id": identificador,
            "quantidade": quantidade,
            "status": "ativa",
        }
        novo["produtos"][identificador]["reservado"] += quantidade
        self._registrar(
            novo, "reserva", identificador, quantidade=quantidade, reserva_id=reserva_id
        )
        self._alterar(novo)
        return reserva_id

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._reserva_ativa(reserva_id)
        novo = copy.deepcopy(self._estado)
        produto = novo["produtos"][reserva["produto_id"]]
        produto["quantidade"] -= reserva["quantidade"]
        produto["reservado"] -= reserva["quantidade"]
        novo["reservas"][reserva_id]["status"] = "confirmada"
        self._registrar(
            novo,
            "reserva_confirmada",
            reserva["produto_id"],
            quantidade=reserva["quantidade"],
            reserva_id=reserva_id,
        )
        self._alterar(novo)

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._reserva_ativa(reserva_id)
        novo = copy.deepcopy(self._estado)
        novo["produtos"][reserva["produto_id"]]["reservado"] -= reserva["quantidade"]
        novo["reservas"][reserva_id]["status"] = "cancelada"
        self._registrar(
            novo,
            "reserva_cancelada",
            reserva["produto_id"],
            quantidade=reserva["quantidade"],
            reserva_id=reserva_id,
        )
        self._alterar(novo)

    def consultar_historico(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._estado["historico"])

    def _produto(self, identificador: str) -> dict[str, Any]:
        identificador = self._validar_identificador(identificador)
        try:
            return self._estado["produtos"][identificador]
        except KeyError:
            raise KeyError(f"Produto não cadastrado: {identificador}") from None

    def _reserva_ativa(self, reserva_id: str) -> dict[str, Any]:
        if not isinstance(reserva_id, str) or not reserva_id:
            raise ValueError("O identificador da reserva deve ser um texto não vazio")
        try:
            reserva = self._estado["reservas"][reserva_id]
        except KeyError:
            raise KeyError(f"Reserva não encontrada: {reserva_id}") from None
        if reserva["status"] != "ativa":
            raise ValueError(f"Reserva não está ativa: {reserva_id}")
        return reserva

    def _alterar(self, novo_estado: dict[str, Any]) -> None:
        self._salvar(novo_estado)
        self._estado = novo_estado

    def _registrar(
        self,
        estado: dict[str, Any],
        tipo: str,
        identificador: str,
        *,
        quantidade: int | None = None,
        reserva_id: str | None = None,
        preco_unitario: str | None = None,
    ) -> None:
        evento: dict[str, Any] = {
            "data_hora": datetime.now(timezone.utc).isoformat(),
            "tipo": tipo,
            "produto_id": identificador,
        }
        if quantidade is not None:
            evento["quantidade"] = quantidade
        if reserva_id is not None:
            evento["reserva_id"] = reserva_id
        if preco_unitario is not None:
            evento["preco_unitario"] = preco_unitario
        estado["historico"].append(evento)

    def _ler_estado(self) -> dict[str, Any]:
        try:
            with self._arquivo.open("r", encoding="utf-8") as arquivo:
                estado = json.load(arquivo)
        except json.JSONDecodeError as erro:
            raise ValueError(f"Arquivo de estoque contém JSON inválido: {self._arquivo}") from erro
        self._validar_estado(estado)
        return estado

    def _salvar(self, estado: dict[str, Any]) -> None:
        self._arquivo.parent.mkdir(parents=True, exist_ok=True)
        temporario: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._arquivo.parent,
                prefix=f".{self._arquivo.name}.",
                suffix=".tmp",
                delete=False,
            ) as arquivo:
                temporario = arquivo.name
                json.dump(estado, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, self._arquivo)
        finally:
            if temporario is not None and os.path.exists(temporario):
                os.unlink(temporario)

    @classmethod
    def _validar_estado(cls, estado: Any) -> None:
        if (
            not isinstance(estado, dict)
            or estado.get("versao") != cls._VERSAO
            or not isinstance(estado.get("produtos"), dict)
            or not isinstance(estado.get("reservas"), dict)
            or not isinstance(estado.get("historico"), list)
            or not isinstance(estado.get("proxima_reserva"), int)
        ):
            raise ValueError("Arquivo de estoque inválido ou incompatível")

        for identificador, produto in estado["produtos"].items():
            if (
                not isinstance(identificador, str)
                or not identificador
                or not isinstance(produto, dict)
                or not isinstance(produto.get("nome"), str)
                or not isinstance(produto.get("preco_unitario"), str)
                or not isinstance(produto.get("quantidade"), int)
                or isinstance(produto.get("quantidade"), bool)
                or produto["quantidade"] < 0
                or not isinstance(produto.get("reservado"), int)
                or isinstance(produto.get("reservado"), bool)
                or not 0 <= produto["reservado"] <= produto["quantidade"]
            ):
                raise ValueError("Arquivo de estoque contém um produto inválido")
            cls._validar_preco(produto["preco_unitario"])

        reservas_ativas: dict[str, int] = {}
        for reserva_id, reserva in estado["reservas"].items():
            if (
                not isinstance(reserva_id, str)
                or not isinstance(reserva, dict)
                or reserva.get("produto_id") not in estado["produtos"]
                or not isinstance(reserva.get("quantidade"), int)
                or isinstance(reserva.get("quantidade"), bool)
                or reserva["quantidade"] <= 0
                or reserva.get("status") not in {"ativa", "confirmada", "cancelada"}
            ):
                raise ValueError("Arquivo de estoque contém uma reserva inválida")
            if reserva["status"] == "ativa":
                produto_id = reserva["produto_id"]
                reservas_ativas[produto_id] = (
                    reservas_ativas.get(produto_id, 0) + reserva["quantidade"]
                )
        if any(
            reservas_ativas.get(produto_id, 0) != produto["reservado"]
            for produto_id, produto in estado["produtos"].items()
        ):
            raise ValueError("Arquivo de estoque contém reservas inconsistentes")

    @staticmethod
    def _validar_identificador(identificador: str) -> str:
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("O identificador deve ser um texto não vazio")
        return identificador

    @staticmethod
    def _validar_nome(nome: str) -> str:
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome deve ser um texto não vazio")
        return nome.strip()

    @staticmethod
    def _validar_quantidade(quantidade: int) -> int:
        if not isinstance(quantidade, int) or isinstance(quantidade, bool) or quantidade <= 0:
            raise ValueError("A quantidade deve ser um inteiro positivo")
        return quantidade

    @staticmethod
    def _validar_preco(preco: int | float | str | Decimal) -> Decimal:
        if isinstance(preco, bool):
            raise ValueError("O preço deve ser um número não negativo e finito")
        try:
            valor = Decimal(str(preco))
        except (InvalidOperation, ValueError):
            raise ValueError("O preço deve ser um número não negativo e finito") from None
        if not valor.is_finite() or valor < 0:
            raise ValueError("O preço deve ser um número não negativo e finito")
        return valor
