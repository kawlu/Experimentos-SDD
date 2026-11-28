"""Sistema de controle de estoque com persistência em arquivo JSON local.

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
    """Reserva inexistente."""


class ReservaJaFinalizadaError(EstoqueError):
    """Reserva já confirmada ou cancelada."""


class DadosInvalidosError(EstoqueError):
    """Dados de entrada inválidos (nome, preço, identificador)."""


def _para_decimal(valor: Any) -> Decimal:
    """Converte um valor monetário em Decimal com duas casas, sem float."""
    if isinstance(valor, bool):
        raise DadosInvalidosError("Preço inválido.")
    try:
        decimal = Decimal(str(valor))
    except (InvalidOperation, ValueError):
        raise DadosInvalidosError(f"Preço inválido: {valor!r}") from None
    if not decimal.is_finite():
        raise DadosInvalidosError(f"Preço inválido: {valor!r}")
    if decimal < 0:
        raise DadosInvalidosError("O preço não pode ser negativo.")
    return decimal.quantize(Decimal("0.01"))


def _validar_quantidade(quantidade: Any) -> int:
    if isinstance(quantidade, bool) or not isinstance(quantidade, int):
        raise QuantidadeInvalidaError(
            f"Quantidade deve ser um inteiro: {quantidade!r}"
        )
    if quantidade <= 0:
        raise QuantidadeInvalidaError("Quantidade deve ser maior que zero.")
    return quantidade


def _validar_identificador(identificador: Any) -> str:
    if not isinstance(identificador, str) or not identificador.strip():
        raise DadosInvalidosError("Identificador deve ser um texto não vazio.")
    return identificador


def _validar_nome(nome: Any) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise DadosInvalidosError("Nome deve ser um texto não vazio.")
    return nome.strip()


class Estoque:
    """Estoque de produtos persistido em um arquivo JSON local."""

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
        except (OSError, json.JSONDecodeError) as erro:
            raise EstoqueError(
                f"Não foi possível ler o arquivo de estoque: {erro}"
            ) from erro

        self._produtos = dados.get("produtos", {})
        self._reservas = dados.get("reservas", {})
        self._historico = dados.get("historico", [])
        self._proximo_id_reserva = dados.get("proximo_id_reserva", 1)

    def _salvar(self) -> None:
        dados = {
            "produtos": self._produtos,
            "reservas": self._reservas,
            "historico": self._historico,
            "proximo_id_reserva": self._proximo_id_reserva,
        }
        diretorio = os.path.dirname(os.path.abspath(self.caminho_arquivo))
        os.makedirs(diretorio, exist_ok=True)
        descritor, temporario = tempfile.mkstemp(
            dir=diretorio, prefix=".estoque-", suffix=".tmp"
        )
        try:
            with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
                json.dump(dados, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, self.caminho_arquivo)
        except BaseException:
            if os.path.exists(temporario):
                os.remove(temporario)
            raise

    # ------------------------------------------------------------------
    # Auxiliares internos
    # ------------------------------------------------------------------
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

    def _registrar(
        self,
        tipo: str,
        identificador: Optional[str],
        quantidade: int,
        detalhes: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._historico.append(
            {
                "data_hora": datetime.now().isoformat(timespec="microseconds"),
                "tipo": tipo,
                "produto": identificador,
                "quantidade": quantidade,
                "detalhes": detalhes or {},
            }
        )

    def _disponivel(self, produto: Dict[str, Any]) -> int:
        return produto["quantidade"] - produto["reservado"]

    # ------------------------------------------------------------------
    # Cadastro e consulta
    # ------------------------------------------------------------------
    def cadastrar_produto(
        self, identificador: str, nome: str, preco_unitario: Any
    ) -> None:
        identificador = _validar_identificador(identificador)
        nome = _validar_nome(nome)
        preco = _para_decimal(preco_unitario)
        if identificador in self._produtos:
            raise IdentificadorDuplicadoError(
                f"Identificador já cadastrado: {identificador!r}"
            )

        self._produtos[identificador] = {
            "nome": nome,
            "preco_unitario": str(preco),
            "quantidade": 0,
            "reservado": 0,
        }
        self._registrar(
            "cadastro",
            identificador,
            0,
            {"nome": nome, "preco_unitario": str(preco)},
        )
        self._salvar()

    def consultar_quantidade(self, identificador: str) -> int:
        """Quantidade física total do produto."""
        return self._obter_produto(identificador)["quantidade"]

    def consultar_disponivel(self, identificador: str) -> int:
        """Quantidade livre (não reservada) do produto."""
        return self._disponivel(self._obter_produto(identificador))

    def consultar_reservado(self, identificador: str) -> int:
        return self._obter_produto(identificador)["reservado"]

    def consultar_produto(self, identificador: str) -> Dict[str, Any]:
        produto = self._obter_produto(identificador)
        return {
            "identificador": identificador,
            "nome": produto["nome"],
            "preco_unitario": Decimal(produto["preco_unitario"]),
            "quantidade": produto["quantidade"],
            "reservado": produto["reservado"],
            "disponivel": self._disponivel(produto),
        }

    def listar_produtos(self) -> List[Dict[str, Any]]:
        return [self.consultar_produto(ident) for ident in self._produtos]

    # ------------------------------------------------------------------
    # Movimentações
    # ------------------------------------------------------------------
    def adicionar_unidades(self, identificador: str, quantidade: int) -> None:
        quantidade = _validar_quantidade(quantidade)
        produto = self._obter_produto(identificador)

        produto["quantidade"] += quantidade
        self._registrar("entrada", identificador, quantidade)
        self._salvar()

    def remover_unidades(self, identificador: str, quantidade: int) -> None:
        quantidade = _validar_quantidade(quantidade)
        produto = self._obter_produto(identificador)

        disponivel = self._disponivel(produto)
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível {disponivel} unidade(s) de {identificador!r}; "
                f"solicitado {quantidade}."
            )

        produto["quantidade"] -= quantidade
        self._registrar("saida", identificador, quantidade)
        self._salvar()

    def atualizar_preco(self, identificador: str, novo_preco: Any) -> None:
        preco = _para_decimal(novo_preco)
        produto = self._obter_produto(identificador)

        anterior = produto["preco_unitario"]
        produto["preco_unitario"] = str(preco)
        self._registrar(
            "atualizacao_preco",
            identificador,
            0,
            {"preco_anterior": anterior, "preco_novo": str(preco)},
        )
        self._salvar()

    def valor_total(self) -> Decimal:
        total = Decimal("0.00")
        for produto in self._produtos.values():
            total += Decimal(produto["preco_unitario"]) * produto["quantidade"]
        return total.quantize(Decimal("0.01"))

    # ------------------------------------------------------------------
    # Reservas
    # ------------------------------------------------------------------
    def criar_reserva(self, identificador: str, quantidade: int) -> str:
        quantidade = _validar_quantidade(quantidade)
        produto = self._obter_produto(identificador)

        disponivel = self._disponivel(produto)
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível {disponivel} unidade(s) de {identificador!r}; "
                f"solicitado {quantidade} para reserva."
            )

        reserva_id = f"R{self._proximo_id_reserva:06d}"
        self._proximo_id_reserva += 1
        produto["reservado"] += quantidade
        self._reservas[reserva_id] = {
            "produto": identificador,
            "quantidade": quantidade,
            "status": "ativa",
            "criada_em": datetime.now().isoformat(timespec="microseconds"),
        }
        self._registrar(
            "reserva", identificador, quantidade, {"reserva_id": reserva_id}
        )
        self._salvar()
        return reserva_id

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva(reserva_id)
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva {reserva_id!r} já está {reserva['status']}."
            )

        produto = self._produtos[reserva["produto"]]
        quantidade = reserva["quantidade"]
        produto["reservado"] -= quantidade
        produto["quantidade"] -= quantidade
        reserva["status"] = "confirmada"
        self._registrar(
            "confirmacao_reserva",
            reserva["produto"],
            quantidade,
            {"reserva_id": reserva_id},
        )
        self._salvar()

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva(reserva_id)
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva {reserva_id!r} já está {reserva['status']}."
            )

        produto = self._produtos[reserva["produto"]]
        quantidade = reserva["quantidade"]
        produto["reservado"] -= quantidade
        reserva["status"] = "cancelada"
        self._registrar(
            "cancelamento_reserva",
            reserva["produto"],
            quantidade,
            {"reserva_id": reserva_id},
        )
        self._salvar()

    def consultar_reserva(self, reserva_id: str) -> Dict[str, Any]:
        return dict(self._obter_reserva(reserva_id))

    # ------------------------------------------------------------------
    # Histórico
    # ------------------------------------------------------------------
    def historico(self) -> List[Dict[str, Any]]:
        """Histórico cronológico das movimentações (cópia defensiva)."""
        return [dict(entrada) for entrada in self._historico]
