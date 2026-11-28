import os
import tempfile
import unittest
from decimal import Decimal

from estoque import (
    Estoque,
    EstoqueInsuficienteError,
    IdentificadorDuplicadoError,
    ProdutoNaoCadastradoError,
    QuantidadeInvalidaError,
    ReservaJaFinalizadaError,
    ReservaNaoEncontradaError,
)


class EstoqueTestCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self.dir.name, "estoque.json")
        self.estoque = Estoque(self.caminho)

    def tearDown(self):
        self.dir.cleanup()

    def _reabrir(self):
        return Estoque(self.caminho)

    def test_cadastro_e_consulta(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)
        self.assertEqual(self.estoque.consultar_produto("P1")["preco"], Decimal("2.50"))

    def test_identificador_duplicado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("P1", "Outra", 1.0)
        self.assertEqual(self.estoque.consultar_produto("P1")["nome"], "Caneta")

    def test_entrada_e_saida(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        self.estoque.remover_unidades("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)

    def test_quantidades_invalidas(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        for invalida in (0, -1, 1.5, "2", True):
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar_unidades("P1", invalida)
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.remover_unidades("P1", invalida)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_saida_acima_do_disponivel(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 3)

    def test_produto_nao_cadastrado(self):
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.adicionar_unidades("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.remover_unidades("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.consultar_quantidade("X")
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.atualizar_preco("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.criar_reserva("X", 1)

    def test_atualizar_preco_e_valor_total(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.cadastrar_produto("P2", "Lápis", 1.25)
        self.estoque.adicionar_unidades("P1", 4)
        self.estoque.adicionar_unidades("P2", 8)
        self.estoque.atualizar_preco("P1", "3.00")
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("22.00"))

    def test_preco_invalido(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        for invalido in (-1, "abc", None, float("nan")):
            with self.assertRaises(Exception):
                self.estoque.atualizar_preco("P1", invalido)
        self.assertEqual(self.estoque.consultar_produto("P1")["preco"], Decimal("2.5"))

    def test_reserva_bloqueia_retirada(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        self.estoque.criar_reserva("P1", 6)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 4)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 5)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.criar_reserva("P1", 5)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 10)

    def test_confirmar_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        rid = self.estoque.criar_reserva("P1", 4)
        self.estoque.confirmar_reserva(rid)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 6)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.confirmar_reserva(rid)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.cancelar_reserva(rid)

    def test_cancelar_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        rid = self.estoque.criar_reserva("P1", 4)
        self.estoque.cancelar_reserva(rid)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 10)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 10)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.confirmar_reserva(rid)

    def test_reserva_inexistente(self):
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva("R9999")
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva("R9999")

    def test_historico_cronologico(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        rid = self.estoque.criar_reserva("P1", 3)
        self.estoque.confirmar_reserva(rid)
        tipos = [e["tipo"] for e in self.estoque.obter_historico()]
        self.assertEqual(
            tipos, ["cadastro", "entrada", "reserva", "confirmacao_reserva"]
        )
        datas = [e["data_hora"] for e in self.estoque.obter_historico()]
        self.assertEqual(datas, sorted(datas))

    def test_operacao_invalida_nao_altera_estado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        antes = self.estoque.obter_historico()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 6)
        with self.assertRaises(QuantidadeInvalidaError):
            self.estoque.adicionar_unidades("P1", -3)
        self.assertEqual(self.estoque.obter_historico(), antes)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_persistencia(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        rid = self.estoque.criar_reserva("P1", 4)

        reaberto = self._reabrir()
        self.assertEqual(reaberto.consultar_quantidade("P1"), 10)
        self.assertEqual(reaberto.consultar_disponivel("P1"), 6)
        self.assertEqual(reaberto.consultar_reserva(rid)["status"], "ativa")
        self.assertEqual(len(reaberto.obter_historico()), 3)

        reaberto.confirmar_reserva(rid)
        terceiro = self._reabrir()
        self.assertEqual(terceiro.consultar_quantidade("P1"), 6)
        self.assertEqual(terceiro.consultar_reserva(rid)["status"], "confirmada")


if __name__ == "__main__":
    unittest.main()
