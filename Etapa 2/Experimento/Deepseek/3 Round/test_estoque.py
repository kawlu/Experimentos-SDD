import os
import tempfile
import unittest
from decimal import Decimal

from estoque import (
    DadosInvalidosError,
    Estoque,
    EstoqueInsuficienteError,
    ProdutoDuplicadoError,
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
        self.assertEqual(self.estoque.consultar_produto("P1")["nome"], "Caneta")

    def test_identificador_duplicado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        with self.assertRaises(ProdutoDuplicadoError):
            self.estoque.cadastrar_produto("P1", "Outra", 3)
        self.assertEqual(self.estoque.consultar_produto("P1")["nome"], "Caneta")

    def test_entrada_e_saida(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar("P1", 10)
        self.estoque.remover("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)

    def test_quantidades_invalidas(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar("P1", 5)
        for invalida in (0, -1, 1.5, "2", True):
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar("P1", invalida)
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.remover("P1", invalida)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_retirada_acima_do_disponivel(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar("P1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 3)

    def test_produto_nao_cadastrado(self):
        for operacao in (
            lambda: self.estoque.adicionar("X", 1),
            lambda: self.estoque.remover("X", 1),
            lambda: self.estoque.consultar_quantidade("X"),
            lambda: self.estoque.atualizar_preco("X", 1),
            lambda: self.estoque.criar_reserva("X", 1),
        ):
            with self.assertRaises(ProdutoNaoCadastradoError):
                operacao()

    def test_atualizar_preco_e_valor_total(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.estoque.cadastrar_produto("P2", "Lápis", "1.25")
        self.estoque.adicionar("P1", 4)
        self.estoque.adicionar("P2", 2)
        self.estoque.atualizar_preco("P1", "3.00")
        self.assertEqual(self.estoque.valor_total(), Decimal("14.50"))

    def test_preco_invalido_nao_altera_estado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        for invalido in (-1, "abc", None, float("nan")):
            with self.assertRaises(DadosInvalidosError):
                self.estoque.atualizar_preco("P1", invalido)
        self.assertEqual(self.estoque.consultar_produto("P1")["preco"],
                         Decimal("2.00"))

    def test_reserva_bloqueia_retirada_e_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar("P1", 5)
        self.estoque.criar_reserva("P1", 3)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 2)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover("P1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.criar_reserva("P1", 3)
        self.estoque.remover("P1", 2)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 3)

    def test_confirmar_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar("P1", 5)
        rid = self.estoque.criar_reserva("P1", 3)
        self.estoque.confirmar_reserva(rid)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 2)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 2)
        self.assertEqual(self.estoque.consultar_reserva(rid)["status"],
                         "confirmada")
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva(rid)

    def test_cancelar_reserva_libera_unidades(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar("P1", 5)
        rid = self.estoque.criar_reserva("P1", 3)
        self.estoque.cancelar_reserva(rid)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 5)
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva(rid)
        self.estoque.remover("P1", 5)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)

    def test_reserva_inexistente(self):
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva("R999999")

    def test_historico_cronologico(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar("P1", 5)
        rid = self.estoque.criar_reserva("P1", 2)
        self.estoque.confirmar_reserva(rid)
        tipos = [e["tipo"] for e in self.estoque.historico()]
        self.assertEqual(tipos, ["cadastro", "entrada", "reserva",
                                 "confirmacao"])

    def test_operacao_invalida_nao_altera_arquivo(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2)
        self.estoque.adicionar("P1", 5)
        with open(self.caminho, "rb") as f:
            antes = f.read()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover("P1", 99)
        with self.assertRaises(ProdutoDuplicadoError):
            self.estoque.cadastrar_produto("P1", "X", 1)
        with open(self.caminho, "rb") as f:
            self.assertEqual(f.read(), antes)

    def test_persistencia_entre_instancias(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.estoque.adicionar("P1", 5)
        rid = self.estoque.criar_reserva("P1", 2)

        outro = self._novo_estoque()
        self.assertEqual(outro.consultar_quantidade("P1"), 5)
        self.assertEqual(outro.consultar_disponivel("P1"), 3)
        self.assertEqual(outro.consultar_reserva(rid)["status"], "ativa")
        self.assertEqual(len(outro.historico()), 3)

        outro.confirmar_reserva(rid)
        terceiro = self._novo_estoque()
        self.assertEqual(terceiro.consultar_quantidade("P1"), 3)
        self.assertEqual(terceiro.valor_total(), Decimal("7.50"))


if __name__ == "__main__":
    unittest.main()
