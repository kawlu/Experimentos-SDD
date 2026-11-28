import json
import os
import tempfile
import uuid
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path


class Estoque:
    """Estoque persistido localmente em um arquivo JSON."""

    def __init__(self, arquivo="estoque.json"):
        self._arquivo = Path(arquivo)
        if self._arquivo.exists():
            with self._arquivo.open(encoding="utf-8") as arquivo_json:
                estado = json.load(arquivo_json)
            if (
                not isinstance(estado, dict)
                or not isinstance(estado.get("produtos"), dict)
                or not isinstance(estado.get("reservas"), dict)
                or not isinstance(estado.get("historico"), list)
            ):
                raise ValueError("O arquivo de estoque possui uma estrutura inválida.")
            self._estado = estado
        else:
            self._estado = {"produtos": {}, "reservas": {}, "historico": []}
            self._salvar(self._estado)

    @staticmethod
    def _validar_identificador(identificador):
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("O identificador deve ser um texto não vazio.")

    @staticmethod
    def _validar_quantidade(quantidade):
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise ValueError("A quantidade deve ser um número inteiro positivo.")

    @staticmethod
    def _validar_preco(preco):
        if isinstance(preco, bool):
            raise ValueError("O preço deve ser um número não negativo.")
        try:
            valor = Decimal(str(preco))
        except (InvalidOperation, ValueError):
            raise ValueError("O preço deve ser um número não negativo.") from None
        if not valor.is_finite() or valor < 0:
            raise ValueError("O preço deve ser um número não negativo.")
        return valor

    def _produto(self, identificador):
        self._validar_identificador(identificador)
        try:
            return self._estado["produtos"][identificador]
        except KeyError:
            raise KeyError(f"Produto não cadastrado: {identificador}") from None

    def _registrar_movimentacao(self, estado, tipo, identificador, **detalhes):
        agora = datetime.now(timezone.utc)
        if estado["historico"]:
            ultima_data = datetime.fromisoformat(
                estado["historico"][-1]["data"].replace("Z", "+00:00")
            )
            agora = max(agora, ultima_data + timedelta(microseconds=1))
        movimentacao = {
            "data": agora.isoformat(timespec="microseconds"),
            "tipo": tipo,
            "produto_id": identificador,
            **detalhes,
        }
        estado["historico"].append(movimentacao)

    def _salvar(self, estado):
        self._arquivo.parent.mkdir(parents=True, exist_ok=True)
        temporario = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._arquivo.parent,
                delete=False,
            ) as arquivo_json:
                temporario = arquivo_json.name
                json.dump(estado, arquivo_json, ensure_ascii=False, indent=2)
                arquivo_json.write("\n")
            os.replace(temporario, self._arquivo)
        finally:
            if temporario is not None and os.path.exists(temporario):
                os.unlink(temporario)

    def _alterar(self, estado):
        self._salvar(estado)
        self._estado = estado

    def cadastrar_produto(self, identificador, nome, preco_unitario):
        self._validar_identificador(identificador)
        if identificador in self._estado["produtos"]:
            raise ValueError(f"Identificador já cadastrado: {identificador}")
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome do produto deve ser um texto não vazio.")
        preco = self._validar_preco(preco_unitario)

        estado = deepcopy(self._estado)
        estado["produtos"][identificador] = {
            "nome": nome,
            "preco_unitario": str(preco),
            "quantidade": 0,
        }
        self._registrar_movimentacao(estado, "cadastro", identificador)
        self._alterar(estado)

    def adicionar_unidades(self, identificador, quantidade):
        produto = self._produto(identificador)
        self._validar_quantidade(quantidade)

        estado = deepcopy(self._estado)
        estado["produtos"][identificador]["quantidade"] = (
            produto["quantidade"] + quantidade
        )
        self._registrar_movimentacao(
            estado, "entrada", identificador, quantidade=quantidade
        )
        self._alterar(estado)

    def remover_unidades(self, identificador, quantidade):
        produto = self._produto(identificador)
        self._validar_quantidade(quantidade)
        disponivel = self.consultar_quantidade_disponivel(identificador)
        if quantidade > disponivel:
            raise ValueError("Quantidade superior à disponibilidade do produto.")

        estado = deepcopy(self._estado)
        estado["produtos"][identificador]["quantidade"] -= quantidade
        self._registrar_movimentacao(
            estado, "saida", identificador, quantidade=quantidade
        )
        self._alterar(estado)

    def consultar_quantidade_disponivel(self, identificador):
        produto = self._produto(identificador)
        reservado = sum(
            reserva["quantidade"]
            for reserva in self._estado["reservas"].values()
            if reserva["produto_id"] == identificador
        )
        return produto["quantidade"] - reservado

    def atualizar_preco(self, identificador, novo_preco):
        self._produto(identificador)
        preco = self._validar_preco(novo_preco)

        estado = deepcopy(self._estado)
        estado["produtos"][identificador]["preco_unitario"] = str(preco)
        self._registrar_movimentacao(
            estado, "atualizacao_preco", identificador, preco_unitario=str(preco)
        )
        self._alterar(estado)

    def calcular_valor_total(self):
        return sum(
            (
                Decimal(produto["preco_unitario"]) * produto["quantidade"]
                for produto in self._estado["produtos"].values()
            ),
            Decimal("0"),
        )

    def reservar(self, identificador, quantidade):
        self._produto(identificador)
        self._validar_quantidade(quantidade)
        if quantidade > self.consultar_quantidade_disponivel(identificador):
            raise ValueError("Quantidade superior à disponibilidade do produto.")

        reserva_id = uuid.uuid4().hex
        estado = deepcopy(self._estado)
        estado["reservas"][reserva_id] = {
            "produto_id": identificador,
            "quantidade": quantidade,
        }
        self._registrar_movimentacao(
            estado,
            "reserva",
            identificador,
            quantidade=quantidade,
            reserva_id=reserva_id,
        )
        self._alterar(estado)
        return reserva_id

    def confirmar_reserva(self, reserva_id):
        if reserva_id not in self._estado["reservas"]:
            raise KeyError(f"Reserva não encontrada: {reserva_id}")

        estado = deepcopy(self._estado)
        reserva = estado["reservas"].pop(reserva_id)
        estado["produtos"][reserva["produto_id"]]["quantidade"] -= reserva["quantidade"]
        self._registrar_movimentacao(
            estado,
            "confirmacao_reserva",
            reserva["produto_id"],
            quantidade=reserva["quantidade"],
            reserva_id=reserva_id,
        )
        self._alterar(estado)

    def cancelar_reserva(self, reserva_id):
        if reserva_id not in self._estado["reservas"]:
            raise KeyError(f"Reserva não encontrada: {reserva_id}")

        estado = deepcopy(self._estado)
        reserva = estado["reservas"].pop(reserva_id)
        self._registrar_movimentacao(
            estado,
            "cancelamento_reserva",
            reserva["produto_id"],
            quantidade=reserva["quantidade"],
            reserva_id=reserva_id,
        )
        self._alterar(estado)

    def obter_historico(self):
        return deepcopy(self._estado["historico"])
