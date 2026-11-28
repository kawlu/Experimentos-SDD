"""Gerenciamento persistente de produtos, reservas e movimentacoes de estoque."""

from __future__ import annotations

import json
import os
import tempfile
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from uuid import uuid4


class Estoque:
    """Estoque persistido em arquivo JSON local."""

    def __init__(self, arquivo: str | os.PathLike[str] = "estoque.json") -> None:
        self._arquivo = Path(arquivo)
        if self._arquivo.exists():
            try:
                estado = json.loads(self._arquivo.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as erro:
                raise ValueError(f"Nao foi possivel carregar o estoque: {erro}") from erro
            self._validar_estado(estado)
            self._estado: dict[str, Any] = estado
        else:
            self._estado = {"products": {}, "reservations": {}, "history": []}
            self._salvar(self._estado)

    @staticmethod
    def _validar_estado(estado: Any) -> None:
        if (
            not isinstance(estado, dict)
            or not isinstance(estado.get("products"), dict)
            or not isinstance(estado.get("reservations"), dict)
            or not isinstance(estado.get("history"), list)
        ):
            raise ValueError("O arquivo de estoque possui uma estrutura invalida.")

    @staticmethod
    def _validar_quantidade(quantidade: int) -> None:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise ValueError("A quantidade deve ser um numero inteiro positivo.")

    @staticmethod
    def _normalizar_preco(preco: Decimal | int | float | str) -> Decimal:
        if isinstance(preco, bool):
            raise ValueError("O preco deve ser um numero nao negativo.")
        try:
            valor = Decimal(str(preco))
        except (InvalidOperation, ValueError):
            raise ValueError("O preco deve ser um numero nao negativo.") from None
        if not valor.is_finite() or valor < 0:
            raise ValueError("O preco deve ser um numero nao negativo.")
        return valor

    @staticmethod
    def _identificador_valido(identificador: str) -> bool:
        return isinstance(identificador, str) and bool(identificador.strip())

    @staticmethod
    def _registrar(
        estado: dict[str, Any],
        operacao: str,
        identificador: str | None = None,
        **detalhes: Any,
    ) -> None:
        estado["history"].append(
            {
                "data_hora": datetime.now(timezone.utc).isoformat(),
                "operacao": operacao,
                "identificador": identificador,
                **detalhes,
            }
        )

    def _salvar(self, estado: dict[str, Any]) -> None:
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
        except OSError:
            if temporario is not None:
                try:
                    os.unlink(temporario)
                except OSError:
                    pass
            raise

    def _confirmar(self, novo_estado: dict[str, Any]) -> None:
        self._salvar(novo_estado)
        self._estado = novo_estado

    def _produto(self, identificador: str) -> dict[str, Any]:
        if identificador not in self._estado["products"]:
            raise KeyError(f"Produto nao cadastrado: {identificador}")
        return self._estado["products"][identificador]

    @staticmethod
    def _quantidade_reservada(estado: dict[str, Any], identificador: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in estado["reservations"].values()
            if reserva["identificador"] == identificador and reserva["status"] == "ativa"
        )

    def cadastrar_produto(
        self,
        identificador: str,
        nome: str,
        preco_unitario: Decimal | int | float | str,
    ) -> None:
        if not self._identificador_valido(identificador):
            raise ValueError("O identificador deve ser um texto nao vazio.")
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome deve ser um texto nao vazio.")
        preco = self._normalizar_preco(preco_unitario)
        if identificador in self._estado["products"]:
            raise ValueError(f"Identificador ja cadastrado: {identificador}")

        novo_estado = deepcopy(self._estado)
        novo_estado["products"][identificador] = {
            "nome": nome.strip(),
            "preco_unitario": str(preco),
            "quantidade": 0,
        }
        self._registrar(novo_estado, "cadastro", identificador, nome=nome.strip())
        self._confirmar(novo_estado)

    def adicionar_unidades(self, identificador: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)
        self._produto(identificador)
        novo_estado = deepcopy(self._estado)
        novo_estado["products"][identificador]["quantidade"] += quantidade
        self._registrar(novo_estado, "entrada", identificador, quantidade=quantidade)
        self._confirmar(novo_estado)

    def remover_unidades(self, identificador: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)
        produto = self._produto(identificador)
        disponivel = produto["quantidade"] - self._quantidade_reservada(
            self._estado, identificador
        )
        if quantidade > disponivel:
            raise ValueError("Quantidade indisponivel para retirada.")

        novo_estado = deepcopy(self._estado)
        novo_estado["products"][identificador]["quantidade"] -= quantidade
        self._registrar(novo_estado, "retirada", identificador, quantidade=quantidade)
        self._confirmar(novo_estado)

    def consultar_quantidade(self, identificador: str) -> int:
        produto = self._produto(identificador)
        return produto["quantidade"] - self._quantidade_reservada(
            self._estado, identificador
        )

    def atualizar_preco(
        self, identificador: str, novo_preco: Decimal | int | float | str
    ) -> None:
        self._produto(identificador)
        preco = self._normalizar_preco(novo_preco)
        novo_estado = deepcopy(self._estado)
        novo_estado["products"][identificador]["preco_unitario"] = str(preco)
        self._registrar(
            novo_estado, "atualizacao_preco", identificador, preco_unitario=str(preco)
        )
        self._confirmar(novo_estado)

    def calcular_valor_total(self) -> Decimal:
        return sum(
            (
                Decimal(produto["preco_unitario"]) * produto["quantidade"]
                for produto in self._estado["products"].values()
            ),
            start=Decimal("0"),
        )

    def criar_reserva(self, identificador: str, quantidade: int) -> str:
        self._validar_quantidade(quantidade)
        self._produto(identificador)
        if quantidade > self.consultar_quantidade(identificador):
            raise ValueError("Quantidade indisponivel para reserva.")

        reserva_id = str(uuid4())
        novo_estado = deepcopy(self._estado)
        novo_estado["reservations"][reserva_id] = {
            "identificador": identificador,
            "quantidade": quantidade,
            "status": "ativa",
        }
        self._registrar(
            novo_estado,
            "reserva",
            identificador,
            reserva_id=reserva_id,
            quantidade=quantidade,
        )
        self._confirmar(novo_estado)
        return reserva_id

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._estado["reservations"].get(reserva_id)
        if reserva is None:
            raise KeyError(f"Reserva nao encontrada: {reserva_id}")
        if reserva["status"] != "ativa":
            raise ValueError("A reserva nao esta ativa.")

        novo_estado = deepcopy(self._estado)
        reserva_atual = novo_estado["reservations"][reserva_id]
        identificador = reserva_atual["identificador"]
        quantidade = reserva_atual["quantidade"]
        novo_estado["products"][identificador]["quantidade"] -= quantidade
        reserva_atual["status"] = "confirmada"
        self._registrar(
            novo_estado,
            "confirmacao_reserva",
            identificador,
            reserva_id=reserva_id,
            quantidade=quantidade,
        )
        self._confirmar(novo_estado)

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._estado["reservations"].get(reserva_id)
        if reserva is None:
            raise KeyError(f"Reserva nao encontrada: {reserva_id}")
        if reserva["status"] != "ativa":
            raise ValueError("A reserva nao esta ativa.")

        novo_estado = deepcopy(self._estado)
        reserva_atual = novo_estado["reservations"][reserva_id]
        reserva_atual["status"] = "cancelada"
        self._registrar(
            novo_estado,
            "cancelamento_reserva",
            reserva_atual["identificador"],
            reserva_id=reserva_id,
            quantidade=reserva_atual["quantidade"],
        )
        self._confirmar(novo_estado)

    def consultar_historico(self) -> list[dict[str, Any]]:
        return deepcopy(self._estado["history"])
