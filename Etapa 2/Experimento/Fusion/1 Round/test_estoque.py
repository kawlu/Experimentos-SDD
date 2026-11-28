import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from estoque import Estoque


class EstoqueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.diretorio = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.diretorio.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)
        self.estoque.cadastrar_produto("p1", "Produto", "2.50")

    def tearDown(self) -> None:
        self.diretorio.cleanup()

    def test_movimentacao_e_valor_total_persistem(self) -> None:
        self.estoque.adicionar("p1", 5)
        self.estoque.remover("p1", 2)

        recarregado = Estoque(self.arquivo)
        self.assertEqual(recarregado.consultar_quantidade("p1"), 3)
        self.assertEqual(recarregado.calcular_valor_total(), Decimal("7.50"))
        self.assertEqual([e["tipo"] for e in recarregado.consultar_historico()],
                         ["cadastro", "entrada", "saida"])

    def test_reserva_bloqueia_retirada_e_confirma_retirada(self) -> None:
        self.estoque.adicionar("p1", 4)
        reserva = self.estoque.reservar("p1", 3)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 1)
        with self.assertRaises(ValueError):
            self.estoque.remover("p1", 2)

        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 1)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("2.50"))

    def test_cancelar_reserva_libera_unidades(self) -> None:
        self.estoque.adicionar("p1", 4)
        reserva = self.estoque.reservar("p1", 3)
        self.estoque.cancelar_reserva(reserva)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 4)
        self.estoque.remover("p1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)

    def test_operacoes_invalidas_nao_alteram_estado_ou_historico(self) -> None:
        self.estoque.adicionar("p1", 2)
        historico_antes = self.estoque.consultar_historico()

        for acao in (
            lambda: self.estoque.cadastrar_produto("p1", "Duplicado", 1),
            lambda: self.estoque.adicionar("p1", 0),
            lambda: self.estoque.remover("p1", 3),
            lambda: self.estoque.reservar("p1", 3),
            lambda: self.estoque.atualizar_preco("inexistente", 1),
        ):
            with self.assertRaises((ValueError, KeyError)):
                acao()

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 2)
        self.assertEqual(self.estoque.consultar_historico(), historico_antes)


if __name__ == "__main__":
    unittest.main()
