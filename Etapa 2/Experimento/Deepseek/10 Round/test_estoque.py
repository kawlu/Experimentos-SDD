import os
import tempfile
import unittest
from decimal import Decimal

from estoque import (
    Estoque,
    EstoqueInsuficienteError,
    IdentificadorDuplicadoError,
    PrecoInvalidoError,
    ProdutoNaoCadastradoError,
    QuantidadeInvalidaError,
    ReservaNaoEncontradaError,
)


class EstoqueTestCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self.dir.name, "estoque.json")
        self.estoque = Estoque(self.caminho)

    def tearDown(self):
        self.dir.cleanup()

    def _novo_estoque(self):
        return Estoque(self.caminho)

    def test_cadastro_e_consulta(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)
        produto = self.estoque.consultar_produto("P1")
        self.assertEqual(produto["nome"], "Caneta")
        self.assertEqual(produto["preco"], Decimal("2.50"))

    def test_identificador_duplicado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("P1", "Outra", 3)
        self.assertEqual(self.estoque.consultar_produto("P1")["nome"], "Caneta")

    def test_entrada_e_saida(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar_unidades("P1", 10)
        self.estoque.remover_unidades("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)

    def test_quantidades_invalidas(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar_unidades("P1", 5)
        for invalida in (0, -1, 1.5, "2", True):
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar_unidades("P1", invalida)
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.remover_unidades("P1", invalida)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_saida_acima_do_disponivel(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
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

    def test_atualizar_preco(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.atualizar_preco("P1", "3.75")
        self.assertEqual(self.estoque.consultar_produto("P1")["preco"], Decimal("3.75"))
        for invalido in (-1, "abc", None, True):
            with self.assertRaises(PrecoInvalidoError):
                self.estoque.atualizar_preco("P1", invalido)
        self.assertEqual(self.estoque.consultar_produto("P1")["preco"], Decimal("3.75"))

    def test_valor_total(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.estoque.cadastrar_produto("P2", "Caderno", "10.00")
        self.estoque.adicionar_unidades("P1", 4)
        self.estoque.adicionar_unidades("P2", 3)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("40.00"))

    def test_reserva_bloqueia_retirada(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 3)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 2)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.criar_reserva("P1", 3)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)
        self.assertEqual(self.estoque.consultar_reserva(reserva)["status"], "ativa")

    def test_confirmar_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 3)
        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 2)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 2)
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva(reserva)

    def test_cancelar_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 3)
        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 5)
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva(reserva)

    def test_historico_cronologico(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 2)
        self.estoque.confirmar_reserva(reserva)
        tipos = [evento["tipo"] for evento in self.estoque.obter_historico()]
        self.assertEqual(
            tipos, ["cadastro", "entrada", "reserva", "confirmacao_reserva"]
        )
        datas = [evento["data_hora"] for evento in self.estoque.obter_historico()]
        self.assertEqual(datas, sorted(datas))

    def test_operacoes_invalidas_nao_alteram_estado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar_unidades("P1", 5)
        antes = self.estoque.obter_historico()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 99)
        with self.assertRaises(QuantidadeInvalidaError):
            self.estoque.adicionar_unidades("P1", -5)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.criar_reserva("X", 1)
        self.assertEqual(self.estoque.obter_historico(), antes)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_persistencia(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 2)

        recarregado = self._novo_estoque()
        self.assertEqual(recarregado.consultar_quantidade("P1"), 5)
        self.assertEqual(recarregado.consultar_disponivel("P1"), 3)
        self.assertEqual(recarregado.consultar_reserva(reserva)["status"], "ativa")
        self.assertEqual(len(recarregado.obter_historico()), 3)

        recarregado.confirmar_reserva(reserva)
        terceiro = self._novo_estoque()
        self.assertEqual(terceiro.consultar_quantidade("P1"), 3)
        self.assertEqual(terceiro.calcular_valor_total(), Decimal("7.50"))


if __name__ == "__main__":
    unittest.main()
