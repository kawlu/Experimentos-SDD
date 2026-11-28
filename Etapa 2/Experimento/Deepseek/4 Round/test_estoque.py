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

    def test_cadastro_e_consulta(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)
        self.assertEqual(self.estoque.consultar_produto("P1")["preco"], Decimal("2.50"))

    def test_identificador_duplicado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("P1", "Outra", 1.0)

    def test_entrada_e_saida(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 10)
        self.estoque.remover_unidades("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)

    def test_quantidades_invalidas(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        for qtd in (0, -1, 1.5, "2", True):
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar_unidades("P1", qtd)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)

    def test_retirada_acima_do_estoque(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 3)

    def test_produto_nao_cadastrado(self):
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.adicionar_unidades("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.consultar_quantidade("X")
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.criar_reserva("X", 1)

    def test_atualizar_preco_e_valor_total(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.cadastrar_produto("P2", "Lapis", 1.25)
        self.estoque.adicionar_unidades("P1", 4)
        self.estoque.adicionar_unidades("P2", 2)
        self.estoque.atualizar_preco("P1", "3.00")
        self.assertEqual(self.estoque.valor_total(), Decimal("14.50"))

    def test_reserva_bloqueia_retirada(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        self.estoque.criar_reserva("P1", 3)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("P1"), 2)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.criar_reserva("P1", 3)
        self.estoque.remover_unidades("P1", 2)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 3)

    def test_confirmar_reserva(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        rid = self.estoque.criar_reserva("P1", 2)
        self.estoque.confirmar_reserva(rid)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 3)
        self.assertEqual(self.estoque.consultar_reserva(rid)["status"], "confirmada")
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.confirmar_reserva(rid)

    def test_cancelar_reserva_libera_unidades(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        rid = self.estoque.criar_reserva("P1", 4)
        self.estoque.cancelar_reserva(rid)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("P1"), 5)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.cancelar_reserva(rid)

    def test_reserva_inexistente(self):
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva("R9999")

    def test_historico_cronologico(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        rid = self.estoque.criar_reserva("P1", 2)
        self.estoque.confirmar_reserva(rid)
        tipos = [e["tipo"] for e in self.estoque.historico()]
        self.assertEqual(
            tipos, ["cadastro", "entrada", "reserva", "confirmacao_reserva"]
        )

    def test_operacoes_invalidas_nao_alteram_estado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        antes = self.estoque.historico()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 10)
        with self.assertRaises(QuantidadeInvalidaError):
            self.estoque.criar_reserva("P1", 0)
        self.assertEqual(self.estoque.historico(), antes)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_persistencia_entre_instancias(self):
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 7)
        rid = self.estoque.criar_reserva("P1", 2)

        outro = Estoque(self.caminho)
        self.assertEqual(outro.consultar_quantidade("P1"), 7)
        self.assertEqual(outro.consultar_quantidade_disponivel("P1"), 5)
        self.assertEqual(outro.consultar_reserva(rid)["status"], "ativa")
        self.assertEqual(len(outro.historico()), 3)
        outro.confirmar_reserva(rid)
        self.assertEqual(Estoque(self.caminho).consultar_quantidade("P1"), 5)


if __name__ == "__main__":
    unittest.main()
