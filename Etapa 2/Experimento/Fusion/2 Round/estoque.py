"""Controle persistente de produtos, quantidades e reservas."""

from __future__ import annotations

import json
import math
import os
import tempfile
import uuid
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


class Estoque:
    """Estoque local persistido em um arquivo JSON."""

    def __init__(self, caminho_arquivo: str | Path = "estoque.json") -> None:
        self._caminho = Path(caminho_arquivo)
        if self._caminho.exists():
            self._estado = self._carregar()
        else:
            self._estado: dict[str, Any] = {
                "produtos": {},
                "reservas": {},
                "historico": [],
            }
            self._salvar(self._estado)

    def cadastrar_produto(
        self, identificador: str, nome: str, preco_unitario: int | float | str | Decimal
    ) -> None:
        identificador = self._validar_identificador(identificador)
        if identificador in self._estado["produtos"]:
            raise ValueError(f"Produto já cadastrado: {identificador}")
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome do produto não pode ser vazio.")
        preco = self._validar_preco(preco_unitario)

        estado = deepcopy(self._estado)
        estado["produtos"][identificador] = {
            "nome": nome.strip(),
            "preco_unitario": str(preco),
            "quantidade": 0,
        }
        self._registrar(estado, "cadastro", identificador, preco_unitario=str(preco))
        self._gravar_estado(estado)

    def adicionar_unidades(self, identificador: str, quantidade: int) -> None:
        identificador = self._validar_identificador(identificador)
        quantidade = self._validar_quantidade(quantidade)
        self._exigir_produto(identificador)

        estado = deepcopy(self._estado)
        estado["produtos"][identificador]["quantidade"] += quantidade
        self._registrar(estado, "entrada", identificador, quantidade=quantidade)
        self._gravar_estado(estado)

    def remover_unidades(self, identificador: str, quantidade: int) -> None:
        identificador = self._validar_identificador(identificador)
        quantidade = self._validar_quantidade(quantidade)
        self._exigir_produto(identificador)
        if quantidade > self._quantidade_disponivel(identificador):
            raise ValueError("Quantidade indisponível para retirada.")

        estado = deepcopy(self._estado)
        estado["produtos"][identificador]["quantidade"] -= quantidade
        self._registrar(estado, "saida", identificador, quantidade=quantidade)
        self._gravar_estado(estado)

    def consultar_quantidade_disponivel(self, identificador: str) -> int:
        identificador = self._validar_identificador(identificador)
        self._exigir_produto(identificador)
        return self._quantidade_disponivel(identificador)

    def atualizar_preco(
        self, identificador: str, preco_unitario: int | float | str | Decimal
    ) -> None:
        identificador = self._validar_identificador(identificador)
        self._exigir_produto(identificador)
        preco = self._validar_preco(preco_unitario)

        estado = deepcopy(self._estado)
        estado["produtos"][identificador]["preco_unitario"] = str(preco)
        self._registrar(estado, "atualizacao_preco", identificador, preco_unitario=str(preco))
        self._gravar_estado(estado)

    def calcular_valor_total(self) -> Decimal:
        return sum(
            (
                Decimal(produto["preco_unitario"]) * produto["quantidade"]
                for produto in self._estado["produtos"].values()
            ),
            Decimal("0"),
        )

    def reservar(self, identificador: str, quantidade: int) -> str:
        identificador = self._validar_identificador(identificador)
        quantidade = self._validar_quantidade(quantidade)
        self._exigir_produto(identificador)
        if quantidade > self._quantidade_disponivel(identificador):
            raise ValueError("Quantidade indisponível para reserva.")

        id_reserva = uuid.uuid4().hex
        estado = deepcopy(self._estado)
        estado["reservas"][id_reserva] = {
            "identificador": identificador,
            "quantidade": quantidade,
        }
        self._registrar(
            estado, "reserva", identificador, quantidade=quantidade, id_reserva=id_reserva
        )
        self._gravar_estado(estado)
        return id_reserva

    def confirmar_reserva(self, id_reserva: str) -> None:
        reserva = self._exigir_reserva(id_reserva)
        estado = deepcopy(self._estado)
        del estado["reservas"][id_reserva]
        estado["produtos"][reserva["identificador"]]["quantidade"] -= reserva["quantidade"]
        self._registrar(
            estado,
            "confirmacao_reserva",
            reserva["identificador"],
            quantidade=reserva["quantidade"],
            id_reserva=id_reserva,
        )
        self._gravar_estado(estado)

    def cancelar_reserva(self, id_reserva: str) -> None:
        reserva = self._exigir_reserva(id_reserva)
        estado = deepcopy(self._estado)
        del estado["reservas"][id_reserva]
        self._registrar(
            estado,
            "cancelamento_reserva",
            reserva["identificador"],
            quantidade=reserva["quantidade"],
            id_reserva=id_reserva,
        )
        self._gravar_estado(estado)

    def obter_historico(self) -> list[dict[str, Any]]:
        return deepcopy(self._estado["historico"])

    def _carregar(self) -> dict[str, Any]:
        try:
            with self._caminho.open(encoding="utf-8") as arquivo:
                estado = json.load(arquivo)
            if not isinstance(estado, dict) or set(estado) != {
                "produtos",
                "reservas",
                "historico",
            }:
                raise ValueError("Formato inválido do arquivo de estoque.")
            if not all(
                isinstance(estado[chave], dict if chave != "historico" else list)
                for chave in ("produtos", "reservas", "historico")
            ):
                raise ValueError("Formato inválido do arquivo de estoque.")
            for identificador, produto in estado["produtos"].items():
                if (
                    not isinstance(identificador, str)
                    or not isinstance(produto, dict)
                    or not isinstance(produto.get("nome"), str)
                    or not isinstance(produto.get("quantidade"), int)
                    or isinstance(produto.get("quantidade"), bool)
                    or produto["quantidade"] < 0
                ):
                    raise ValueError("Dados de produto inválidos no arquivo de estoque.")
                self._validar_preco(produto.get("preco_unitario"))
            reservadas: dict[str, int] = {}
            for id_reserva, reserva in estado["reservas"].items():
                if (
                    not isinstance(id_reserva, str)
                    or not isinstance(reserva, dict)
                    or reserva.get("identificador") not in estado["produtos"]
                    or not isinstance(reserva.get("quantidade"), int)
                    or isinstance(reserva.get("quantidade"), bool)
                    or reserva["quantidade"] <= 0
                ):
                    raise ValueError("Dados de reserva inválidos no arquivo de estoque.")
                identificador = reserva["identificador"]
                reservadas[identificador] = (
                    reservadas.get(identificador, 0) + reserva["quantidade"]
                )
            if any(
                quantidade > estado["produtos"][identificador]["quantidade"]
                for identificador, quantidade in reservadas.items()
            ):
                raise ValueError("Reservas excedem a quantidade em estoque.")
            return estado
        except (json.JSONDecodeError, OSError) as erro:
            raise ValueError(f"Não foi possível carregar o estoque: {erro}") from erro

    def _salvar(self, estado: dict[str, Any]) -> None:
        self._caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho_temporario: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._caminho.parent,
                prefix=f".{self._caminho.name}.",
                suffix=".tmp",
                delete=False,
            ) as arquivo:
                caminho_temporario = arquivo.name
                json.dump(estado, arquivo, ensure_ascii=False, indent=2)
                arquivo.write("\n")
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(caminho_temporario, self._caminho)
        finally:
            if caminho_temporario and os.path.exists(caminho_temporario):
                os.unlink(caminho_temporario)

    def _gravar_estado(self, estado: dict[str, Any]) -> None:
        self._salvar(estado)
        self._estado = estado

    def _registrar(
        self,
        estado: dict[str, Any],
        tipo: str,
        identificador: str,
        **detalhes: Any,
    ) -> None:
        agora = datetime.now(timezone.utc)
        if estado["historico"]:
            anterior = datetime.fromisoformat(estado["historico"][-1]["data_hora"])
            agora = max(agora, anterior + timedelta(microseconds=1))
        estado["historico"].append(
            {
                "data_hora": agora.isoformat(),
                "tipo": tipo,
                "identificador": identificador,
                **detalhes,
            }
        )

    def _exigir_produto(self, identificador: str) -> dict[str, Any]:
        try:
            return self._estado["produtos"][identificador]
        except KeyError:
            raise KeyError(f"Produto não cadastrado: {identificador}") from None

    def _exigir_reserva(self, id_reserva: str) -> dict[str, Any]:
        try:
            return self._estado["reservas"][id_reserva]
        except KeyError:
            raise KeyError(f"Reserva não encontrada: {id_reserva}") from None

    def _quantidade_disponivel(self, identificador: str) -> int:
        quantidade_total = self._estado["produtos"][identificador]["quantidade"]
        quantidade_reservada = sum(
            reserva["quantidade"]
            for reserva in self._estado["reservas"].values()
            if reserva["identificador"] == identificador
        )
        return quantidade_total - quantidade_reservada

    @staticmethod
    def _validar_identificador(identificador: str) -> str:
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("O identificador do produto não pode ser vazio.")
        return identificador

    @staticmethod
    def _validar_quantidade(quantidade: int) -> int:
        if not isinstance(quantidade, int) or isinstance(quantidade, bool) or quantidade <= 0:
            raise ValueError("A quantidade deve ser um inteiro positivo.")
        return quantidade

    @staticmethod
    def _validar_preco(preco: int | float | str | Decimal | None) -> Decimal:
        if isinstance(preco, bool) or (
            isinstance(preco, float) and not math.isfinite(preco)
        ):
            raise ValueError("O preço deve ser um número finito não negativo.")
        try:
            valor = Decimal(str(preco))
        except (InvalidOperation, ValueError):
            raise ValueError("O preço deve ser um número finito não negativo.") from None
        if not valor.is_finite() or valor < 0:
            raise ValueError("O preço deve ser um número finito não negativo.")
        return valor
