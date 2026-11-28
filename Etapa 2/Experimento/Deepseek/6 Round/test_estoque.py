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
    ReservaNaoEncontradaError,
)


class EstoqueTestCase(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self._dir.name, "estoque.json")
        self.estoque = Estoque(self.caminho)

    def tearDown(self):
        self._dir.cleanup()

    def _novo_estoque(self):
        return Estoque(self.caminho)

    def test_cadastro_e_consulta(self):
        self.estoque.cadastrar_produto("p1", "Caneta", "2.50")
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)
        self.estoque.adicionar_unidades("p1", 10)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 10)
        self.assertEqual(self.estoque.obter_produto("p1")["preco"], Decimal("2.50"))

    def test_identificador_duplicado(self):
        self.estoque.cadastrar_produto("p1", "Caneta", 1)
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("p1", "Outra", 2)
        self.assertEqual(self.estoque.obter_produto("p1")["nome"], "Caneta")

    def test_produto_nao_cadastrado(self):
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.adicionar_unidades("x", 1)
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.consultar_quantidade("x")
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.remover_unidades("x", 1)
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.atualizar_preco("x", 1)
        with self.assertRaises(ProdutoNaoEncontradoError):
            self.estoque.criar_reserva("x", 1)

    def test_quantidades_invalidas(self):
        self.estoque.cadastrar_produto("p1", "Caneta", 1)
        for invalida in (0, -1, 1.5, "2", True, None):
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar_unidades("p1", invalida)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)

    def test_remocao_acima_da_disponibilidade(self):
        self.estoque.cadastrar_produto("p1", "Caneta", 1)
        self.estoque.adicionar_unidades("p1", 5)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("p1", 6)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 5)
        self.estoque.remover_unidades("p1", 5)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)

    def test_atualizar_preco_e_valor_total(self):
        self.estoque.cadastrar_produto("p1", "Caneta", "2.50")
        self.estoque.cadastrar_produto("p2", "Lapis", "1.25")
        self.estoque.adicionar_unidades("p1", 4)
        self.estoque.adicionar_unidades("p2", 2)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("12.50"))
        self.estoque.atualizar_preco("p1", "3.00")
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("14.50"))
        with self.assertRaises(DadosInvalidosError):
            self.estoque.atualizar_preco("p1", -1)
        self.assertEqual(self.estoque.obter_produto("p1")["preco"], Decimal("3.00"))

    def test_reserva_impede_retirada_e_reserva_dupla(self):
        self.estoque.cadastrar_produto("p1", "Caneta", 1)
        self.estoque.adicionar_unidades("p1", 10)
        rid = self.estoque.criar_reserva("p1", 4)
        self.assertEqual(self.estoque.consultar_quantidade_reservada("p1"), 4)
        self.assertEqual(self.estoque.consultar_quantidade_livre("p1"), 6)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 10)

        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("p1", 7)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.criar_reserva("p1", 7)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 10)

        self.estoque.remover_unidades("p1", 6)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 4)

        self.estoque.confirmar_reserva(rid)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)
        self.assertEqual(self.estoque.consultar_quantidade_reservada("p1"), 0)
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva(rid)

    def test_cancelar_reserva_libera_unidades(self):
        self.estoque.cadastrar_produto("p1", "Caneta", 1)
        self.estoque.adicionar_unidades("p1", 5)
        rid = self.estoque.criar_reserva("p1", 5)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("p1", 1)
        self.estoque.cancelar_reserva(rid)
        self.assertEqual(self.estoque.consultar_quantidade_livre("p1"), 5)
        self.estoque.remover_unidades("p1", 5)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva(rid)

    def test_reserva_inexistente(self):
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva("999")
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva("999")

    def test_historico_cronologico(self):
        self.estoque.cadastrar_produto("p1", "Caneta", 1)
        self.estoque.adicionar_unidades("p1", 5)
        rid = self.estoque.criar_reserva("p1", 2)
        self.estoque.cancelar_reserva(rid)
        self.estoque.remover_unidades("p1", 1)
        self.estoque.atualizar_preco("p1", 2)

        tipos = [e["tipo"] for e in self.estoque.obter_historico()]
        self.assertEqual(
            tipos,
            [
                "cadastro",
                "entrada",
                "reserva",
                "cancelamento_reserva",
                "saida",
                "atualizacao_preco",
            ],
        )
        timestamps = [e["timestamp"] for e in self.estoque.obter_historico()]
        self.assertEqual(timestamps, sorted(timestamps))

    def test_operacoes_invalidas_nao_alteram_estado(self):
        self.estoque.cadastrar_produto("p1", "Caneta", 1)
        self.estoque.adicionar_unidades("p1", 3)
        estado_antes = self.estoque.obter_historico()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("p1", 4)
        with self.assertRaises(QuantidadeInvalidaError):
            self.estoque.adicionar_unidades("p1", -2)
        with self.assertRaises(IdentificadorDuplicadoError):
            self.estoque.cadastrar_produto("p1", "X", 1)
        self.assertEqual(self.estoque.obter_historico(), estado_antes)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 3)

    def test_persistencia_entre_instancias(self):
        self.estoque.cadastrar_produto("p1", "Caneta", "2.50")
        self.estoque.adicionar_unidades("p1", 10)
        rid = self.estoque.criar_reserva("p1", 3)

        recarregado = self._novo_estoque()
        self.assertEqual(recarregado.consultar_quantidade("p1"), 10)
        self.assertEqual(recarregado.consultar_quantidade_reservada("p1"), 3)
        self.assertEqual(recarregado.obter_produto("p1")["preco"], Decimal("2.50"))
        self.assertEqual(len(recarregado.obter_historico()), 3)

        recarregado.confirmar_reserva(rid)
        terceiro = self._novo_estoque()
        self.assertEqual(terceiro.consultar_quantidade("p1"), 7)
        self.assertEqual(terceiro.obter_reserva(rid)["status"], "confirmada")

    def test_arquivo_corrompido(self):
        with open(self.caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write("{invalido")
        with self.assertRaises(DadosInvalidosError):
            Estoque(self.caminho)


if __name__ == "__main__":
    unittest.main()
