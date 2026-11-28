"""Persistent, file-backed inventory management."""

from __future__ import annotations

import json
import math
import os
import tempfile
import uuid
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any


class Estoque:
    """Manage products, available quantities, reservations, and movement history.

    The state is stored as JSON in ``arquivo``. Product identifiers are
    non-empty strings, quantities are positive integers, and prices are
    non-negative numbers.
    """

    def __init__(self, arquivo: str | Path = "estoque.json") -> None:
        self._arquivo = Path(arquivo)
        if self._arquivo.exists():
            with self._arquivo.open("r", encoding="utf-8") as file:
                estado = json.load(file)
            if (
                not isinstance(estado, dict)
                or not isinstance(estado.get("products"), dict)
                or not isinstance(estado.get("reservations"), dict)
                or not isinstance(estado.get("history"), list)
            ):
                raise ValueError(f"Arquivo de estoque inválido: {self._arquivo}")
            self._estado: dict[str, Any] = estado
        else:
            self._estado = {
                "products": {},
                "reservations": {},
                "history": [],
            }

    def cadastrar_produto(
        self, identificador: str, nome: str, preco_unitario: int | float
    ) -> None:
        self._validar_identificador(identificador)
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome do produto deve ser uma string não vazia.")
        preco = self._validar_preco(preco_unitario)
        if identificador in self._estado["products"]:
            raise ValueError(f"Produto já cadastrado: {identificador}")

        def cadastrar(estado: dict[str, Any]) -> None:
            estado["products"][identificador] = {
                "name": nome,
                "unit_price": preco,
                "quantity": 0,
            }
            self._registrar(estado, "cadastro", identificador, nome=nome)

        self._alterar(cadastrar)

    def adicionar_unidades(self, identificador: str, quantidade: int) -> None:
        quantidade = self._validar_quantidade(quantidade)
        self._exigir_produto(identificador)

        def adicionar(estado: dict[str, Any]) -> None:
            estado["products"][identificador]["quantity"] += quantidade
            self._registrar(
                estado, "entrada", identificador, quantidade=quantidade
            )

        self._alterar(adicionar)

    def remover_unidades(self, identificador: str, quantidade: int) -> None:
        quantidade = self._validar_quantidade(quantidade)
        produto = self._exigir_produto(identificador)
        disponivel = produto["quantity"] - self._quantidade_reservada(
            self._estado, identificador
        )
        if quantidade > disponivel:
            raise ValueError(
                f"Quantidade indisponível: solicitado {quantidade}, "
                f"disponível {disponivel}."
            )

        def remover(estado: dict[str, Any]) -> None:
            estado["products"][identificador]["quantity"] -= quantidade
            self._registrar(
                estado, "saida", identificador, quantidade=quantidade
            )

        self._alterar(remover)

    def consultar_quantidade(self, identificador: str) -> int:
        produto = self._exigir_produto(identificador)
        return produto["quantity"] - self._quantidade_reservada(
            self._estado, identificador
        )

    def atualizar_preco(
        self, identificador: str, preco_unitario: int | float
    ) -> None:
        produto = self._exigir_produto(identificador)
        preco = self._validar_preco(preco_unitario)
        preco_anterior = produto["unit_price"]

        def atualizar(estado: dict[str, Any]) -> None:
            estado["products"][identificador]["unit_price"] = preco
            self._registrar(
                estado,
                "atualizacao_preco",
                identificador,
                preco_anterior=preco_anterior,
                preco_novo=preco,
            )

        self._alterar(atualizar)

    def calcular_valor_total(self) -> float:
        return sum(
            produto["quantity"] * produto["unit_price"]
            for produto in self._estado["products"].values()
        )

    def reservar(self, identificador: str, quantidade: int) -> str:
        quantidade = self._validar_quantidade(quantidade)
        disponivel = self.consultar_quantidade(identificador)
        if quantidade > disponivel:
            raise ValueError(
                f"Quantidade indisponível: solicitado {quantidade}, "
                f"disponível {disponivel}."
            )
        reserva_id = str(uuid.uuid4())

        def reservar_unidades(estado: dict[str, Any]) -> None:
            estado["reservations"][reserva_id] = {
                "product_id": identificador,
                "quantity": quantidade,
                "status": "pendente",
            }
            self._registrar(
                estado,
                "reserva",
                identificador,
                quantidade=quantidade,
                reserva_id=reserva_id,
            )

        self._alterar(reservar_unidades)
        return reserva_id

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._exigir_reserva_pendente(reserva_id)

        def confirmar(estado: dict[str, Any]) -> None:
            reserva_atual = estado["reservations"][reserva_id]
            reserva_atual["status"] = "confirmada"
            estado["products"][reserva_atual["product_id"]]["quantity"] -= (
                reserva_atual["quantity"]
            )
            self._registrar(
                estado,
                "confirmacao_reserva",
                reserva_atual["product_id"],
                quantidade=reserva_atual["quantity"],
                reserva_id=reserva_id,
            )

        self._alterar(confirmar)

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._exigir_reserva_pendente(reserva_id)

        def cancelar(estado: dict[str, Any]) -> None:
            reserva_atual = estado["reservations"][reserva_id]
            reserva_atual["status"] = "cancelada"
            self._registrar(
                estado,
                "cancelamento_reserva",
                reserva_atual["product_id"],
                quantidade=reserva_atual["quantity"],
                reserva_id=reserva_id,
            )

        self._alterar(cancelar)

    def obter_historico(self) -> list[dict[str, Any]]:
        return deepcopy(self._estado["history"])

    @staticmethod
    def _validar_identificador(identificador: str) -> None:
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("O identificador deve ser uma string não vazia.")

    @staticmethod
    def _validar_quantidade(quantidade: int) -> int:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int):
            raise ValueError("A quantidade deve ser um número inteiro.")
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")
        return quantidade

    @staticmethod
    def _validar_preco(preco: int | float) -> float:
        if isinstance(preco, bool) or not isinstance(preco, (int, float)):
            raise ValueError("O preço deve ser numérico.")
        try:
            preco_convertido = float(preco)
        except OverflowError:
            raise ValueError("O preço deve ser finito e não negativo.") from None
        if not math.isfinite(preco_convertido) or preco_convertido < 0:
            raise ValueError("O preço deve ser finito e não negativo.")
        return preco_convertido

    def _exigir_produto(self, identificador: str) -> dict[str, Any]:
        self._validar_identificador(identificador)
        try:
            return self._estado["products"][identificador]
        except KeyError:
            raise KeyError(f"Produto não cadastrado: {identificador}") from None

    def _exigir_reserva_pendente(self, reserva_id: str) -> dict[str, Any]:
        try:
            reserva = self._estado["reservations"][reserva_id]
        except KeyError:
            raise KeyError(f"Reserva não encontrada: {reserva_id}") from None
        if reserva["status"] != "pendente":
            raise ValueError(f"A reserva {reserva_id} não está pendente.")
        return reserva

    @staticmethod
    def _quantidade_reservada(estado: dict[str, Any], identificador: str) -> int:
        return sum(
            reserva["quantity"]
            for reserva in estado["reservations"].values()
            if reserva["product_id"] == identificador
            and reserva["status"] == "pendente"
        )

    @staticmethod
    def _registrar(
        estado: dict[str, Any],
        tipo: str,
        identificador: str,
        **detalhes: Any,
    ) -> None:
        agora = datetime.now(timezone.utc)
        historico = estado["history"]
        if historico:
            anterior = datetime.fromisoformat(historico[-1]["data"])
            if agora <= anterior:
                agora = anterior + timedelta(microseconds=1)
        historico.append(
            {
                "data": agora.isoformat(),
                "tipo": tipo,
                "identificador": identificador,
                **detalhes,
            }
        )

    def _alterar(self, operacao: Any) -> None:
        novo_estado = deepcopy(self._estado)
        operacao(novo_estado)
        self._salvar(novo_estado)
        self._estado = novo_estado

    def _salvar(self, estado: dict[str, Any]) -> None:
        pasta = self._arquivo.parent
        pasta.mkdir(parents=True, exist_ok=True)
        nome_temporario: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w",
                encoding="utf-8",
                dir=pasta,
                prefix=f".{self._arquivo.name}.",
                suffix=".tmp",
                delete=False,
            ) as file:
                nome_temporario = file.name
                json.dump(estado, file, ensure_ascii=False, indent=2)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
            os.replace(nome_temporario, self._arquivo)
        except OSError:
            if nome_temporario is not None:
                try:
                    os.unlink(nome_temporario)
                except FileNotFoundError:
                    pass
            raise
