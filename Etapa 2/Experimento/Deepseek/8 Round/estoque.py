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


class PrecoInvalidoError(EstoqueError):
    """Preço não numérico ou negativo."""


class ReservaNaoEncontradaError(EstoqueError):
    """Reserva inexistente."""


class ReservaJaFinalizadaError(EstoqueError):
    """Reserva já confirmada ou cancelada."""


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
        raise PrecoInvalidoError(f"Preço inválido: {preco!r}")
    try:
        valor = Decimal(str(preco))
    except (InvalidOperation, ValueError, TypeError):
        raise PrecoInvalidoError(f"Preço inválido: {preco!r}") from None
    if not valor.is_finite():
        raise PrecoInvalidoError(f"Preço inválido: {preco!r}")
    if valor < 0:
        raise PrecoInvalidoError(f"Preço não pode ser negativo: {preco!r}")
    return valor


def _validar_identificador(identificador: Any) -> str:
    if not isinstance(identificador, str) or not identificador.strip():
        raise EstoqueError(
            f"Identificador deve ser uma string não vazia, recebido: {identificador!r}"
        )
    return identificador


class Estoque:
    """Estoque persistido em um arquivo JSON local.

    Toda operação é validada antes de qualquer alteração de estado; se algo
    falhar, o estado em memória e o arquivo permanecem inalterados.
    """

    VERSAO = 1

    def __init__(self, caminho_arquivo: str = "estoque.json") -> None:
        self.caminho_arquivo = caminho_arquivo
        self._produtos: Dict[str, Dict[str, Any]] = {}
        self._reservas: Dict[str, Dict[str, Any]] = {}
        self._historico: List[Dict[str, Any]] = []
        self._proximo_id_reserva = 1
        self._carregar()

    # ------------------------------------------------------------------
    # Persistência
    # ------------------------------------------------------------------
    def _carregar(self) -> None:
        if not os.path.exists(self.caminho_arquivo):
            return
        try:
            with open(self.caminho_arquivo, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except (json.JSONDecodeError, OSError) as erro:
            raise EstoqueError(
                f"Não foi possível ler o arquivo de estoque: {erro}"
            ) from erro

        if not isinstance(dados, dict):
            raise EstoqueError("Arquivo de estoque com formato inválido.")

        self._produtos = dados.get("produtos", {}) or {}
        self._reservas = dados.get("reservas", {}) or {}
        self._historico = dados.get("historico", []) or []
        self._proximo_id_reserva = int(dados.get("proximo_id_reserva", 1))

    def _salvar(self) -> None:
        dados = {
            "versao": self.VERSAO,
            "produtos": self._produtos,
            "reservas": self._reservas,
            "historico": self._historico,
            "proximo_id_reserva": self._proximo_id_reserva,
        }
        diretorio = os.path.dirname(os.path.abspath(self.caminho_arquivo))
        os.makedirs(diretorio, exist_ok=True)
        fd, temporario = tempfile.mkstemp(dir=diretorio, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as arquivo:
                json.dump(dados, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, self.caminho_arquivo)
        except BaseException:
            if os.path.exists(temporario):
                os.remove(temporario)
            raise

    def _registrar(self, tipo: str, **detalhes: Any) -> None:
        entrada = {"tipo": tipo, "data_hora": _agora()}
        entrada.update(detalhes)
        self._historico.append(entrada)

    def _obter_produto(self, identificador: str) -> Dict[str, Any]:
        _validar_identificador(identificador)
        produto = self._produtos.get(identificador)
        if produto is None:
            raise ProdutoNaoCadastradoError(
                f"Produto não cadastrado: {identificador!r}"
            )
        return produto

    def _obter_reserva(self, reserva_id: str) -> Dict[str, Any]:
        reserva = self._reservas.get(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva não encontrada: {reserva_id!r}")
        return reserva

    # ------------------------------------------------------------------
    # Cadastro e consulta
    # ------------------------------------------------------------------
    def cadastrar_produto(
        self, identificador: str, nome: str, preco_unitario: Any
    ) -> None:
        _validar_identificador(identificador)
        if identificador in self._produtos:
            raise IdentificadorDuplicadoError(
                f"Identificador já cadastrado: {identificador!r}"
            )
        if not isinstance(nome, str) or not nome.strip():
            raise EstoqueError(f"Nome inválido: {nome!r}")
        preco = _validar_preco(preco_unitario)

        self._produtos[identificador] = {
            "nome": nome,
            "preco_unitario": str(preco),
            "quantidade": 0,
            "reservado": 0,
        }
        self._registrar(
            "cadastro",
            identificador=identificador,
            nome=nome,
            preco_unitario=str(preco),
        )
        self._salvar()

    def consultar_quantidade(self, identificador: str) -> int:
        return self._obter_produto(identificador)["quantidade"]

    def consultar_disponivel(self, identificador: str) -> int:
        produto = self._obter_produto(identificador)
        return produto["quantidade"] - produto["reservado"]

    def consultar_reservado(self, identificador: str) -> int:
        return self._obter_produto(identificador)["reservado"]

    def consultar_preco(self, identificador: str) -> Decimal:
        return Decimal(self._obter_produto(identificador)["preco_unitario"])

    def listar_produtos(self) -> Dict[str, Dict[str, Any]]:
        return {
            identificador: {
                "nome": produto["nome"],
                "preco_unitario": Decimal(produto["preco_unitario"]),
                "quantidade": produto["quantidade"],
                "reservado": produto["reservado"],
                "disponivel": produto["quantidade"] - produto["reservado"],
            }
            for identificador, produto in self._produtos.items()
        }

    # ------------------------------------------------------------------
    # Movimentações
    # ------------------------------------------------------------------
    def adicionar_unidades(self, identificador: str, quantidade: int) -> None:
        produto = self._obter_produto(identificador)
        quantidade = _validar_quantidade(quantidade)

        produto["quantidade"] += quantidade
        self._registrar(
            "entrada",
            identificador=identificador,
            quantidade=quantidade,
            quantidade_resultante=produto["quantidade"],
        )
        self._salvar()

    def remover_unidades(self, identificador: str, quantidade: int) -> None:
        produto = self._obter_produto(identificador)
        quantidade = _validar_quantidade(quantidade)

        disponivel = produto["quantidade"] - produto["reservado"]
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível para retirada: {disponivel}; solicitado: {quantidade}"
            )

        produto["quantidade"] -= quantidade
        self._registrar(
            "saida",
            identificador=identificador,
            quantidade=quantidade,
            quantidade_resultante=produto["quantidade"],
        )
        self._salvar()

    def atualizar_preco(self, identificador: str, novo_preco: Any) -> None:
        produto = self._obter_produto(identificador)
        preco = _validar_preco(novo_preco)

        anterior = produto["preco_unitario"]
        produto["preco_unitario"] = str(preco)
        self._registrar(
            "atualizacao_preco",
            identificador=identificador,
            preco_anterior=anterior,
            preco_novo=str(preco),
        )
        self._salvar()

    def calcular_valor_total(self) -> Decimal:
        total = Decimal("0")
        for produto in self._produtos.values():
            total += Decimal(produto["preco_unitario"]) * produto["quantidade"]
        return total

    # ------------------------------------------------------------------
    # Reservas
    # ------------------------------------------------------------------
    def criar_reserva(self, identificador: str, quantidade: int) -> str:
        produto = self._obter_produto(identificador)
        quantidade = _validar_quantidade(quantidade)

        disponivel = produto["quantidade"] - produto["reservado"]
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível para reserva: {disponivel}; solicitado: {quantidade}"
            )

        reserva_id = f"R{self._proximo_id_reserva:06d}"
        self._proximo_id_reserva += 1
        produto["reservado"] += quantidade
        self._reservas[reserva_id] = {
            "identificador": identificador,
            "quantidade": quantidade,
            "status": "ativa",
            "criada_em": _agora(),
        }
        self._registrar(
            "reserva_criada",
            reserva_id=reserva_id,
            identificador=identificador,
            quantidade=quantidade,
        )
        self._salvar()
        return reserva_id

    def consultar_reserva(self, reserva_id: str) -> Dict[str, Any]:
        return dict(self._obter_reserva(reserva_id))

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva(reserva_id)
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva {reserva_id!r} já está {reserva['status']}."
            )
        produto = self._produtos[reserva["identificador"]]
        quantidade = reserva["quantidade"]

        produto["quantidade"] -= quantidade
        produto["reservado"] -= quantidade
        reserva["status"] = "confirmada"
        reserva["finalizada_em"] = _agora()
        self._registrar(
            "reserva_confirmada",
            reserva_id=reserva_id,
            identificador=reserva["identificador"],
            quantidade=quantidade,
            quantidade_resultante=produto["quantidade"],
        )
        self._salvar()

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva(reserva_id)
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva {reserva_id!r} já está {reserva['status']}."
            )
        produto = self._produtos[reserva["identificador"]]
        quantidade = reserva["quantidade"]

        produto["reservado"] -= quantidade
        reserva["status"] = "cancelada"
        reserva["finalizada_em"] = _agora()
        self._registrar(
            "reserva_cancelada",
            reserva_id=reserva_id,
            identificador=reserva["identificador"],
            quantidade=quantidade,
        )
        self._salvar()

    # ------------------------------------------------------------------
    # Histórico
    # ------------------------------------------------------------------
    def obter_historico(self) -> List[Dict[str, Any]]:
        return [dict(entrada) for entrada in self._historico]
