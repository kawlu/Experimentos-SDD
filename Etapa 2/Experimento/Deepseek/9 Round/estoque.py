"""Gerenciamento de estoque com persistência em arquivo JSON local.

Sem dependências externas: usa apenas a biblioteca padrão do Python.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, List, Optional, Union

__all__ = [
    "Estoque",
    "EstoqueError",
    "ProdutoNaoEncontradoError",
    "IdentificadorDuplicadoError",
    "QuantidadeInvalidaError",
    "EstoqueInsuficienteError",
    "UnidadesReservadasError",
    "ReservaNaoEncontradaError",
    "ReservaJaFinalizadaError",
    "DadosInvalidosError",
]

Numero = Union[int, float, str, Decimal]


class EstoqueError(Exception):
    """Erro base para todas as falhas de negócio do estoque."""


class ProdutoNaoEncontradoError(EstoqueError):
    """Operação sobre um produto que não está cadastrado."""


class IdentificadorDuplicadoError(EstoqueError):
    """Tentativa de cadastrar um identificador já existente."""


class QuantidadeInvalidaError(EstoqueError):
    """Quantidade não inteira, zero ou negativa."""


class EstoqueInsuficienteError(EstoqueError):
    """Retirada/reserva maior que a quantidade disponível."""


class UnidadesReservadasError(EstoqueError):
    """Retirada/reserva que atinge unidades já reservadas."""


class ReservaNaoEncontradaError(EstoqueError):
    """Operação sobre uma reserva inexistente."""


class ReservaJaFinalizadaError(EstoqueError):
    """Confirmação/cancelamento de uma reserva já finalizada."""


class DadosInvalidosError(EstoqueError):
    """Nome, preço ou identificador inválidos."""


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _validar_identificador(identificador: Any) -> str:
    if isinstance(identificador, bool) or not isinstance(identificador, (str, int)):
        raise DadosInvalidosError(
            "O identificador deve ser um texto não vazio ou um inteiro."
        )
    if isinstance(identificador, str):
        identificador = identificador.strip()
        if not identificador:
            raise DadosInvalidosError("O identificador não pode ser vazio.")
    return str(identificador)


def _validar_nome(nome: Any) -> str:
    if not isinstance(nome, str) or not nome.strip():
        raise DadosInvalidosError("O nome do produto deve ser um texto não vazio.")
    return nome.strip()


def _validar_quantidade(quantidade: Any) -> int:
    if isinstance(quantidade, bool) or not isinstance(quantidade, int):
        raise QuantidadeInvalidaError(
            f"A quantidade deve ser um número inteiro, recebido: {quantidade!r}."
        )
    if quantidade <= 0:
        raise QuantidadeInvalidaError(
            f"A quantidade deve ser maior que zero, recebido: {quantidade}."
        )
    return quantidade


def _validar_preco(preco: Any) -> Decimal:
    if isinstance(preco, bool):
        raise DadosInvalidosError("O preço deve ser um número.")
    try:
        valor = Decimal(str(preco))
    except (InvalidOperation, ValueError):
        raise DadosInvalidosError(f"Preço inválido: {preco!r}.") from None
    if not valor.is_finite():
        raise DadosInvalidosError(f"Preço inválido: {preco!r}.")
    if valor < 0:
        raise DadosInvalidosError("O preço não pode ser negativo.")
    return valor.quantize(Decimal("0.01"))


class Estoque:
    """Estoque de produtos persistido em um arquivo JSON local.

    O estado é carregado na construção e gravado a cada operação bem-sucedida.
    Operações inválidas levantam exceções antes de qualquer alteração, portanto
    não modificam o estado em memória nem o arquivo.
    """

    VERSAO = 1

    def __init__(self, caminho: str = "estoque.json") -> None:
        self.caminho = os.fspath(caminho)
        self._produtos: Dict[str, Dict[str, Any]] = {}
        self._reservas: Dict[str, Dict[str, Any]] = {}
        self._historico: List[Dict[str, Any]] = []
        self._proximo_id_reserva = 1
        self._carregar()

    # ------------------------------------------------------------------ #
    # Persistência
    # ------------------------------------------------------------------ #
    def _carregar(self) -> None:
        if not os.path.exists(self.caminho):
            return
        try:
            with open(self.caminho, "r", encoding="utf-8") as arquivo:
                dados = json.load(arquivo)
        except (OSError, json.JSONDecodeError) as erro:
            raise DadosInvalidosError(
                f"Não foi possível ler o arquivo de estoque '{self.caminho}': {erro}"
            ) from erro

        if not isinstance(dados, dict):
            raise DadosInvalidosError("Arquivo de estoque com formato inválido.")

        self._produtos = dados.get("produtos", {})
        self._reservas = dados.get("reservas", {})
        self._historico = dados.get("historico", [])
        self._proximo_id_reserva = dados.get("proximo_id_reserva", 1)

    def _salvar(self) -> None:
        dados = {
            "versao": self.VERSAO,
            "produtos": self._produtos,
            "reservas": self._reservas,
            "historico": self._historico,
            "proximo_id_reserva": self._proximo_id_reserva,
        }
        diretorio = os.path.dirname(os.path.abspath(self.caminho))
        os.makedirs(diretorio, exist_ok=True)
        descritor, temporario = tempfile.mkstemp(
            dir=diretorio, prefix=".estoque-", suffix=".tmp"
        )
        try:
            with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
                json.dump(dados, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, self.caminho)
        except BaseException:
            if os.path.exists(temporario):
                os.remove(temporario)
            raise

    # ------------------------------------------------------------------ #
    # Auxiliares internos
    # ------------------------------------------------------------------ #
    def _obter_produto(self, identificador: Any) -> Dict[str, Any]:
        chave = _validar_identificador(identificador)
        produto = self._produtos.get(chave)
        if produto is None:
            raise ProdutoNaoEncontradoError(
                f"Produto '{chave}' não está cadastrado."
            )
        return produto

    def _obter_reserva(self, reserva_id: Any) -> Dict[str, Any]:
        chave = str(reserva_id)
        reserva = self._reservas.get(chave)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva '{chave}' não encontrada.")
        return reserva

    def _registrar(
        self,
        tipo: str,
        produto_id: str,
        quantidade: int,
        quantidade_anterior: int,
        quantidade_atual: int,
        detalhes: Optional[Dict[str, Any]] = None,
    ) -> None:
        evento: Dict[str, Any] = {
            "sequencia": len(self._historico) + 1,
            "data_hora": _agora(),
            "tipo": tipo,
            "produto_id": produto_id,
            "quantidade": quantidade,
            "quantidade_anterior": quantidade_anterior,
            "quantidade_atual": quantidade_atual,
        }
        if detalhes:
            evento.update(detalhes)
        self._historico.append(evento)

    def _disponivel(self, produto: Dict[str, Any]) -> int:
        return produto["quantidade"] - produto["reservado"]

    # ------------------------------------------------------------------ #
    # Cadastro e consulta
    # ------------------------------------------------------------------ #
    def cadastrar_produto(self, identificador: Any, nome: Any, preco: Numero) -> Dict[str, Any]:
        """Cadastra um produto com identificador único, nome e preço unitário."""
        chave = _validar_identificador(identificador)
        nome_valido = _validar_nome(nome)
        preco_valido = _validar_preco(preco)

        if chave in self._produtos:
            raise IdentificadorDuplicadoError(
                f"Já existe um produto com o identificador '{chave}'."
            )

        self._produtos[chave] = {
            "id": chave,
            "nome": nome_valido,
            "preco": str(preco_valido),
            "quantidade": 0,
            "reservado": 0,
        }
        self._registrar(
            "cadastro",
            chave,
            0,
            0,
            0,
            {"nome": nome_valido, "preco": str(preco_valido)},
        )
        self._salvar()
        return self._produto_publico(self._produtos[chave])

    def consultar_quantidade(self, identificador: Any) -> int:
        """Retorna a quantidade física disponível (não reservada) do produto."""
        return self._disponivel(self._obter_produto(identificador))

    def consultar_produto(self, identificador: Any) -> Dict[str, Any]:
        """Retorna os dados do produto, incluindo quantidade e reservas."""
        return self._produto_publico(self._obter_produto(identificador))

    def listar_produtos(self) -> List[Dict[str, Any]]:
        return [self._produto_publico(p) for p in self._produtos.values()]

    @staticmethod
    def _produto_publico(produto: Dict[str, Any]) -> Dict[str, Any]:
        quantidade = produto["quantidade"]
        reservado = produto["reservado"]
        return {
            "id": produto["id"],
            "nome": produto["nome"],
            "preco": Decimal(produto["preco"]),
            "quantidade": quantidade,
            "reservado": reservado,
            "disponivel": quantidade - reservado,
        }

    # ------------------------------------------------------------------ #
    # Movimentações
    # ------------------------------------------------------------------ #
    def adicionar_unidades(self, identificador: Any, quantidade: Any) -> int:
        """Adiciona unidades ao estoque e retorna a nova quantidade disponível."""
        produto = self._obter_produto(identificador)
        qtd = _validar_quantidade(quantidade)

        anterior = produto["quantidade"]
        produto["quantidade"] = anterior + qtd
        self._registrar(
            "entrada", produto["id"], qtd, anterior, produto["quantidade"]
        )
        self._salvar()
        return self._disponivel(produto)

    def remover_unidades(self, identificador: Any, quantidade: Any) -> int:
        """Remove unidades do estoque e retorna a nova quantidade disponível."""
        produto = self._obter_produto(identificador)
        qtd = _validar_quantidade(quantidade)

        disponivel = self._disponivel(produto)
        if qtd > disponivel:
            if qtd <= produto["quantidade"]:
                raise UnidadesReservadasError(
                    f"Produto '{produto['id']}' possui {produto['reservado']} "
                    f"unidade(s) reservada(s); apenas {disponivel} disponível(is)."
                )
            raise EstoqueInsuficienteError(
                f"Estoque insuficiente para '{produto['id']}': "
                f"disponível {disponivel}, solicitado {qtd}."
            )

        anterior = produto["quantidade"]
        produto["quantidade"] = anterior - qtd
        self._registrar(
            "saida", produto["id"], qtd, anterior, produto["quantidade"]
        )
        self._salvar()
        return self._disponivel(produto)

    def atualizar_preco(self, identificador: Any, novo_preco: Numero) -> Decimal:
        """Atualiza o preço unitário do produto e retorna o novo preço."""
        produto = self._obter_produto(identificador)
        preco = _validar_preco(novo_preco)

        anterior = produto["preco"]
        produto["preco"] = str(preco)
        self._registrar(
            "atualizacao_preco",
            produto["id"],
            0,
            produto["quantidade"],
            produto["quantidade"],
            {"preco_anterior": anterior, "preco_atual": str(preco)},
        )
        self._salvar()
        return preco

    def calcular_valor_total(self) -> Decimal:
        """Soma preço unitário x quantidade física de todos os produtos."""
        total = Decimal("0.00")
        for produto in self._produtos.values():
            total += Decimal(produto["preco"]) * produto["quantidade"]
        return total.quantize(Decimal("0.01"))

    # ------------------------------------------------------------------ #
    # Reservas
    # ------------------------------------------------------------------ #
    def criar_reserva(self, identificador: Any, quantidade: Any) -> str:
        """Reserva unidades do produto e retorna o identificador da reserva."""
        produto = self._obter_produto(identificador)
        qtd = _validar_quantidade(quantidade)

        disponivel = self._disponivel(produto)
        if qtd > disponivel:
            if qtd <= produto["quantidade"]:
                raise UnidadesReservadasError(
                    f"Produto '{produto['id']}' possui {produto['reservado']} "
                    f"unidade(s) reservada(s); apenas {disponivel} disponível(is)."
                )
            raise EstoqueInsuficienteError(
                f"Estoque insuficiente para reservar '{produto['id']}': "
                f"disponível {disponivel}, solicitado {qtd}."
            )

        reserva_id = f"R{self._proximo_id_reserva:06d}"
        self._proximo_id_reserva += 1
        produto["reservado"] += qtd
        self._reservas[reserva_id] = {
            "id": reserva_id,
            "produto_id": produto["id"],
            "quantidade": qtd,
            "status": "ativa",
            "criada_em": _agora(),
            "finalizada_em": None,
        }
        self._registrar(
            "reserva",
            produto["id"],
            qtd,
            produto["quantidade"],
            produto["quantidade"],
            {"reserva_id": reserva_id},
        )
        self._salvar()
        return reserva_id

    def confirmar_reserva(self, reserva_id: Any) -> int:
        """Efetiva a retirada das unidades reservadas."""
        reserva = self._obter_reserva(reserva_id)
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva '{reserva['id']}' já está {reserva['status']}."
            )

        produto = self._produtos[reserva["produto_id"]]
        qtd = reserva["quantidade"]
        anterior = produto["quantidade"]
        produto["quantidade"] = anterior - qtd
        produto["reservado"] -= qtd
        reserva["status"] = "confirmada"
        reserva["finalizada_em"] = _agora()
        self._registrar(
            "confirmacao_reserva",
            produto["id"],
            qtd,
            anterior,
            produto["quantidade"],
            {"reserva_id": reserva["id"]},
        )
        self._salvar()
        return self._disponivel(produto)

    def cancelar_reserva(self, reserva_id: Any) -> int:
        """Cancela a reserva, liberando as unidades."""
        reserva = self._obter_reserva(reserva_id)
        if reserva["status"] != "ativa":
            raise ReservaJaFinalizadaError(
                f"Reserva '{reserva['id']}' já está {reserva['status']}."
            )

        produto = self._produtos[reserva["produto_id"]]
        qtd = reserva["quantidade"]
        produto["reservado"] -= qtd
        reserva["status"] = "cancelada"
        reserva["finalizada_em"] = _agora()
        self._registrar(
            "cancelamento_reserva",
            produto["id"],
            qtd,
            produto["quantidade"],
            produto["quantidade"],
            {"reserva_id": reserva["id"]},
        )
        self._salvar()
        return self._disponivel(produto)

    def consultar_reserva(self, reserva_id: Any) -> Dict[str, Any]:
        reserva = self._obter_reserva(reserva_id)
        return dict(reserva)

    def listar_reservas(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        reservas = [dict(r) for r in self._reservas.values()]
        if status is not None:
            reservas = [r for r in reservas if r["status"] == status]
        return reservas

    # ------------------------------------------------------------------ #
    # Histórico
    # ------------------------------------------------------------------ #
    def obter_historico(self) -> List[Dict[str, Any]]:
        """Retorna o histórico cronológico das movimentações (cópia)."""
        return [dict(evento) for evento in self._historico]
