"""Gerenciamento persistente de produtos, estoque, reservas e movimentacoes."""

from __future__ import annotations

import json
import math
import os
import tempfile
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class Estoque:
    """Estoque persistido em arquivo JSON local."""

    _VERSAO = 1

    def __init__(self, arquivo: str | os.PathLike[str] = "estoque.json") -> None:
        self.arquivo = Path(arquivo)
        if self.arquivo.exists():
            self._estado = self._carregar()
        else:
            self._estado: dict[str, Any] = {
                "versao": self._VERSAO,
                "produtos": {},
                "reservas": {},
                "proxima_reserva": 1,
                "historico": [],
            }

    def cadastrar_produto(
        self, identificador: str, nome: str, preco_unitario: int | float
    ) -> None:
        self._validar_identificador(identificador)
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome do produto deve ser uma string nao vazia.")
        self._validar_preco(preco_unitario)
        if identificador in self._estado["produtos"]:
            raise ValueError(f"Produto ja cadastrado: {identificador}")

        def alterar(estado: dict[str, Any]) -> None:
            estado["produtos"][identificador] = {
                "nome": nome.strip(),
                "preco_unitario": preco_unitario,
                "quantidade": 0,
            }
            self._registrar(
                estado, "cadastro", identificador, nome=nome.strip(),
                preco_unitario=preco_unitario,
            )

        self._alterar(alterar)

    def adicionar(self, identificador: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)
        self._obter_produto(identificador)

        def alterar(estado: dict[str, Any]) -> None:
            estado["produtos"][identificador]["quantidade"] += quantidade
            self._registrar(estado, "entrada", identificador, quantidade=quantidade)

        self._alterar(alterar)

    def remover(self, identificador: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)
        produto = self._obter_produto(identificador)
        disponivel = produto["quantidade"] - self._quantidade_reservada(
            self._estado, identificador
        )
        if quantidade > disponivel:
            raise ValueError("Quantidade solicitada excede o estoque disponivel.")

        def alterar(estado: dict[str, Any]) -> None:
            estado["produtos"][identificador]["quantidade"] -= quantidade
            self._registrar(estado, "saida", identificador, quantidade=quantidade)

        self._alterar(alterar)

    def consultar_quantidade(self, identificador: str) -> int:
        produto = self._obter_produto(identificador)
        return produto["quantidade"] - self._quantidade_reservada(
            self._estado, identificador
        )

    def atualizar_preco(
        self, identificador: str, novo_preco: int | float
    ) -> None:
        self._validar_preco(novo_preco)
        produto = self._obter_produto(identificador)
        preco_anterior = produto["preco_unitario"]

        def alterar(estado: dict[str, Any]) -> None:
            estado["produtos"][identificador]["preco_unitario"] = novo_preco
            self._registrar(
                estado, "atualizacao_preco", identificador,
                preco_anterior=preco_anterior, preco_novo=novo_preco,
            )

        self._alterar(alterar)

    def calcular_valor_total(self) -> int | float:
        return sum(
            produto["quantidade"] * produto["preco_unitario"]
            for produto in self._estado["produtos"].values()
        )

    def reservar(self, identificador: str, quantidade: int) -> int:
        self._validar_quantidade(quantidade)
        produto = self._obter_produto(identificador)
        disponivel = produto["quantidade"] - self._quantidade_reservada(
            self._estado, identificador
        )
        if quantidade > disponivel:
            raise ValueError("Quantidade solicitada excede o estoque disponivel.")

        reserva_id = self._estado["proxima_reserva"]

        def alterar(estado: dict[str, Any]) -> None:
            estado["reservas"][str(reserva_id)] = {
                "identificador": identificador,
                "quantidade": quantidade,
            }
            estado["proxima_reserva"] += 1
            self._registrar(
                estado, "reserva", identificador,
                quantidade=quantidade, reserva_id=reserva_id,
            )

        self._alterar(alterar)
        return reserva_id

    def confirmar_reserva(self, reserva_id: int) -> None:
        reserva = self._obter_reserva(reserva_id)
        identificador = reserva["identificador"]
        quantidade = reserva["quantidade"]

        def alterar(estado: dict[str, Any]) -> None:
            del estado["reservas"][str(reserva_id)]
            estado["produtos"][identificador]["quantidade"] -= quantidade
            self._registrar(
                estado, "confirmacao_reserva", identificador,
                quantidade=quantidade, reserva_id=reserva_id,
            )

        self._alterar(alterar)

    def cancelar_reserva(self, reserva_id: int) -> None:
        reserva = self._obter_reserva(reserva_id)
        identificador = reserva["identificador"]
        quantidade = reserva["quantidade"]

        def alterar(estado: dict[str, Any]) -> None:
            del estado["reservas"][str(reserva_id)]
            self._registrar(
                estado, "cancelamento_reserva", identificador,
                quantidade=quantidade, reserva_id=reserva_id,
            )

        self._alterar(alterar)

    def obter_historico(self) -> list[dict[str, Any]]:
        return deepcopy(self._estado["historico"])

    def _alterar(self, operacao: Any) -> None:
        novo_estado = deepcopy(self._estado)
        operacao(novo_estado)
        self._salvar(novo_estado)
        self._estado = novo_estado

    def _salvar(self, estado: dict[str, Any]) -> None:
        diretorio = self.arquivo.parent
        diretorio.mkdir(parents=True, exist_ok=True)
        caminho_temporario: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=diretorio,
                prefix=f".{self.arquivo.name}.",
                suffix=".tmp",
                delete=False,
            ) as temporario:
                caminho_temporario = temporario.name
                json.dump(estado, temporario, ensure_ascii=False, indent=2)
                temporario.flush()
                os.fsync(temporario.fileno())
            os.replace(caminho_temporario, self.arquivo)
        finally:
            if caminho_temporario and os.path.exists(caminho_temporario):
                os.unlink(caminho_temporario)

    def _carregar(self) -> dict[str, Any]:
        try:
            with self.arquivo.open(encoding="utf-8") as arquivo:
                estado = json.load(arquivo)
        except (json.JSONDecodeError, UnicodeDecodeError) as erro:
            raise ValueError(f"Arquivo de estoque invalido: {self.arquivo}") from erro
        if (
            not isinstance(estado, dict)
            or estado.get("versao") != self._VERSAO
            or not isinstance(estado.get("produtos"), dict)
            or not isinstance(estado.get("reservas"), dict)
            or not isinstance(estado.get("historico"), list)
            or not isinstance(estado.get("proxima_reserva"), int)
        ):
            raise ValueError(f"Arquivo de estoque invalido: {self.arquivo}")
        return estado

    @staticmethod
    def _registrar(
        estado: dict[str, Any], tipo: str, identificador: str, **detalhes: Any
    ) -> None:
        estado["historico"].append(
            {
                "data_hora": datetime.now(timezone.utc).isoformat(),
                "tipo": tipo,
                "identificador": identificador,
                **detalhes,
            }
        )

    def _obter_produto(self, identificador: str) -> dict[str, Any]:
        self._validar_identificador(identificador)
        try:
            return self._estado["produtos"][identificador]
        except KeyError as erro:
            raise KeyError(f"Produto nao cadastrado: {identificador}") from erro

    def _obter_reserva(self, reserva_id: int) -> dict[str, Any]:
        if isinstance(reserva_id, bool) or not isinstance(reserva_id, int) or reserva_id < 1:
            raise ValueError("O identificador da reserva deve ser um inteiro positivo.")
        try:
            return self._estado["reservas"][str(reserva_id)]
        except KeyError as erro:
            raise KeyError(f"Reserva nao encontrada: {reserva_id}") from erro

    @staticmethod
    def _quantidade_reservada(estado: dict[str, Any], identificador: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in estado["reservas"].values()
            if reserva["identificador"] == identificador
        )

    @staticmethod
    def _validar_identificador(identificador: str) -> None:
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("O identificador deve ser uma string nao vazia.")

    @staticmethod
    def _validar_quantidade(quantidade: int) -> None:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise ValueError("A quantidade deve ser um inteiro positivo.")

    @staticmethod
    def _validar_preco(preco: int | float) -> None:
        if (
            isinstance(preco, bool)
            or not isinstance(preco, (int, float))
            or not math.isfinite(preco)
            or preco < 0
        ):
            raise ValueError("O preco deve ser um numero nao negativo.")
