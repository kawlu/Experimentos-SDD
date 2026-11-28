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
    """Quantidade não inteira ou não positiva."""


class EstoqueInsuficienteError(EstoqueError):
    """Quantidade solicitada maior que a disponível."""


class ReservaNaoEncontradaError(EstoqueError):
    """Reserva inexistente."""


class ReservaJaFinalizadaError(EstoqueError):
    """Reserva já confirmada ou cancelada."""


class DadosInvalidosError(EstoqueError):
    """Dados de entrada inválidos (nome, preço, identificador)."""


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
    return valor


def _validar_identificador(identificador: Any) -> str:
    if not isinstance(identificador, str) or not identificador.strip():
        raise DadosInvalidosError(
            f"Identificador deve ser uma string não vazia: {identificador!r}"
        )
    return identificador


def _validar_nome(nome: Any) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise DadosInvalidosError(f"Nome deve ser uma string não vazia: {nome!r}")
    return nome


class Estoque:
    """Estoque de produtos persistido em um arquivo JSON local.

    Toda operação é validada antes de qualquer alteração de estado; se uma
    exceção for levantada, o estoque permanece exatamente como estava.
    """

    def __init__(self, caminho_arquivo: str = "estoque.json") -> None:
        self._caminho = caminho_arquivo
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
        except (json.JSONDecodeError, OSError) as erro:
            raise DadosInvalidosError(
                f"Não foi possível ler o arquivo de estoque '{self._caminho}': {erro}"
            ) from erro

        if not isinstance(dados, dict):
            raise DadosInvalidosError("Arquivo de estoque com formato inválido.")

        produtos = dados.get("produtos", {})
        reservas = dados.get("reservas", {})
        historico = dados.get("historico", [])
        proximo_id = dados.get("proximo_id_reserva", 1)

        if not isinstance(produtos, dict) or not isinstance(reservas, dict):
            raise DadosInvalidosError("Arquivo de estoque com formato inválido.")
        if not isinstance(historico, list) or not isinstance(proximo_id, int):
            raise DadosInvalidosError("Arquivo de estoque com formato inválido.")

        self._produtos = produtos
        self._reservas = reservas
        self._historico = historico
        self._proximo_id_reserva = proximo_id

    def _salvar(self) -> None:
        dados = {
            "produtos": self._produtos,
            "reservas": self._reservas,
            "historico": self._historico,
            "proximo_id_reserva": self._proximo_id_reserva,
        }
        diretorio = os.path.dirname(os.path.abspath(self._caminho))
        os.makedirs(diretorio, exist_ok=True)
        # Escrita atômica: grava em arquivo temporário e substitui o original.
        fd, temporario = tempfile.mkstemp(dir=diretorio, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as arquivo:
                json.dump(dados, arquivo, ensure_ascii=False, indent=2)
            os.replace(temporario, self._caminho)
        except BaseException:
            if os.path.exists(temporario):
                os.remove(temporario)
            raise

    def _registrar(self, tipo: str, identificador: str, quantidade: int,
                   detalhes: Optional[Dict[str, Any]] = None) -> None:
        evento: Dict[str, Any] = {
            "data_hora": datetime.now().isoformat(timespec="microseconds"),
            "tipo": tipo,
            "identificador": identificador,
            "quantidade": quantidade,
        }
        if detalhes:
            evento.update(detalhes)
        self._historico.append(evento)

    # ------------------------------------------------------------------
    # Consultas internas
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

    @staticmethod
    def _disponivel(produto: Dict[str, Any]) -> int:
        return produto["quantidade"] - produto["reservado"]

    # ------------------------------------------------------------------
    # Cadastro e consulta
    # ------------------------------------------------------------------
    def cadastrar_produto(self, identificador: str, nome: str, preco: Any) -> None:
        _validar_identificador(identificador)
        _validar_nome(nome)
        valor = _validar_preco(preco)
        if identificador in self._produtos:
            raise IdentificadorDuplicadoError(
                f"Identificador já cadastrado: {identificador!r}"
            )

        self._produtos[identificador] = {
            "nome": nome,
            "preco": str(valor),
            "quantidade": 0,
            "reservado": 0,
        }
        self._registrar("cadastro", identificador, 0, {"nome": nome, "preco": str(valor)})
        self._salvar()

    def consultar_quantidade(self, identificador: str) -> int:
        """Retorna a quantidade física total do produto."""
        return self._obter_produto(identificador)["quantidade"]

    def consultar_disponivel(self, identificador: str) -> int:
        """Retorna a quantidade livre (não reservada) do produto."""
        return self._disponivel(self._obter_produto(identificador))

    def consultar_produto(self, identificador: str) -> Dict[str, Any]:
        produto = self._obter_produto(identificador)
        return {
            "identificador": identificador,
            "nome": produto["nome"],
            "preco": Decimal(produto["preco"]),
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
        produto = self._obter_produto(identificador)
        qtd = _validar_quantidade(quantidade)

        produto["quantidade"] += qtd
        self._registrar("entrada", identificador, qtd)
        self._salvar()

    def remover_unidades(self, identificador: str, quantidade: int) -> None:
        produto = self._obter_produto(identificador)
        qtd = _validar_quantidade(quantidade)
        disponivel = self._disponivel(produto)
        if qtd > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível {disponivel} unidade(s) de {identificador!r}; "
                f"solicitado {qtd}."
            )

        produto["quantidade"] -= qtd
        self._registrar("saida", identificador, qtd)
        self._salvar()

    def atualizar_preco(self, identificador: str, novo_preco: Any) -> None:
        produto = self._obter_produto(identificador)
        valor = _validar_preco(novo_preco)

        anterior = produto["preco"]
        produto["preco"] = str(valor)
        self._registrar(
            "atualizacao_preco", identificador, 0,
            {"preco_anterior": anterior, "preco_novo": str(valor)},
        )
        self._salvar()

    def calcular_valor_total(self) -> Decimal:
        total = Decimal("0")
        for produto in self._produtos.values():
            total += Decimal(produto["preco"]) * produto["quantidade"]
        return total

    # ------------------------------------------------------------------
    # Reservas
    # ------------------------------------------------------------------
    def criar_reserva(self, identificador: str, quantidade: int) -> str:
        produto = self._obter_produto(identificador)
        qtd = _validar_quantidade(quantidade)
        disponivel = self._disponivel(produto)
        if qtd > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível {disponivel} unidade(s) de {identificador!r}; "
                f"solicitado {qtd} para reserva."
            )

        reserva_id = f"R{self._proximo_id_reserva:04d}"
        self._proximo_id_reserva += 1
        produto["reservado"] += qtd
        self._reservas[reserva_id] = {
            "identificador": identificador,
            "quantidade": qtd,
            "status": "ativa",
            "criada_em": datetime.now().isoformat(timespec="microseconds"),
        }
        self._registrar("reserva", identificador, qtd, {"reserva_id": reserva_id})
        self._salvar()
        return reserva_id

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva(reserva_id)
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva {reserva_id!r} já está {reserva['status']}."
            )

        identificador = reserva["identificador"]
        produto = self._obter_produto(identificador)
        qtd = reserva["quantidade"]

        produto["reservado"] -= qtd
        produto["quantidade"] -= qtd
        reserva["status"] = "confirmada"
        self._registrar(
            "confirmacao_reserva", identificador, qtd, {"reserva_id": reserva_id}
        )
        self._salvar()

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva(reserva_id)
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva {reserva_id!r} já está {reserva['status']}."
            )

        identificador = reserva["identificador"]
        produto = self._obter_produto(identificador)
        qtd = reserva["quantidade"]

        produto["reservado"] -= qtd
        reserva["status"] = "cancelada"
        self._registrar(
            "cancelamento_reserva", identificador, qtd, {"reserva_id": reserva_id}
        )
        self._salvar()

    def consultar_reserva(self, reserva_id: str) -> Dict[str, Any]:
        return dict(self._obter_reserva(reserva_id))

    # ------------------------------------------------------------------
    # Histórico
    # ------------------------------------------------------------------
    def obter_historico(self) -> List[Dict[str, Any]]:
        return [dict(evento) for evento in self._historico]
