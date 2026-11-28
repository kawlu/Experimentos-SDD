"""Gerenciamento de estoque com persistência em arquivo JSON local.

Sem dependências externas: usa apenas a biblioteca padrão do Python.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, List, Optional

__all__ = [
    "Estoque",
    "EstoqueError",
    "ProdutoNaoEncontradoError",
    "IdentificadorDuplicadoError",
    "QuantidadeInvalidaError",
    "EstoqueInsuficienteError",
    "ReservaNaoEncontradaError",
    "DadosInvalidosError",
]

FORMATO_VERSAO = 1


class EstoqueError(Exception):
    """Erro base para todas as falhas de negócio do estoque."""


class ProdutoNaoEncontradoError(EstoqueError):
    """Operação sobre um produto que não está cadastrado."""


class IdentificadorDuplicadoError(EstoqueError):
    """Tentativa de cadastrar um identificador já existente."""


class QuantidadeInvalidaError(EstoqueError):
    """Quantidade não inteira, zero ou negativa."""


class EstoqueInsuficienteError(EstoqueError):
    """Quantidade solicitada maior que a disponível (livre)."""


class ReservaNaoEncontradaError(EstoqueError):
    """Operação sobre uma reserva inexistente ou já finalizada."""


class DadosInvalidosError(EstoqueError):
    """Dados de cadastro inválidos (nome vazio, preço inválido, etc.)."""


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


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
        raise DadosInvalidosError(f"Preço inválido: {preco!r}")
    return valor


def _validar_identificador(identificador: Any) -> str:
    if not isinstance(identificador, str) or not identificador.strip():
        raise DadosInvalidosError(
            f"Identificador deve ser uma string não vazia, recebido: {identificador!r}"
        )
    return identificador


def _validar_nome(nome: Any) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise DadosInvalidosError(f"Nome deve ser uma string não vazia, recebido: {nome!r}")
    return nome


class Estoque:
    """Estoque de produtos persistido em um arquivo JSON local.

    O estado é mantido em memória e gravado no arquivo de forma atômica após
    cada operação bem-sucedida. Operações inválidas levantam exceção antes de
    qualquer alteração, garantindo que o estado permaneça intacto.
    """

    def __init__(self, caminho_arquivo: str = "estoque.json") -> None:
        self._caminho = os.fspath(caminho_arquivo)
        self._produtos: Dict[str, Dict[str, Any]] = {}
        self._reservas: Dict[str, Dict[str, Any]] = {}
        self._historico: List[Dict[str, Any]] = []
        self._proximo_id_reserva = 1
        self._carregar()

    # ------------------------------------------------------------------
    # Persistência
    # ------------------------------------------------------------------
    def _carregar(self) -> None:
        if not os.path.exists(self._caminho):
            return
        try:
            with open(self._caminho, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except (OSError, json.JSONDecodeError) as exc:
            raise DadosInvalidosError(
                f"Não foi possível ler o arquivo de estoque {self._caminho!r}: {exc}"
            ) from exc

        if not isinstance(dados, dict):
            raise DadosInvalidosError("Arquivo de estoque com formato inválido.")

        produtos = dados.get("produtos", {})
        reservas = dados.get("reservas", {})
        historico = dados.get("historico", [])
        if not isinstance(produtos, dict) or not isinstance(reservas, dict) or not isinstance(historico, list):
            raise DadosInvalidosError("Arquivo de estoque com formato inválido.")

        self._produtos = {
            str(pid): {
                "nome": str(info["nome"]),
                "preco": str(info["preco"]),
                "quantidade": int(info["quantidade"]),
            }
            for pid, info in produtos.items()
        }
        self._reservas = {
            str(rid): {
                "produto_id": str(info["produto_id"]),
                "quantidade": int(info["quantidade"]),
                "status": str(info["status"]),
                "criada_em": str(info["criada_em"]),
            }
            for rid, info in reservas.items()
        }
        self._historico = [dict(entrada) for entrada in historico]
        self._proximo_id_reserva = int(dados.get("proximo_id_reserva", 1))

    def _salvar(self) -> None:
        dados = {
            "versao": FORMATO_VERSAO,
            "produtos": self._produtos,
            "reservas": self._reservas,
            "historico": self._historico,
            "proximo_id_reserva": self._proximo_id_reserva,
        }
        diretorio = os.path.dirname(os.path.abspath(self._caminho))
        os.makedirs(diretorio, exist_ok=True)
        fd, temporario = tempfile.mkstemp(dir=diretorio, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as arquivo:
                json.dump(dados, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, self._caminho)
        except BaseException:
            if os.path.exists(temporario):
                os.remove(temporario)
            raise

    def _registrar(self, tipo: str, produto_id: str, quantidade: int, **extras: Any) -> None:
        entrada = {
            "tipo": tipo,
            "produto_id": produto_id,
            "quantidade": quantidade,
            "timestamp": _agora(),
        }
        entrada.update(extras)
        self._historico.append(entrada)

    # ------------------------------------------------------------------
    # Consultas internas
    # ------------------------------------------------------------------
    def _obter_produto(self, produto_id: str) -> Dict[str, Any]:
        produto_id = _validar_identificador(produto_id)
        produto = self._produtos.get(produto_id)
        if produto is None:
            raise ProdutoNaoEncontradoError(
                f"Produto não cadastrado: {produto_id!r}"
            )
        return produto

    def _quantidade_reservada(self, produto_id: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in self._reservas.values()
            if reserva["produto_id"] == produto_id and reserva["status"] == "ativa"
        )

    def _quantidade_livre(self, produto_id: str) -> int:
        return self._produtos[produto_id]["quantidade"] - self._quantidade_reservada(produto_id)

    # ------------------------------------------------------------------
    # Cadastro e consulta
    # ------------------------------------------------------------------
    def cadastrar_produto(self, produto_id: str, nome: str, preco: Any) -> None:
        """Cadastra um produto com identificador único."""
        produto_id = _validar_identificador(produto_id)
        nome = _validar_nome(nome)
        preco_decimal = _validar_preco(preco)
        if produto_id in self._produtos:
            raise IdentificadorDuplicadoError(
                f"Identificador já cadastrado: {produto_id!r}"
            )

        self._produtos[produto_id] = {
            "nome": nome,
            "preco": str(preco_decimal),
            "quantidade": 0,
        }
        self._registrar("cadastro", produto_id, 0, nome=nome, preco=str(preco_decimal))
        self._salvar()

    def consultar_quantidade(self, produto_id: str) -> int:
        """Retorna a quantidade total disponível (inclui unidades reservadas)."""
        return self._obter_produto(produto_id)["quantidade"]

    def consultar_quantidade_livre(self, produto_id: str) -> int:
        """Retorna a quantidade não reservada, disponível para retirada/reserva."""
        self._obter_produto(produto_id)
        return self._quantidade_livre(produto_id)

    def consultar_quantidade_reservada(self, produto_id: str) -> int:
        """Retorna a quantidade atualmente reservada (reservas ativas)."""
        self._obter_produto(produto_id)
        return self._quantidade_reservada(produto_id)

    def obter_produto(self, produto_id: str) -> Dict[str, Any]:
        """Retorna uma cópia dos dados do produto."""
        produto = self._obter_produto(produto_id)
        return {
            "id": produto_id,
            "nome": produto["nome"],
            "preco": Decimal(produto["preco"]),
            "quantidade": produto["quantidade"],
            "quantidade_reservada": self._quantidade_reservada(produto_id),
            "quantidade_livre": self._quantidade_livre(produto_id),
        }

    def listar_produtos(self) -> List[Dict[str, Any]]:
        return [self.obter_produto(pid) for pid in self._produtos]

    # ------------------------------------------------------------------
    # Movimentações
    # ------------------------------------------------------------------
    def adicionar_unidades(self, produto_id: str, quantidade: int) -> None:
        """Adiciona unidades ao estoque de um produto cadastrado."""
        produto = self._obter_produto(produto_id)
        quantidade = _validar_quantidade(quantidade)

        produto["quantidade"] += quantidade
        self._registrar("entrada", produto_id, quantidade)
        self._salvar()

    def remover_unidades(self, produto_id: str, quantidade: int) -> None:
        """Remove unidades não reservadas do estoque."""
        self._obter_produto(produto_id)
        quantidade = _validar_quantidade(quantidade)
        livre = self._quantidade_livre(produto_id)
        if quantidade > livre:
            raise EstoqueInsuficienteError(
                f"Quantidade indisponível para {produto_id!r}: "
                f"solicitado {quantidade}, livre {livre}"
            )

        self._produtos[produto_id]["quantidade"] -= quantidade
        self._registrar("saida", produto_id, quantidade)
        self._salvar()

    def atualizar_preco(self, produto_id: str, novo_preco: Any) -> None:
        """Atualiza o preço unitário de um produto."""
        produto = self._obter_produto(produto_id)
        preco_decimal = _validar_preco(novo_preco)

        anterior = produto["preco"]
        produto["preco"] = str(preco_decimal)
        self._registrar(
            "atualizacao_preco",
            produto_id,
            0,
            preco_anterior=anterior,
            preco_novo=str(preco_decimal),
        )
        self._salvar()

    def calcular_valor_total(self) -> Decimal:
        """Calcula o valor monetário total do estoque (quantidade x preço)."""
        total = Decimal("0")
        for produto in self._produtos.values():
            total += Decimal(produto["preco"]) * produto["quantidade"]
        return total

    # ------------------------------------------------------------------
    # Reservas
    # ------------------------------------------------------------------
    def criar_reserva(self, produto_id: str, quantidade: int) -> str:
        """Cria uma reserva de unidades não reservadas e retorna seu id."""
        self._obter_produto(produto_id)
        quantidade = _validar_quantidade(quantidade)
        livre = self._quantidade_livre(produto_id)
        if quantidade > livre:
            raise EstoqueInsuficienteError(
                f"Quantidade indisponível para reserva de {produto_id!r}: "
                f"solicitado {quantidade}, livre {livre}"
            )

        reserva_id = str(self._proximo_id_reserva)
        self._proximo_id_reserva += 1
        self._reservas[reserva_id] = {
            "produto_id": produto_id,
            "quantidade": quantidade,
            "status": "ativa",
            "criada_em": _agora(),
        }
        self._registrar("reserva", produto_id, quantidade, reserva_id=reserva_id)
        self._salvar()
        return reserva_id

    def _obter_reserva_ativa(self, reserva_id: str) -> Dict[str, Any]:
        reserva_id = _validar_identificador(reserva_id)
        reserva = self._reservas.get(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva não encontrada: {reserva_id!r}")
        if reserva["status"] != "ativa":
            raise ReservaNaoEncontradaError(
                f"Reserva {reserva_id!r} não está ativa (status: {reserva['status']})"
            )
        return reserva

    def confirmar_reserva(self, reserva_id: str) -> None:
        """Efetiva a retirada das unidades reservadas."""
        reserva = self._obter_reserva_ativa(reserva_id)
        produto_id = reserva["produto_id"]
        quantidade = reserva["quantidade"]

        produto = self._produtos.get(produto_id)
        if produto is None or produto["quantidade"] < quantidade:
            raise EstoqueInsuficienteError(
                f"Estoque insuficiente para confirmar a reserva {reserva_id!r}"
            )

        produto["quantidade"] -= quantidade
        reserva["status"] = "confirmada"
        self._registrar(
            "confirmacao_reserva", produto_id, quantidade, reserva_id=reserva_id
        )
        self._salvar()

    def cancelar_reserva(self, reserva_id: str) -> None:
        """Cancela uma reserva ativa, liberando as unidades."""
        reserva = self._obter_reserva_ativa(reserva_id)
        reserva["status"] = "cancelada"
        self._registrar(
            "cancelamento_reserva",
            reserva["produto_id"],
            reserva["quantidade"],
            reserva_id=reserva_id,
        )
        self._salvar()

    def obter_reserva(self, reserva_id: str) -> Dict[str, Any]:
        reserva_id = _validar_identificador(reserva_id)
        reserva = self._reservas.get(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva não encontrada: {reserva_id!r}")
        return {"id": reserva_id, **reserva}

    # ------------------------------------------------------------------
    # Histórico
    # ------------------------------------------------------------------
    def obter_historico(self) -> List[Dict[str, Any]]:
        """Retorna o histórico cronológico das movimentações (cópias)."""
        return [dict(entrada) for entrada in self._historico]
