"""Inventory management with local JSON persistence and product reservations."""

import json
import os
import tempfile
from copy import deepcopy
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Union


class Estoque:
    """Manage products, quantities, reservations, and movement history.

    Quantities returned by :meth:`consultar_quantidade` exclude active
    reservations. The JSON file stores physical quantities, so reserved units
    remain part of the total inventory value until their reservation is
    confirmed.
    """

    _VERSAO = 1

    def __init__(self, arquivo: Union[str, Path] = "estoque.json") -> None:
        self._arquivo = Path(arquivo)
        if self._arquivo.exists():
            self._estado = self._carregar()
        else:
            self._estado = self._estado_vazio()
            self._persistir(self._estado)

    @staticmethod
    def _estado_vazio() -> Dict[str, Any]:
        return {
            "versao": Estoque._VERSAO,
            "produtos": {},
            "reservas": {},
            "historico": [],
            "proxima_reserva": 1,
        }

    def _carregar(self) -> Dict[str, Any]:
        try:
            with self._arquivo.open("r", encoding="utf-8") as arquivo:
                estado = json.load(arquivo)
        except (OSError, json.JSONDecodeError) as erro:
            raise ValueError("Não foi possível carregar o arquivo do estoque.") from erro

        chaves = {"versao", "produtos", "reservas", "historico", "proxima_reserva"}
        if (
            not isinstance(estado, dict)
            or set(estado) != chaves
            or estado["versao"] != self._VERSAO
            or not isinstance(estado["produtos"], dict)
            or not isinstance(estado["reservas"], dict)
            or not isinstance(estado["historico"], list)
            or not isinstance(estado["proxima_reserva"], int)
        ):
            raise ValueError("O arquivo do estoque possui formato inválido.")
        return estado

    def _persistir(self, estado: Dict[str, Any]) -> None:
        self._arquivo.parent.mkdir(parents=True, exist_ok=True)
        caminho_temporario = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=str(self._arquivo.parent),
                prefix=self._arquivo.name + ".",
                suffix=".tmp",
                delete=False,
            ) as arquivo:
                caminho_temporario = arquivo.name
                json.dump(estado, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(caminho_temporario, str(self._arquivo))
        except OSError:
            if caminho_temporario and os.path.exists(caminho_temporario):
                os.remove(caminho_temporario)
            raise

    def _alterar(self, operacao: Callable[[Dict[str, Any]], Any]) -> Any:
        novo_estado = deepcopy(self._estado)
        resultado = operacao(novo_estado)
        self._persistir(novo_estado)
        self._estado = novo_estado
        return resultado

    def _registrar(
        self,
        estado: Dict[str, Any],
        tipo: str,
        produto_id: str,
        quantidade: Optional[int] = None,
        **detalhes: Any
    ) -> None:
        movimento: Dict[str, Any] = {
            "data_hora": datetime.now(timezone.utc).isoformat(),
            "tipo": tipo,
            "produto_id": produto_id,
        }
        if quantidade is not None:
            movimento["quantidade"] = quantidade
        movimento.update(detalhes)
        estado["historico"].append(movimento)

    @staticmethod
    def _validar_id(produto_id: str) -> None:
        if not isinstance(produto_id, str) or not produto_id.strip():
            raise ValueError("O identificador do produto deve ser uma string não vazia.")

    @staticmethod
    def _validar_quantidade(quantidade: int) -> None:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise ValueError("A quantidade deve ser um número inteiro positivo.")

    @staticmethod
    def _converter_preco(preco: Union[Decimal, int, float, str]) -> Decimal:
        if isinstance(preco, bool):
            raise ValueError("O preço deve ser um número não negativo.")
        try:
            valor = Decimal(str(preco))
        except (InvalidOperation, ValueError):
            raise ValueError("O preço deve ser um número não negativo.") from None
        if not valor.is_finite() or valor < 0:
            raise ValueError("O preço deve ser um número não negativo.")
        return valor

    def _produto(self, produto_id: str) -> Dict[str, Any]:
        self._validar_id(produto_id)
        try:
            return self._estado["produtos"][produto_id]
        except KeyError:
            raise KeyError("Produto não cadastrado: {}".format(produto_id)) from None

    def _reservado(self, produto_id: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in self._estado["reservas"].values()
            if reserva["produto_id"] == produto_id and reserva["status"] == "ativa"
        )

    def cadastrar_produto(
        self, produto_id: str, nome: str, preco_unitario: Union[Decimal, int, float, str]
    ) -> None:
        self._validar_id(produto_id)
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome do produto deve ser uma string não vazia.")
        preco = self._converter_preco(preco_unitario)
        if produto_id in self._estado["produtos"]:
            raise ValueError("Identificador de produto duplicado: {}".format(produto_id))

        def cadastrar(estado: Dict[str, Any]) -> None:
            estado["produtos"][produto_id] = {
                "nome": nome,
                "preco_unitario": str(preco),
                "quantidade": 0,
            }
            self._registrar(estado, "cadastro", produto_id, nome=nome, preco_unitario=str(preco))

        self._alterar(cadastrar)

    def adicionar(self, produto_id: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)
        produto = self._produto(produto_id)

        def adicionar_unidades(estado: Dict[str, Any]) -> None:
            estado["produtos"][produto_id]["quantidade"] = produto["quantidade"] + quantidade
            self._registrar(estado, "adicao", produto_id, quantidade)

        self._alterar(adicionar_unidades)

    def remover(self, produto_id: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)
        produto = self._produto(produto_id)
        disponivel = produto["quantidade"] - self._reservado(produto_id)
        if quantidade > disponivel:
            raise ValueError("Quantidade indisponível para retirada.")

        def remover_unidades(estado: Dict[str, Any]) -> None:
            estado["produtos"][produto_id]["quantidade"] = produto["quantidade"] - quantidade
            self._registrar(estado, "retirada", produto_id, quantidade)

        self._alterar(remover_unidades)

    def consultar_quantidade(self, produto_id: str) -> int:
        produto = self._produto(produto_id)
        return produto["quantidade"] - self._reservado(produto_id)

    def atualizar_preco(
        self, produto_id: str, novo_preco: Union[Decimal, int, float, str]
    ) -> None:
        produto = self._produto(produto_id)
        preco = self._converter_preco(novo_preco)

        def atualizar(estado: Dict[str, Any]) -> None:
            estado["produtos"][produto_id]["preco_unitario"] = str(preco)
            self._registrar(
                estado,
                "atualizacao_preco",
                produto_id,
                preco_anterior=produto["preco_unitario"],
                preco_novo=str(preco),
            )

        self._alterar(atualizar)

    def calcular_valor_total(self) -> Decimal:
        return sum(
            (
                Decimal(produto["preco_unitario"]) * produto["quantidade"]
                for produto in self._estado["produtos"].values()
            ),
            Decimal("0"),
        )

    def reservar(self, produto_id: str, quantidade: int) -> str:
        self._validar_quantidade(quantidade)
        produto = self._produto(produto_id)
        if quantidade > produto["quantidade"] - self._reservado(produto_id):
            raise ValueError("Quantidade indisponível para reserva.")
        reserva_id = "R{:06d}".format(self._estado["proxima_reserva"])

        def criar_reserva(estado: Dict[str, Any]) -> str:
            estado["reservas"][reserva_id] = {
                "produto_id": produto_id,
                "quantidade": quantidade,
                "status": "ativa",
            }
            estado["proxima_reserva"] += 1
            self._registrar(
                estado, "reserva", produto_id, quantidade, reserva_id=reserva_id
            )
            return reserva_id

        return self._alterar(criar_reserva)

    def _obter_reserva_ativa(self, reserva_id: str) -> Dict[str, Any]:
        if not isinstance(reserva_id, str) or reserva_id not in self._estado["reservas"]:
            raise KeyError("Reserva não cadastrada: {}".format(reserva_id))
        reserva = self._estado["reservas"][reserva_id]
        if reserva["status"] != "ativa":
            raise ValueError("A reserva não está ativa.")
        return reserva

    def confirmar_reserva(self, reserva_id: str) -> None:
        self._obter_reserva_ativa(reserva_id)

        def confirmar(estado: Dict[str, Any]) -> None:
            registro = estado["reservas"][reserva_id]
            estado["produtos"][registro["produto_id"]]["quantidade"] -= registro["quantidade"]
            registro["status"] = "confirmada"
            self._registrar(
                estado,
                "confirmacao_reserva",
                registro["produto_id"],
                registro["quantidade"],
                reserva_id=reserva_id,
            )

        self._alterar(confirmar)

    def cancelar_reserva(self, reserva_id: str) -> None:
        self._obter_reserva_ativa(reserva_id)

        def cancelar(estado: Dict[str, Any]) -> None:
            registro = estado["reservas"][reserva_id]
            registro["status"] = "cancelada"
            self._registrar(
                estado,
                "cancelamento_reserva",
                registro["produto_id"],
                registro["quantidade"],
                reserva_id=reserva_id,
            )

        self._alterar(cancelar)

    def historico(self) -> List[Dict[str, Any]]:
        """Return a copy of the chronological movement history."""
        return deepcopy(self._estado["historico"])
