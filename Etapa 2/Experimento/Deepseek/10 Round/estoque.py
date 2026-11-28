"""Controle de estoque com persistência em arquivo JSON local.

Sem dependências externas: usa apenas a biblioteca padrão.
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
    """Operação sobre um identificador que não existe."""


class IdentificadorDuplicadoError(EstoqueError):
    """Tentativa de cadastrar um identificador já existente."""


class QuantidadeInvalidaError(EstoqueError):
    """Quantidade não inteira, zero ou negativa."""


class EstoqueInsuficienteError(EstoqueError):
    """Quantidade solicitada maior que a disponível."""


class PrecoInvalidoError(EstoqueError):
    """Preço não numérico ou negativo."""


class ReservaNaoEncontradaError(EstoqueError):
    """Reserva inexistente ou já finalizada."""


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
    except (InvalidOperation, ValueError):
        raise PrecoInvalidoError(f"Preço inválido: {preco!r}") from None
    if not valor.is_finite() or valor < 0:
        raise PrecoInvalidoError(f"Preço deve ser finito e não negativo: {preco!r}")
    return valor


def _validar_identificador(identificador: Any) -> str:
    if not isinstance(identificador, str) or not identificador.strip():
        raise EstoqueError(
            f"Identificador deve ser uma string não vazia, recebido: {identificador!r}"
        )
    return identificador


class Estoque:
    """Estoque de produtos persistido em um arquivo JSON local.

    O estado é carregado na construção e gravado de forma atômica após cada
    operação bem-sucedida. Operações inválidas levantam exceção antes de
    qualquer alteração, portanto não modificam o estado.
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
        with open(self._caminho, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read()
        if not conteudo.strip():
            return
        dados = json.loads(conteudo)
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
        diretorio = os.path.dirname(os.path.abspath(self._caminho))
        os.makedirs(diretorio, exist_ok=True)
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

    def _quantidade_reservada(self, identificador: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in self._reservas.values()
            if reserva["identificador"] == identificador
            and reserva["status"] == "ativa"
        )

    def _disponivel(self, identificador: str) -> int:
        produto = self._obter_produto(identificador)
        return produto["quantidade"] - self._quantidade_reservada(identificador)

    # ------------------------------------------------------------------
    # Cadastro e consulta
    # ------------------------------------------------------------------
    def cadastrar_produto(self, identificador: str, nome: str, preco: Any) -> None:
        _validar_identificador(identificador)
        if identificador in self._produtos:
            raise IdentificadorDuplicadoError(
                f"Identificador já cadastrado: {identificador!r}"
            )
        if not isinstance(nome, str) or not nome.strip():
            raise EstoqueError(f"Nome inválido: {nome!r}")
        valor = _validar_preco(preco)

        self._produtos[identificador] = {
            "nome": nome,
            "preco": str(valor),
            "quantidade": 0,
        }
        self._registrar("cadastro", identificador, 0, {"nome": nome, "preco": str(valor)})
        self._salvar()

    def consultar_quantidade(self, identificador: str) -> int:
        return self._obter_produto(identificador)["quantidade"]

    def consultar_disponivel(self, identificador: str) -> int:
        return self._disponivel(identificador)

    def consultar_produto(self, identificador: str) -> Dict[str, Any]:
        produto = self._obter_produto(identificador)
        return {
            "identificador": identificador,
            "nome": produto["nome"],
            "preco": Decimal(produto["preco"]),
            "quantidade": produto["quantidade"],
            "reservado": self._quantidade_reservada(identificador),
            "disponivel": self._disponivel(identificador),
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
        self._obter_produto(identificador)
        qtd = _validar_quantidade(quantidade)
        disponivel = self._disponivel(identificador)
        if qtd > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível {disponivel} unidade(s) de {identificador!r}, "
                f"solicitado {qtd}"
            )

        self._produtos[identificador]["quantidade"] -= qtd
        self._registrar("saida", identificador, qtd)
        self._salvar()

    def atualizar_preco(self, identificador: str, novo_preco: Any) -> None:
        self._obter_produto(identificador)
        valor = _validar_preco(novo_preco)

        anterior = self._produtos[identificador]["preco"]
        self._produtos[identificador]["preco"] = str(valor)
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
        self._obter_produto(identificador)
        qtd = _validar_quantidade(quantidade)
        disponivel = self._disponivel(identificador)
        if qtd > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível {disponivel} unidade(s) de {identificador!r}, "
                f"solicitado {qtd}"
            )

        reserva_id = f"R{self._proximo_id_reserva:04d}"
        self._proximo_id_reserva += 1
        self._reservas[reserva_id] = {
            "identificador": identificador,
            "quantidade": qtd,
            "status": "ativa",
            "criada_em": datetime.now().isoformat(timespec="microseconds"),
        }
        self._registrar("reserva", identificador, qtd, {"reserva_id": reserva_id})
        self._salvar()
        return reserva_id

    def _obter_reserva_ativa(self, reserva_id: str) -> Dict[str, Any]:
        reserva = self._reservas.get(reserva_id)
        if reserva is None or reserva["status"] != "ativa":
            raise ReservaNaoEncontradaError(
                f"Reserva ativa não encontrada: {reserva_id!r}"
            )
        return reserva

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva_ativa(reserva_id)
        identificador = reserva["identificador"]
        qtd = reserva["quantidade"]

        self._produtos[identificador]["quantidade"] -= qtd
        reserva["status"] = "confirmada"
        self._registrar(
            "confirmacao_reserva", identificador, qtd, {"reserva_id": reserva_id}
        )
        self._salvar()

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva_ativa(reserva_id)
        reserva["status"] = "cancelada"
        self._registrar(
            "cancelamento_reserva", reserva["identificador"], reserva["quantidade"],
            {"reserva_id": reserva_id},
        )
        self._salvar()

    def consultar_reserva(self, reserva_id: str) -> Dict[str, Any]:
        reserva = self._reservas.get(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva não encontrada: {reserva_id!r}")
        return {"reserva_id": reserva_id, **reserva}

    # ------------------------------------------------------------------
    # Histórico
    # ------------------------------------------------------------------
    def obter_historico(self) -> List[Dict[str, Any]]:
        return [dict(evento) for evento in self._historico]
