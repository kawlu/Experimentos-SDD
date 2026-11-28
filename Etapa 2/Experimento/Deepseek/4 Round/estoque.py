"""Gerenciamento de estoque com persistência em arquivo JSON local.

Sem dependências externas: usa apenas a biblioteca padrão do Python.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, List, Optional


class EstoqueError(Exception):
    """Erro base para operações inválidas do estoque."""


class ProdutoNaoCadastradoError(EstoqueError):
    """Operação sobre um produto que não existe."""


class IdentificadorDuplicadoError(EstoqueError):
    """Tentativa de cadastrar um identificador já existente."""


class QuantidadeInvalidaError(EstoqueError):
    """Quantidade não inteira, zero ou negativa."""


class EstoqueInsuficienteError(EstoqueError):
    """Quantidade solicitada maior que a disponível."""


class ReservaNaoEncontradaError(EstoqueError):
    """Reserva inexistente ou já finalizada."""


class ReservaJaFinalizadaError(EstoqueError):
    """Tentativa de confirmar/cancelar uma reserva já finalizada."""


class DadosInvalidosError(EstoqueError):
    """Dados de entrada inválidos (nome, preço, identificador)."""


def _agora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _validar_quantidade(quantidade: Any) -> int:
    if isinstance(quantidade, bool) or not isinstance(quantidade, int):
        raise QuantidadeInvalidaError(
            f"Quantidade deve ser um inteiro, recebido: {quantidade!r}"
        )
    if quantidade <= 0:
        raise QuantidadeInvalidaError(
            f"Quantidade deve ser maior que zero, recebido: {quantidade}"
        )
    return quantidade


def _validar_preco(preco: Any) -> Decimal:
    if isinstance(preco, bool):
        raise DadosInvalidosError(f"Preço inválido: {preco!r}")
    try:
        valor = Decimal(str(preco))
    except (InvalidOperation, ValueError):
        raise DadosInvalidosError(f"Preço inválido: {preco!r}") from None
    if not valor.is_finite() or valor < 0:
        raise DadosInvalidosError(f"Preço deve ser um número não negativo: {preco!r}")
    return valor.quantize(Decimal("0.01"))


def _validar_identificador(identificador: Any) -> str:
    if not isinstance(identificador, str) or not identificador.strip():
        raise DadosInvalidosError(
            f"Identificador deve ser uma string não vazia: {identificador!r}"
        )
    return identificador


def _validar_nome(nome: Any) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise DadosInvalidosError(f"Nome deve ser uma string não vazia: {nome!r}")
    return nome.strip()


class Estoque:
    """Estoque de produtos persistido em um arquivo JSON local.

    Estrutura do arquivo::

        {
          "produtos": {
            "<id>": {"nome": str, "preco": str, "quantidade": int}
          },
          "reservas": {
            "<id_reserva>": {
              "produto_id": str, "quantidade": int,
              "status": "ativa" | "confirmada" | "cancelada",
              "criada_em": str, "finalizada_em": str | null
            }
          },
          "historico": [
            {"tipo": str, "produto_id": str, "quantidade": int,
             "detalhes": {...}, "timestamp": str}
          ],
          "proximo_id_reserva": int
        }
    """

    def __init__(self, caminho_arquivo: str = "estoque.json") -> None:
        self.caminho_arquivo = caminho_arquivo
        self._dados: Dict[str, Any] = self._carregar()

    # ------------------------------------------------------------------ #
    # Persistência
    # ------------------------------------------------------------------ #
    def _estado_vazio(self) -> Dict[str, Any]:
        return {
            "produtos": {},
            "reservas": {},
            "historico": [],
            "proximo_id_reserva": 1,
        }

    def _carregar(self) -> Dict[str, Any]:
        if not os.path.exists(self.caminho_arquivo):
            return self._estado_vazio()
        try:
            with open(self.caminho_arquivo, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except (json.JSONDecodeError, OSError) as erro:
            raise EstoqueError(
                f"Não foi possível ler o arquivo de estoque: {erro}"
            ) from erro
        if not isinstance(dados, dict):
            raise EstoqueError("Arquivo de estoque com formato inválido.")
        base = self._estado_vazio()
        base.update(dados)
        return base

    def _salvar(self) -> None:
        diretorio = os.path.dirname(os.path.abspath(self.caminho_arquivo))
        os.makedirs(diretorio, exist_ok=True)
        fd, temporario = tempfile.mkstemp(dir=diretorio, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as arquivo:
                json.dump(self._dados, arquivo, ensure_ascii=False, indent=2)
            os.replace(temporario, self.caminho_arquivo)
        except BaseException:
            if os.path.exists(temporario):
                os.remove(temporario)
            raise

    def _registrar(self, tipo: str, produto_id: str, quantidade: int,
                   **detalhes: Any) -> None:
        self._dados["historico"].append({
            "tipo": tipo,
            "produto_id": produto_id,
            "quantidade": quantidade,
            "detalhes": detalhes,
            "timestamp": _agora(),
        })

    def _produto(self, produto_id: str) -> Dict[str, Any]:
        produto_id = _validar_identificador(produto_id)
        produto = self._dados["produtos"].get(produto_id)
        if produto is None:
            raise ProdutoNaoCadastradoError(
                f"Produto não cadastrado: {produto_id!r}"
            )
        return produto

    def _reserva_ativa(self, reserva_id: str) -> Dict[str, Any]:
        reserva = self._dados["reservas"].get(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva não encontrada: {reserva_id!r}")
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva {reserva_id!r} já está {reserva['status']}."
            )
        return reserva

    def _quantidade_reservada(self, produto_id: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in self._dados["reservas"].values()
            if reserva["produto_id"] == produto_id and reserva["status"] == "ativa"
        )

    # ------------------------------------------------------------------ #
    # Cadastro e consulta
    # ------------------------------------------------------------------ #
    def cadastrar_produto(self, produto_id: str, nome: str, preco: Any) -> None:
        produto_id = _validar_identificador(produto_id)
        nome = _validar_nome(nome)
        preco_decimal = _validar_preco(preco)
        if produto_id in self._dados["produtos"]:
            raise IdentificadorDuplicadoError(
                f"Identificador já cadastrado: {produto_id!r}"
            )
        self._dados["produtos"][produto_id] = {
            "nome": nome,
            "preco": str(preco_decimal),
            "quantidade": 0,
        }
        self._registrar("cadastro", produto_id, 0, nome=nome, preco=str(preco_decimal))
        self._salvar()

    def consultar_quantidade(self, produto_id: str) -> int:
        return self._produto(produto_id)["quantidade"]

    def consultar_quantidade_disponivel(self, produto_id: str) -> int:
        produto = self._produto(produto_id)
        return produto["quantidade"] - self._quantidade_reservada(produto_id)

    def consultar_produto(self, produto_id: str) -> Dict[str, Any]:
        produto = self._produto(produto_id)
        return {
            "id": produto_id,
            "nome": produto["nome"],
            "preco": Decimal(produto["preco"]),
            "quantidade": produto["quantidade"],
            "quantidade_reservada": self._quantidade_reservada(produto_id),
            "quantidade_disponivel": self.consultar_quantidade_disponivel(produto_id),
        }

    def listar_produtos(self) -> List[Dict[str, Any]]:
        return [self.consultar_produto(pid) for pid in self._dados["produtos"]]

    # ------------------------------------------------------------------ #
    # Movimentações
    # ------------------------------------------------------------------ #
    def adicionar_unidades(self, produto_id: str, quantidade: int) -> None:
        produto = self._produto(produto_id)
        quantidade = _validar_quantidade(quantidade)
        produto["quantidade"] += quantidade
        self._registrar("entrada", produto_id, quantidade)
        self._salvar()

    def remover_unidades(self, produto_id: str, quantidade: int) -> None:
        produto = self._produto(produto_id)
        quantidade = _validar_quantidade(quantidade)
        disponivel = produto["quantidade"] - self._quantidade_reservada(produto_id)
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível {disponivel} unidade(s) de {produto_id!r}; "
                f"solicitado {quantidade}."
            )
        produto["quantidade"] -= quantidade
        self._registrar("saida", produto_id, quantidade)
        self._salvar()

    def atualizar_preco(self, produto_id: str, novo_preco: Any) -> None:
        produto = self._produto(produto_id)
        preco_decimal = _validar_preco(novo_preco)
        anterior = produto["preco"]
        produto["preco"] = str(preco_decimal)
        self._registrar(
            "atualizacao_preco", produto_id, 0,
            preco_anterior=anterior, preco_novo=str(preco_decimal),
        )
        self._salvar()

    def valor_total(self) -> Decimal:
        total = sum(
            (Decimal(p["preco"]) * p["quantidade"] for p in self._dados["produtos"].values()),
            Decimal("0"),
        )
        return total.quantize(Decimal("0.01"))

    # ------------------------------------------------------------------ #
    # Reservas
    # ------------------------------------------------------------------ #
    def criar_reserva(self, produto_id: str, quantidade: int) -> str:
        produto = self._produto(produto_id)
        quantidade = _validar_quantidade(quantidade)
        disponivel = produto["quantidade"] - self._quantidade_reservada(produto_id)
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível {disponivel} unidade(s) de {produto_id!r}; "
                f"solicitado {quantidade}."
            )
        numero = self._dados["proximo_id_reserva"]
        reserva_id = f"R{numero:04d}"
        self._dados["proximo_id_reserva"] = numero + 1
        self._dados["reservas"][reserva_id] = {
            "produto_id": produto_id,
            "quantidade": quantidade,
            "status": "ativa",
            "criada_em": _agora(),
            "finalizada_em": None,
        }
        self._registrar("reserva", produto_id, quantidade, reserva_id=reserva_id)
        self._salvar()
        return reserva_id

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._reserva_ativa(reserva_id)
        produto = self._produto(reserva["produto_id"])
        if reserva["quantidade"] > produto["quantidade"]:
            raise EstoqueInsuficienteError(
                f"Estoque insuficiente para confirmar a reserva {reserva_id!r}."
            )
        produto["quantidade"] -= reserva["quantidade"]
        reserva["status"] = "confirmada"
        reserva["finalizada_em"] = _agora()
        self._registrar(
            "confirmacao_reserva", reserva["produto_id"], reserva["quantidade"],
            reserva_id=reserva_id,
        )
        self._salvar()

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._reserva_ativa(reserva_id)
        reserva["status"] = "cancelada"
        reserva["finalizada_em"] = _agora()
        self._registrar(
            "cancelamento_reserva", reserva["produto_id"], reserva["quantidade"],
            reserva_id=reserva_id,
        )
        self._salvar()

    def consultar_reserva(self, reserva_id: str) -> Dict[str, Any]:
        reserva = self._dados["reservas"].get(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva não encontrada: {reserva_id!r}")
        return {"id": reserva_id, **reserva}

    # ------------------------------------------------------------------ #
    # Histórico
    # ------------------------------------------------------------------ #
    def historico(self) -> List[Dict[str, Any]]:
        return [dict(entrada) for entrada in self._dados["historico"]]
