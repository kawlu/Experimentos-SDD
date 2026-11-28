"""Sistema de controle de estoque com persistência em arquivo JSON local.

Sem dependências externas: usa apenas a biblioteca padrão do Python.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime
from typing import Any, Dict, List, Optional


class EstoqueError(Exception):
    """Erro base para operações inválidas do estoque."""


class ProdutoNaoCadastradoError(EstoqueError):
    """Operação sobre um produto que não existe."""


class ProdutoJaCadastradoError(EstoqueError):
    """Tentativa de cadastrar um identificador duplicado."""


class QuantidadeInvalidaError(EstoqueError):
    """Quantidade não inteira ou não positiva."""


class EstoqueInsuficienteError(EstoqueError):
    """Quantidade solicitada maior que a disponível (livre de reservas)."""


class ReservaNaoEncontradaError(EstoqueError):
    """Reserva inexistente ou já finalizada."""


class PrecoInvalidoError(EstoqueError):
    """Preço inválido (não numérico ou negativo)."""


class Estoque:
    """Estoque de produtos persistido em um arquivo JSON.

    Estrutura do arquivo::

        {
          "produtos": {
            "<id>": {"nome": str, "preco": float, "quantidade": int}
          },
          "reservas": {
            "<id_reserva>": {"produto": str, "quantidade": int,
                             "status": "ativa"|"confirmada"|"cancelada",
                             "criada_em": str, "finalizada_em": str|null}
          },
          "historico": [
            {"tipo": str, "produto": str|null, "quantidade": int|null,
             "detalhes": {...}, "data_hora": str}
          ]
        }
    """

    def __init__(self, caminho_arquivo: str = "estoque.json") -> None:
        self.caminho_arquivo = caminho_arquivo
        self._dados: Dict[str, Any] = {
            "produtos": {},
            "reservas": {},
            "historico": [],
        }
        self._carregar()

    # ------------------------------------------------------------------
    # Persistência
    # ------------------------------------------------------------------
    def _carregar(self) -> None:
        if not os.path.exists(self.caminho_arquivo):
            return
        try:
            with open(self.caminho_arquivo, "r", encoding="utf-8") as arquivo:
                conteudo = arquivo.read()
            if not conteudo.strip():
                return
            dados = json.loads(conteudo)
        except (OSError, json.JSONDecodeError) as erro:
            raise EstoqueError(
                f"Não foi possível carregar o estoque de '{self.caminho_arquivo}': {erro}"
            ) from erro

        if not isinstance(dados, dict):
            raise EstoqueError("Arquivo de estoque inválido: esperado um objeto JSON.")

        self._dados = {
            "produtos": dados.get("produtos", {}) or {},
            "reservas": dados.get("reservas", {}) or {},
            "historico": dados.get("historico", []) or [],
        }

    def _salvar(self) -> None:
        """Grava o estado de forma atômica (arquivo temporário + replace)."""
        diretorio = os.path.dirname(os.path.abspath(self.caminho_arquivo))
        os.makedirs(diretorio, exist_ok=True)
        descritor, temporario = tempfile.mkstemp(
            dir=diretorio, prefix=".estoque_", suffix=".tmp"
        )
        try:
            with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
                json.dump(self._dados, arquivo, ensure_ascii=False, indent=2)
                arquivo.flush()
                os.fsync(arquivo.fileno())
            os.replace(temporario, self.caminho_arquivo)
        except BaseException:
            if os.path.exists(temporario):
                os.remove(temporario)
            raise

    # ------------------------------------------------------------------
    # Utilitários internos
    # ------------------------------------------------------------------
    @staticmethod
    def _agora() -> str:
        return datetime.now().isoformat(timespec="seconds")

    @staticmethod
    def _validar_quantidade(quantidade: Any) -> int:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int):
            raise QuantidadeInvalidaError(
                f"Quantidade deve ser um inteiro, recebido: {quantidade!r}."
            )
        if quantidade <= 0:
            raise QuantidadeInvalidaError(
                f"Quantidade deve ser maior que zero, recebido: {quantidade}."
            )
        return quantidade

    @staticmethod
    def _validar_preco(preco: Any) -> float:
        if isinstance(preco, bool) or not isinstance(preco, (int, float)):
            raise PrecoInvalidoError(f"Preço deve ser numérico, recebido: {preco!r}.")
        preco_float = float(preco)
        if preco_float < 0:
            raise PrecoInvalidoError(f"Preço não pode ser negativo: {preco_float}.")
        return preco_float

    def _obter_produto(self, produto_id: str) -> Dict[str, Any]:
        produto = self._dados["produtos"].get(produto_id)
        if produto is None:
            raise ProdutoNaoCadastradoError(
                f"Produto '{produto_id}' não está cadastrado."
            )
        return produto

    def _quantidade_reservada(self, produto_id: str) -> int:
        return sum(
            reserva["quantidade"]
            for reserva in self._dados["reservas"].values()
            if reserva["produto"] == produto_id and reserva["status"] == "ativa"
        )

    def _registrar(
        self,
        tipo: str,
        produto: Optional[str] = None,
        quantidade: Optional[int] = None,
        **detalhes: Any,
    ) -> None:
        self._dados["historico"].append(
            {
                "tipo": tipo,
                "produto": produto,
                "quantidade": quantidade,
                "detalhes": detalhes,
                "data_hora": self._agora(),
            }
        )

    def _proxima_reserva_id(self) -> str:
        numero = len(self._dados["reservas"]) + 1
        while f"R{numero:04d}" in self._dados["reservas"]:
            numero += 1
        return f"R{numero:04d}"

    # ------------------------------------------------------------------
    # Cadastro e consulta
    # ------------------------------------------------------------------
    def cadastrar_produto(self, produto_id: str, nome: str, preco: float) -> None:
        if not isinstance(produto_id, str) or not produto_id.strip():
            raise EstoqueError("Identificador do produto deve ser um texto não vazio.")
        if not isinstance(nome, str) or not nome.strip():
            raise EstoqueError("Nome do produto deve ser um texto não vazio.")
        if produto_id in self._dados["produtos"]:
            raise ProdutoJaCadastradoError(
                f"Já existe um produto com o identificador '{produto_id}'."
            )
        preco_validado = self._validar_preco(preco)

        self._dados["produtos"][produto_id] = {
            "nome": nome.strip(),
            "preco": preco_validado,
            "quantidade": 0,
        }
        self._registrar("cadastro", produto_id, detalhes={"nome": nome.strip(), "preco": preco_validado})
        self._salvar()

    def consultar_quantidade(self, produto_id: str) -> int:
        return self._obter_produto(produto_id)["quantidade"]

    def consultar_disponivel(self, produto_id: str) -> int:
        """Quantidade livre (total menos unidades reservadas)."""
        produto = self._obter_produto(produto_id)
        return produto["quantidade"] - self._quantidade_reservada(produto_id)

    def consultar_produto(self, produto_id: str) -> Dict[str, Any]:
        produto = self._obter_produto(produto_id)
        return {
            "id": produto_id,
            "nome": produto["nome"],
            "preco": produto["preco"],
            "quantidade": produto["quantidade"],
            "reservado": self._quantidade_reservada(produto_id),
            "disponivel": produto["quantidade"] - self._quantidade_reservada(produto_id),
        }

    def listar_produtos(self) -> List[Dict[str, Any]]:
        return [self.consultar_produto(pid) for pid in self._dados["produtos"]]

    # ------------------------------------------------------------------
    # Movimentações
    # ------------------------------------------------------------------
    def adicionar_unidades(self, produto_id: str, quantidade: int) -> int:
        self._obter_produto(produto_id)
        quantidade = self._validar_quantidade(quantidade)

        self._dados["produtos"][produto_id]["quantidade"] += quantidade
        self._registrar("entrada", produto_id, quantidade)
        self._salvar()
        return self._dados["produtos"][produto_id]["quantidade"]

    def remover_unidades(self, produto_id: str, quantidade: int) -> int:
        self._obter_produto(produto_id)
        quantidade = self._validar_quantidade(quantidade)

        disponivel = self.consultar_disponivel(produto_id)
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Produto '{produto_id}': solicitado {quantidade}, "
                f"disponível {disponivel} (reservas não podem ser retiradas)."
            )

        self._dados["produtos"][produto_id]["quantidade"] -= quantidade
        self._registrar("saida", produto_id, quantidade)
        self._salvar()
        return self._dados["produtos"][produto_id]["quantidade"]

    def atualizar_preco(self, produto_id: str, novo_preco: float) -> float:
        produto = self._obter_produto(produto_id)
        preco_validado = self._validar_preco(novo_preco)

        anterior = produto["preco"]
        produto["preco"] = preco_validado
        self._registrar(
            "atualizacao_preco",
            produto_id,
            detalhes={"preco_anterior": anterior, "preco_novo": preco_validado},
        )
        self._salvar()
        return preco_validado

    def valor_total(self) -> float:
        return round(
            sum(p["preco"] * p["quantidade"] for p in self._dados["produtos"].values()),
            2,
        )

    # ------------------------------------------------------------------
    # Reservas
    # ------------------------------------------------------------------
    def criar_reserva(self, produto_id: str, quantidade: int) -> str:
        self._obter_produto(produto_id)
        quantidade = self._validar_quantidade(quantidade)

        disponivel = self.consultar_disponivel(produto_id)
        if quantidade > disponivel:
            raise EstoqueInsuficienteError(
                f"Produto '{produto_id}': solicitado {quantidade}, "
                f"disponível {disponivel} para reserva."
            )

        reserva_id = self._proxima_reserva_id()
        self._dados["reservas"][reserva_id] = {
            "produto": produto_id,
            "quantidade": quantidade,
            "status": "ativa",
            "criada_em": self._agora(),
            "finalizada_em": None,
        }
        self._registrar("reserva", produto_id, quantidade, reserva=reserva_id)
        self._salvar()
        return reserva_id

    def _obter_reserva_ativa(self, reserva_id: str) -> Dict[str, Any]:
        reserva = self._dados["reservas"].get(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva '{reserva_id}' não existe.")
        if reserva["status"] != "ativa":
            raise ReservaNaoEncontradaError(
                f"Reserva '{reserva_id}' já está {reserva['status']}."
            )
        return reserva

    def confirmar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva_ativa(reserva_id)
        produto_id = reserva["produto"]
        quantidade = reserva["quantidade"]

        produto = self._obter_produto(produto_id)
        if produto["quantidade"] < quantidade:
            raise EstoqueInsuficienteError(
                f"Produto '{produto_id}': estoque físico insuficiente para "
                f"confirmar a reserva '{reserva_id}'."
            )

        produto["quantidade"] -= quantidade
        reserva["status"] = "confirmada"
        reserva["finalizada_em"] = self._agora()
        self._registrar(
            "confirmacao_reserva", produto_id, quantidade, reserva=reserva_id
        )
        self._salvar()

    def cancelar_reserva(self, reserva_id: str) -> None:
        reserva = self._obter_reserva_ativa(reserva_id)
        reserva["status"] = "cancelada"
        reserva["finalizada_em"] = self._agora()
        self._registrar(
            "cancelamento_reserva",
            reserva["produto"],
            reserva["quantidade"],
            reserva=reserva_id,
        )
        self._salvar()

    def consultar_reserva(self, reserva_id: str) -> Dict[str, Any]:
        reserva = self._dados["reservas"].get(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"Reserva '{reserva_id}' não existe.")
        return {"id": reserva_id, **reserva}

    # ------------------------------------------------------------------
    # Histórico
    # ------------------------------------------------------------------
    def historico(self) -> List[Dict[str, Any]]:
        """Histórico cronológico (mais antigo primeiro) das movimentações."""
        return [dict(registro) for registro in self._dados["historico"]]
