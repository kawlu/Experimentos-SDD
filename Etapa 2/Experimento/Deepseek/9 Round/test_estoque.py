import json
import os
import tempfile
import unittest
from decimal import Decimal

from estoque import (
    DadosInvalidosError,
    Estoque,
    EstoqueInsuficienteError,
    IdentificadorDuplicadoError,
    ProdutoNaoEncontradoError,
    QuantidadeInvalidaError,
    ReservaJaFinalizadaError,
    ReservaNaoEncontradaError,
    UnidadesReservadasError,
)


class EstoqueTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self.tmp.name, "estoque.json")
        self.estoque = Estoque(self.caminho)

    def tearDown(self):
        self.tmp.cleanup()

    def _snapshot(self):
        if not os.path.exists(self.caminho):
            return None
        with open(self.caminho, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)

    # Cadastro ---------------------------------------------------------
    def test_cadastro_e_consulta(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)
        produto = self.estoque.consultar_produto("P1")
        self.assertEqual(produto["nome"], "Caneta")
        self.assertEqual(produto["preco"], Decimal("2.50"))

    def test_identificador_duplicado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("P1", "Outra", 1.0)
        self.assertEqual(len(self.estoque.listar_produtos()), 1)

    def test_cadastro_invalido(self):
        for args in [("", "X", 1), ("P1", "  ", 1), ("P1", "X", -1), ("P1", "X", "abc")]:
            with self.assertRaises(DadosInvalidosError):
                self.estoque.cadastrar_produto(*args)
        self.assertEqual(self.estoque.listar_produtos(), [])

    # Movimentações ----------------------------------------------------
    def test_entrada_e_saida(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.assertEqual(self.estoque.adicionar_unidades("P1", 10), 10)
        self.assertEqual(self.estoque.remover_unidades("P1", 4), 6)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)

    def test_quantidades_invalidas(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        antes = self._snapshot()
        for qtd in [0, -1, 1.5, "3", True]:
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar_unidades("P1", qtd)
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.remover_unidades("P1", qtd)
        self.assertEqual(self._snapshot(), antes)

    def test_saida_acima_do_estoque(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        antes = self._snapshot()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 6)
        self.assertEqual(self._snapshot(), antes)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_produto_inexistente(self):
        antes = self._snapshot()
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.adicionar_unidades("X", 1)
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.remover_unidades("X", 1)
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.consultar_quantidade("X")
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.atualizar_preco("X", 1)
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.criar_reserva("X", 1)
        self.assertEqual(self._snapshot(), antes)

    def test_atualizar_preco_e_valor_total(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.cadastrar_produto("P2", "Lápis", 1.25)
        self.estoque.adicionar_unidades("P1", 4)
        self.estoque.adicionar_unidades("P2", 8)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("20.00"))
        self.estoque.atualizar_preco("P1", 3)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("22.00"))
        with self.assertRaises(DadosInvalidosError):
            self.estoque.atualizar_preco("P1", -5)

    # Reservas ---------------------------------------------------------
    def test_reserva_bloqueia_retirada(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        reserva = self.estoque.criar_reserva("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)
        with self.assertRaises(UnidadesReservadasError):
            self.estoque.remover_unidades("P1", 7)
        with self.assertRaises(UnidadesReservadasError):
            self.estoque.criar_reserva("P1", 7)
        self.assertEqual(self.estoque.remover_unidades("P1", 6), 0)
        self.assertEqual(self.estoque.consultar_reserva(reserva)["status"], "ativa")

    def test_confirmar_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        reserva = self.estoque.criar_reserva("P1", 4)
        self.assertEqual(self.estoque.confirmar_reserva(reserva), 6)
        produto = self.estoque.consultar_produto("P1")
        self.assertEqual(produto["quantidade"], 6)
        self.assertEqual(produto["reservado"], 0)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.confirmar_reserva(reserva)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.cancelar_reserva(reserva)

    def test_cancelar_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        reserva = self.estoque.criar_reserva("P1", 4)
        self.assertEqual(self.estoque.cancelar_reserva(reserva), 10)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 10)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.cancelar_reserva(reserva)

    def test_reserva_inexistente(self):
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva("R999999")
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva("R999999")

    # Histórico e persistência -----------------------------------------
    def test_historico_cronologico(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        reserva = self.estoque.criar_reserva("P1", 3)
        self.estoque.confirmar_reserva(reserva)
        self.estoque.atualizar_preco("P1", 3)
        historico = self.estoque.obter_historico()
        self.assertEqual(
            [e["tipo"] for e in historico],
            ["cadastro", "entrada", "reserva", "confirmacao_reserva", "atualizacao_preco"],
        )
        self.assertEqual([e["sequencia"] for e in historico], [1, 2, 3, 4, 5])
        datas = [e["data_hora"] for e in historico]
        self.assertEqual(datas, sorted(datas))

    def test_persistencia_entre_instancias(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        reserva = self.estoque.criar_reserva("P1", 4)

        outro = Estoque(self.caminho)
        self.assertEqual(outro.consultar_quantidade("P1"), 6)
        self.assertEqual(outro.consultar_reserva(reserva)["status"], "ativa")
        self.assertEqual(len(outro.obter_historico()), 3)
        self.assertEqual(outro.confirmar_reserva(reserva), 6)

        terceiro = Estoque(self.caminho)
        self.assertEqual(terceiro.consultar_produto("P1")["quantidade"], 6)
        self.assertEqual(terceiro.calcular_valor_total(), Decimal("15.00"))

    def test_operacao_invalida_nao_altera_arquivo(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        antes = self._snapshot()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 100)
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("P1", "X", 1)
        self.assertEqual(self._snapshot(), antes)


if __name__ == "__main__":
    unittest.main()
