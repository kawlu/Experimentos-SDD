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
        self.diretorio = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self.diretorio.name, "estoque.json")
        self.estoque = Estoque(self.caminho)

    def tearDown(self):
        self.diretorio.cleanup()

    def _estoque_com_produto(self, quantidade=10, preco="2.50"):
        self.estoque.cadastrar_produto("P1", "Caneta", preco)
        if quantidade:
            self.estoque.adicionar_unidades("P1", quantidade)
        return self.estoque

    def test_cadastro_e_consulta(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)
        self.assertEqual(self.estoque.consultar_preco("P1"), Decimal("2.50"))

    def test_identificador_duplicado(self):
        self.estoque.cadastrar_produto("P1", "Caneta", "2.50")
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("P1", "Outra", "1.00")
        self.assertEqual(self.estoque.listar_produtos()["P1"]["nome"], "Caneta")

    def test_entrada_e_saida(self):
        self._estoque_com_produto(10)
        self.estoque.adicionar_unidades("P1", 5)
        self.estoque.remover_unidades("P1", 3)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 12)

    def test_quantidades_invalidas(self):
        self._estoque_com_produto(10)
        for invalida in (0, -1, 1.5, "2", True, None):
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar_unidades("P1", invalida)
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.remover_unidades("P1", invalida)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 10)

    def test_retirada_acima_do_disponivel(self):
        self._estoque_com_produto(10)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 11)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 10)

    def test_produto_nao_cadastrado(self):
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.adicionar_unidades("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.remover_unidades("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.consultar_quantidade("X")
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.atualizar_preco("X", "1.00")
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.criar_reserva("X", 1)

    def test_atualizar_preco_e_valor_total(self):
        self._estoque_com_produto(10, "2.50")
        self.estoque.cadastrar_produto("P2", "Lápis", "1.25")
        self.estoque.adicionar_unidades("P2", 4)
        self.estoque.atualizar_preco("P1", "3.00")
        self.assertEqual(self.estoque.valor_total(), Decimal("35.00"))

    def test_preco_invalido_nao_altera_estado(self):
        self._estoque_com_produto(10, "2.50")
        for invalido in ("abc", -1, None, True):
            with self.assertRaises(ValueError):
                self.estoque.atualizar_preco("P1", invalido)
        self.assertEqual(self.estoque.consultar_preco("P1"), Decimal("2.50"))

    def test_reserva_bloqueia_retirada(self):
        self._estoque_com_produto(10)
        reserva = self.estoque.criar_reserva("P1", 6)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 4)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 5)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.criar_reserva("P1", 5)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 10)
        self.assertEqual(self.estoque.consultar_reserva(reserva)["status"], "ativa")

    def test_confirmar_reserva(self):
        self._estoque_com_produto(10)
        reserva = self.estoque.criar_reserva("P1", 4)
        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)
        self.assertEqual(self.estoque.consultar_reservado("P1"), 0)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.confirmar_reserva(reserva)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.cancelar_reserva(reserva)

    def test_cancelar_reserva(self):
        self._estoque_com_produto(10)
        reserva = self.estoque.criar_reserva("P1", 4)
        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 10)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 10)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.confirmar_reserva(reserva)

    def test_reserva_inexistente(self):
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva("R9999")
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva("R9999")

    def test_historico_cronologico(self):
        self._estoque_com_produto(10)
        reserva = self.estoque.criar_reserva("P1", 2)
        self.estoque.confirmar_reserva(reserva)
        tipos = [entrada["tipo"] for entrada in self.estoque.historico()]
        self.assertEqual(
            tipos,
            ["cadastro", "entrada", "reserva", "confirmacao_reserva"],
        )
        datas = [entrada["data_hora"] for entrada in self.estoque.historico()]
        self.assertEqual(datas, sorted(datas))

    def test_operacao_invalida_nao_gera_historico(self):
        self._estoque_com_produto(10)
        antes = self.estoque.historico()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 50)
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("P1", "X", "1")
        self.assertEqual(self.estoque.historico(), antes)

    def test_persistencia_entre_instancias(self):
        self._estoque_com_produto(10, "2.50")
        reserva = self.estoque.criar_reserva("P1", 3)

        recarregado = Estoque(self.caminho)
        self.assertEqual(recarregado.consultar_quantidade("P1"), 10)
        self.assertEqual(recarregado.consultar_reservado("P1"), 3)
        self.assertEqual(recarregado.consultar_preco("P1"), Decimal("2.50"))
        self.assertEqual(recarregado.consultar_reserva(reserva)["status"], "ativa")
        self.assertEqual(len(recarregado.historico()), 3)

        recarregado.confirmar_reserva(reserva)
        terceiro = Estoque(self.caminho)
        self.assertEqual(terceiro.consultar_quantidade("P1"), 7)
        self.assertEqual(terceiro.consultar_reservado("P1"), 0)

    def test_arquivo_inexistente_inicia_vazio(self):
        self.assertEqual(self.estoque.listar_produtos(), {})
        self.assertEqual(self.estoque.historico(), [])
        self.assertEqual(self.estoque.valor_total(), Decimal("0"))


if __name__ == "__main__":
    unittest.main()
