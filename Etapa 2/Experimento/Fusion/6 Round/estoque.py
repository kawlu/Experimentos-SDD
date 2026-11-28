import json
import os
import tempfile
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from threading import RLock
from typing import Any
from uuid import uuid4


class Estoque:
    """Estoque persistido em arquivo JSON local."""

    def __init__(self, arquivo: str | os.PathLike[str] = "estoque.json") -> None:
        self.arquivo = Path(arquivo)
        self._lock = RLock()
        if self.arquivo.exists():
            with self.arquivo.open("r", encoding="utf-8") as file:
                estado = json.load(file)
            self._validar_estado(estado)
            self._produtos = estado["produtos"]
            self._reservas = estado["reservas"]
            self._historico = estado["historico"]
        else:
            self._produtos: dict[str, dict[str, Any]] = {}
            self._reservas: dict[str, dict[str, Any]] = {}
            self._historico: list[dict[str, Any]] = []
            self._persistir(self._produtos, self._reservas, self._historico)

    @staticmethod
    def _validar_estado(estado: Any) -> None:
        if (
            not isinstance(estado, dict)
            or not isinstance(estado.get("produtos"), dict)
            or not isinstance(estado.get("reservas"), dict)
            or not isinstance(estado.get("historico"), list)
        ):
            raise ValueError("Arquivo de estoque inválido ou corrompido.")

    @staticmethod
    def _validar_quantidade(quantidade: int) -> None:
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise ValueError("A quantidade deve ser um inteiro positivo.")

    @staticmethod
    def _validar_preco(preco: Decimal | int | float | str) -> str:
        if isinstance(preco, bool):
            raise ValueError("O preço deve ser um número não negativo.")
        try:
            valor = Decimal(str(preco))
        except (InvalidOperation, ValueError):
            raise ValueError("O preço deve ser um número não negativo.") from None
        if not valor.is_finite() or valor < 0:
            raise ValueError("O preço deve ser um número não negativo.")
        return str(valor)

    @staticmethod
    def _validar_identificador(identificador: str) -> None:
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("O identificador deve ser uma string não vazia.")

    @staticmethod
    def _validar_nome(nome: str) -> None:
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome deve ser uma string não vazia.")

    def _persistir(
        self,
        produtos: dict[str, dict[str, Any]],
        reservas: dict[str, dict[str, Any]],
        historico: list[dict[str, Any]],
    ) -> None:
        self.arquivo.parent.mkdir(parents=True, exist_ok=True)
        estado = {
            "produtos": produtos,
            "reservas": reservas,
            "historico": historico,
        }
        temp_path: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                "w",
                encoding="utf-8",
                dir=self.arquivo.parent,
                delete=False,
            ) as file:
                temp_path = file.name
                json.dump(estado, file, ensure_ascii=False, indent=2)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp_path, self.arquivo)
        finally:
            if temp_path is not None and os.path.exists(temp_path):
                os.unlink(temp_path)

    def _registrar(
        self,
        historico: list[dict[str, Any]],
        tipo: str,
        **detalhes: Any,
    ) -> None:
        agora = datetime.now(timezone.utc)
        if historico:
            ultimo = datetime.fromisoformat(historico[-1]["data"])
            agora = max(agora, ultimo + timedelta(microseconds=1))
        historico.append(
            {
                "data": agora.isoformat(),
                "tipo": tipo,
                **detalhes,
            }
        )

    def _alterar(self, operacao: Any) -> Any:
        with self._lock:
            produtos = json.loads(json.dumps(self._produtos))
            reservas = json.loads(json.dumps(self._reservas))
            historico = json.loads(json.dumps(self._historico))
            resultado = operacao(produtos, reservas, historico)
            self._persistir(produtos, reservas, historico)
            self._produtos = produtos
            self._reservas = reservas
            self._historico = historico
            return resultado

    def cadastrar_produto(
        self,
        identificador: str,
        nome: str,
        preco_unitario: Decimal | int | float | str,
    ) -> None:
        self._validar_identificador(identificador)
        self._validar_nome(nome)
        preco = self._validar_preco(preco_unitario)

        def operacao(produtos: dict[str, dict[str, Any]], reservas: dict[str, Any], historico: list[dict[str, Any]]) -> None:
            if identificador in produtos:
                raise ValueError(f"Produto já cadastrado: {identificador}")
            produtos[identificador] = {
                "nome": nome.strip(),
                "preco_unitario": preco,
                "quantidade": 0,
            }
            self._registrar(historico, "cadastro", identificador=identificador)

        self._alterar(operacao)

    def adicionar(self, identificador: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)

        def operacao(produtos: dict[str, dict[str, Any]], reservas: dict[str, Any], historico: list[dict[str, Any]]) -> None:
            produto = self._produto_cadastrado(produtos, identificador)
            produto["quantidade"] += quantidade
            self._registrar(
                historico, "entrada", identificador=identificador, quantidade=quantidade
            )

        self._alterar(operacao)

    def remover(self, identificador: str, quantidade: int) -> None:
        self._validar_quantidade(quantidade)

        def operacao(produtos: dict[str, dict[str, Any]], reservas: dict[str, Any], historico: list[dict[str, Any]]) -> None:
            produto = self._produto_cadastrado(produtos, identificador)
            reservada = sum(
                reserva["quantidade"]
                for reserva in reservas.values()
                if reserva["identificador"] == identificador and reserva["status"] == "ativa"
            )
            disponivel = produto["quantidade"] - reservada
            if quantidade > disponivel:
                raise ValueError("Quantidade indisponível para retirada.")
            produto["quantidade"] -= quantidade
            self._registrar(
                historico, "retirada", identificador=identificador, quantidade=quantidade
            )

        self._alterar(operacao)

    def consultar_quantidade_disponivel(self, identificador: str) -> int:
        with self._lock:
            produto = self._produto_cadastrado(self._produtos, identificador)
            reservada = sum(
                reserva["quantidade"]
                for reserva in self._reservas.values()
                if reserva["identificador"] == identificador and reserva["status"] == "ativa"
            )
            return produto["quantidade"] - reservada

    def atualizar_preco(
        self, identificador: str, preco_unitario: Decimal | int | float | str
    ) -> None:
        preco = self._validar_preco(preco_unitario)

        def operacao(produtos: dict[str, dict[str, Any]], reservas: dict[str, Any], historico: list[dict[str, Any]]) -> None:
            produto = self._produto_cadastrado(produtos, identificador)
            produto["preco_unitario"] = preco
            self._registrar(
                historico,
                "atualizacao_preco",
                identificador=identificador,
                preco_unitario=preco,
            )

        self._alterar(operacao)

    def calcular_valor_total(self) -> Decimal:
        with self._lock:
            return sum(
                (
                    Decimal(produto["preco_unitario"]) * produto["quantidade"]
                    for produto in self._produtos.values()
                ),
                Decimal("0"),
            )

    def reservar(self, identificador: str, quantidade: int) -> str:
        self._validar_quantidade(quantidade)
        reserva_id = str(uuid4())

        def operacao(produtos: dict[str, dict[str, Any]], reservas: dict[str, Any], historico: list[dict[str, Any]]) -> str:
            produto = self._produto_cadastrado(produtos, identificador)
            reservada = sum(
                reserva["quantidade"]
                for reserva in reservas.values()
                if reserva["identificador"] == identificador and reserva["status"] == "ativa"
            )
            if quantidade > produto["quantidade"] - reservada:
                raise ValueError("Quantidade indisponível para reserva.")
            reservas[reserva_id] = {
                "identificador": identificador,
                "quantidade": quantidade,
                "status": "ativa",
            }
            self._registrar(
                historico,
                "reserva",
                reserva_id=reserva_id,
                identificador=identificador,
                quantidade=quantidade,
            )
            return reserva_id

        return self._alterar(operacao)

    def confirmar_reserva(self, reserva_id: str) -> None:
        def operacao(produtos: dict[str, dict[str, Any]], reservas: dict[str, Any], historico: list[dict[str, Any]]) -> None:
            reserva = self._reserva_ativa(reservas, reserva_id)
            produto = self._produto_cadastrado(produtos, reserva["identificador"])
            produto["quantidade"] -= reserva["quantidade"]
            reserva["status"] = "confirmada"
            self._registrar(
                historico,
                "reserva_confirmada",
                reserva_id=reserva_id,
                identificador=reserva["identificador"],
                quantidade=reserva["quantidade"],
            )

        self._alterar(operacao)

    def cancelar_reserva(self, reserva_id: str) -> None:
        def operacao(produtos: dict[str, dict[str, Any]], reservas: dict[str, Any], historico: list[dict[str, Any]]) -> None:
            reserva = self._reserva_ativa(reservas, reserva_id)
            reserva["status"] = "cancelada"
            self._registrar(
                historico,
                "reserva_cancelada",
                reserva_id=reserva_id,
                identificador=reserva["identificador"],
                quantidade=reserva["quantidade"],
            )

        self._alterar(operacao)

    def historico(self) -> list[dict[str, Any]]:
        with self._lock:
            return json.loads(json.dumps(self._historico))

    @staticmethod
    def _produto_cadastrado(
        produtos: dict[str, dict[str, Any]], identificador: str
    ) -> dict[str, Any]:
        Estoque._validar_identificador(identificador)
        if identificador not in produtos:
            raise KeyError(f"Produto não cadastrado: {identificador}")
        return produtos[identificador]

    @staticmethod
    def _reserva_ativa(
        reservas: dict[str, dict[str, Any]], reserva_id: str
    ) -> dict[str, Any]:
        if not isinstance(reserva_id, str) or not reserva_id.strip():
            raise ValueError("O identificador da reserva deve ser uma string não vazia.")
        if reserva_id not in reservas:
            raise KeyError(f"Reserva não encontrada: {reserva_id}")
        reserva = reservas[reserva_id]
        if reserva["status"] != "ativa":
            raise ValueError(f"A reserva não está ativa: {reserva_id}")
        return reserva
