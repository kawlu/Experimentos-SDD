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
    """Operação sobre um identificador que não existe no estoque."""


class ProdutoDuplicadoError(EstoqueError):
    """Tentativa de cadastrar um identificador já existente."""


class QuantidadeInvalidaError(EstoqueError):
    """Quantidade não inteira, zero ou negativa."""


class EstoqueInsuficienteError(EstoqueError):
    """Quantidade solicitada maior que a disponível (livre)."""


class ReservaNaoEncontradaError(EstoqueError):
    """Reserva inexistente ou já finalizada."""


class DadosInvalidosError(EstoqueError):
    """Dados de entrada inválidos (nome, preço, identificador)."""


def _para_decimal(valor: Any) -> Decimal:
    """Converte um valor monetário em Decimal com duas casas, sem float."""
    if isinstance(valor, bool):
        raise DadosInvalidosError("Preço inválido: booleano não é um preço.")
    try:
        if isinstance(valor, Decimal):
            dec = valor
        elif isinstance(valor, int):
            dec = Decimal(valor)
        elif isinstance(valor, str):
            dec = Decimal(valor.strip())
        else:
            # float: converte via repr para evitar ruído binário
            dec = Decimal(repr(valor))
    except (InvalidOperation, ValueError, TypeError):
        raise DadosInvalidosError(f"Preço inválido: {valor!r}") from None

    if not dec.is_finite():
        raise DadosInvalidosError(f"Preço inválido: {valor!r}")
    if dec < 0:
        raise DadosInvalidosError("Preço não pode ser negativo.")
    return dec.quantize(Decimal("0.01"))


def _validar_quantidade(quantidade: Any) -> int:
    if isinstance(quantidade, bool) or not isinstance(quantidade, int):
        raise QuantidadeInvalidaError(
            f"Quantidade deve ser um inteiro, recebido: {quantidade!r}"
        )
    if quantidade <= 0:
        raise QuantidadeInvalidaError("Quantidade deve ser maior que zero.")
    return quantidade


def _validar_id(produto_id: Any) -> str:
    if not isinstance(produto_id, str) or not produto_id.strip():
        raise DadosInvalidosError("Identificador deve ser uma string não vazia.")
    return produto_id


class Estoque:
    """Estoque persistido em arquivo JSON.

    Estrutura do arquivo::

        {
          "produtos": {
            "<id>": {"nome": str, "preco": "12.50", "quantidade": int}
          },
          "reservas": {
            "<reserva_id>": {
              "produto_id": str, "quantidade": int,
              "status": "ativa" | "confirmada" | "cancelada",
              "criada_em": iso, "finalizada_em": iso | null
            }
          },
          "historico": [
            {"tipo": str, "produto_id": str, "quantidade": int,
             "detalhes": {...}, "timestamp": iso}
          ],
          "sequencia_reserva": int
        }

    Toda operação é validada antes de qualquer escrita; em caso de erro o
    estado em memória e o arquivo permanecem inalterados.
    """

    def __init__(self, caminho: str = "estoque.json") -> None:
        self.caminho = os.path.abspath(caminho)
        self._produtos: Dict[str, Dict[str, Any]] = {}
        self._reservas: Dict[str, Dict[str, Any]] = {}
        self._historico: List[Dict[str, Any]] = []
        self._sequencia_reserva = 0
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
        except (json.JSONDecodeError, OSError) as exc:
            raise EstoqueError(
                f"Não foi possível ler o arquivo de estoque: {exc}"
            ) from exc

        if not isinstance(dados, dict):
            raise EstoqueError("Arquivo de estoque com formato inválido.")

        produtos = dados.get("produtos", {})
        reservas = dados.get("reservas", {})
        historico = dados.get("historico", [])
        sequencia = dados.get("sequencia_reserva", 0)

        if not isinstance(produtos, dict) or not isinstance(reservas, dict):
            raise EstoqueError("Arquivo de estoque com formato inválido.")
        if not isinstance(historico, list) or not isinstance(sequencia, int):
            raise EstoqueError("Arquivo de estoque com formato inválido.")

        self._produtos = {
            pid: {
                "nome": str(info["nome"]),
                "preco": _para_decimal(info["preco"]),
                "quantidade": int(info["quantidade"]),
            }
            for pid, info in produtos.items()
        }
        self._reservas = {
            rid: {
                "produto_id": str(info["produto_id"]),
                "quantidade": int(info["quantidade"]),
                "status": str(info["status"]),
                "criada_em": info.get("criada_em"),
                "finalizada_em": info.get("finalizada_em"),
            }
            for rid, info in reservas.items()
        }
        self._historico = list(historico)
        self._sequencia_reserva = sequencia

    def _salvar(self) -> None:
        dados = {
            "produtos": {
                pid: {
                    "nome": info["nome"],
                    "preco": str(info["preco"]),
                    "quantidade": info["quantidade"],
                }
                for pid, info in self._produtos.items()
            },
            "reservas": self._reservas,
            "historico": self._historico,
            "sequencia_reserva": self._sequencia_reserva,
        }
        diretorio = os.path.dirname(self.caminho) or "."
        os.makedirs(diretorio, exist_ok=True)
        fd, temporario = tempfile.mkstemp(dir=diretorio, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as arquivo:
                json.dump(dados, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, self.caminho)
        except BaseException:
            if os.path.exists(temporario):
                os.remove(temporario)
            raise

    # ------------------------------------------------------------------ #
    # Auxiliares
    # ------------------------------------------------------------------ #
    @staticmethod
    def _agora() -> str:
        return datetime.now().isoformat(timespec="seconds")

    def _registrar(self, tipo: str, produto_id: str, quantidade: int,
                   **detalhes: Any) -> None:
        self._historico.append({
            "tipo": tipo,
            "produto_id": produto_id,
            "quantidade": quantidade,
            "detalhes": detalhes,
            "timestamp": self._agora(),
        })

    def _obter_produto(self, produto_id: str) -> Dict[str, Any]:
        produto_id = _validar_id(produto_id)
        if produto_id not in self._produtos:
            raise ProdutoNaoCadastradoError(
                f"Produto não cadastrado: {produto_id!r}"
            )
        return self._produtos[produto_id]

    def _quantidade_reservada(self, produto_id: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in self._reservas.values()
            if reserva["produto_id"] == produto_id
            and reserva["status"] == "ativa"
        )

    def _disponivel(self, produto_id: str) -> int:
        produto = self._produtos[produto_id]
        return produto["quantidade"] - self._quantidade_reservada(produto_id)

    # ------------------------------------------------------------------ #
    # Cadastro e consulta
    # ------------------------------------------------------------------ #
    def cadastrar_produto(self, produto_id: str, nome: str,
                          preco: Any) -> None:
        produto_id = _validar_id(produto_id)
        if produto_id in self._produtos:
            raise ProdutoDuplicadoError(
                f"Identificador já cadastrado: {produto_id!r}"
            )
        if not isinstance(nome, str) or not nome.strip():
            raise DadosInvalidosError("Nome do produto não pode ser vazio.")
        preco_dec = _para_decimal(preco)

        self._produtos[produto_id] = {
            "nome": nome.strip(),
            "preco": preco_dec,
            "quantidade": 0,
        }
        self._registrar("cadastro", produto_id, 0,
                        nome=nome.strip(), preco=str(preco_dec))
        self._salvar()

    def consultar_quantidade(self, produto_id: str) -> int:
        return self._obter_produto(produto_id)["quantidade"]

    def consultar_disponivel(self, produto_id: str) -> int:
        self._obter_produto(produto_id)
        return self._disponivel(produto_id)

    def consultar_produto(self, produto_id: str) -> Dict[str, Any]:
        produto = self._obter_produto(produto_id)
        return {
            "id": produto_id,
            "nome": produto["nome"],
            "preco": produto["preco"],
            "quantidade": produto["quantidade"],
            "reservado": self._quantidade_reservada(produto_id),
            "disponivel": self._disponivel(produto_id),
        }

    def listar_produtos(self) -> List[Dict[str, Any]]:
        return [self.consultar_produto(pid) for pid in self._produtos]

    def valor_total(self) -> Decimal:
        return sum(
            (info["preco"] * info["quantidade"]
             for info in self._produtos.values()),
            Decimal("0.00"),
        ).quantize(Decimal("0.01"))

    # ------------------------------------------------------------------ #
    # Movimentações
    # ------------------------------------------------------------------ #
    def adicionar(self, produto_id: str, quantidade: int) -> None:
        produto = self._obter_produto(produto_id)
        quantidade = _validar_quantidade(quantidade)

        produto["quantidade"] += quantidade
        self._registrar("entrada", produto_id, quantidade)
        self._salvar()

    def remover(self, produto_id: str, quantidade: int) -> None:
        self._obter_produto(produto_id)
        quantidade = _validar_quantidade(quantidade)
        disponivel = self._disponivel(produto_id)
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível para retirada: {disponivel}; "
                f"solicitado: {quantidade}."
            )

        self._produtos[produto_id]["quantidade"] -= quantidade
        self._registrar("saida", produto_id, quantidade)
        self._salvar()

    def atualizar_preco(self, produto_id: str, preco: Any) -> None:
        produto = self._obter_produto(produto_id)
        preco_dec = _para_decimal(preco)

        anterior = produto["preco"]
        produto["preco"] = preco_dec
        self._registrar("preco", produto_id, 0,
                        preco_anterior=str(anterior), preco_novo=str(preco_dec))
        self._salvar()

    # ------------------------------------------------------------------ #
    # Reservas
    # ------------------------------------------------------------------ #
    def criar_reserva(self, produto_id: str, quantidade: int) -> str:
        self._obter_produto(produto_id)
        quantidade = _validar_quantidade(quantidade)
        disponivel = self._disponivel(produto_id)
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Disponível para reserva: {disponivel}; "
                f"solicitado: {quantidade}."
            )

        self._sequencia_reserva += 1
        reserva_id = f"R{self._sequencia_reserva:06d}"
        self._reservas[reserva_id] = {
            "produto_id": produto_id,
            "quantidade": quantidade,
            "status": "ativa",
            "criada_em": self._agora(),
            "finalizada_em": None,
        }
        self._registrar("reserva", produto_id, quantidade,
                        reserva_id=reserva_id)
        self._salvar()
        return reserva_id

    def _obter_reserva_ativa(self, reserva_id: str) -> Dict[str, Any]:
        if not isinstance(reserva_id, str) or reserva_id not in self._reservas:
            raise ReservaNaoEncontradaError(
                f"Reserva não encontrada: {reserva_id!r}"
            )
        reserva = self._reservas[reserva_id]
        if reserva["status"] != "ativa":
            raise ReservaNaoEncontradaError(
                f"Reserva {reserva_id!r} já está {reserva['status']}."
            )
        return reserva

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva_ativa(reserva_id)
        produto_id = reserva["produto_id"]
        quantidade = reserva["quantidade"]
        produto = self._produtos[produto_id]

        # A quantidade reservada está garantida, mas validamos por segurança.
        if produto["quantidade"] < quantidade:
            raise EstoqueInsuficienteError(
                "Estoque físico insuficiente para confirmar a reserva."
            )

        produto["quantidade"] -= quantidade
        reserva["status"] = "confirmada"
        reserva["finalizada_em"] = self._agora()
        self._registrar("confirmacao", produto_id, quantidade,
                        reserva_id=reserva_id)
        self._salvar()

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva_ativa(reserva_id)
        reserva["status"] = "cancelada"
        reserva["finalizada_em"] = self._agora()
        self._registrar("cancelamento", reserva["produto_id"],
                        reserva["quantidade"], reserva_id=reserva_id)
        self._salvar()

    def consultar_reserva(self, reserva_id: str) -> Dict[str, Any]:
        if not isinstance(reserva_id, str) or reserva_id not in self._reservas:
            raise ReservaNaoEncontradaError(
                f"Reserva não encontrada: {reserva_id!r}"
            )
        return {"id": reserva_id, **self._reservas[reserva_id]}

    # ------------------------------------------------------------------ #
    # Histórico
    # ------------------------------------------------------------------ #
    def historico(self) -> List[Dict[str, Any]]:
        """Cópia do histórico em ordem cronológica de registro."""
        return [dict(entrada) for entrada in self._historico]
