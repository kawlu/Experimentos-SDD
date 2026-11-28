import json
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

    def tearDown(self) -> None:
        self.diretorio.cleanup()

    def test_movimentacoes_e_valor_total_persistem(self) -> None:
        self.estoque.cadastrar_produto("p1", "Caneta", "2.50")
        self.estoque.adicionar_unidades("p1", 4)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 4)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("10.00"))

        recarregado = Estoque(self.arquivo)
        self.assertEqual(recarregado.consultar_quantidade("p1"), 4)
        self.assertEqual(len(recarregado.consultar_historico()), 2)

    def test_reserva_bloqueia_retirada_e_confirma_retirada(self) -> None:
        self.estoque.cadastrar_produto("p1", "Caneta", 2)
        self.estoque.adicionar_unidades("p1", 5)
        reserva_id = self.estoque.criar_reserva("p1", 3)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 2)
        with self.assertRaises(ValueError):
            self.estoque.remover_unidades("p1", 3)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 2)

        self.estoque.confirmar_reserva(reserva_id)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 2)
        with self.assertRaises(ValueError):
            self.estoque.confirmar_reserva(reserva_id)

    def test_cancelar_reserva_libera_unidades(self) -> None:
        self.estoque.cadastrar_produto("p1", "Caneta", 2)
        self.estoque.adicionar_unidades("p1", 5)
        reserva_id = self.estoque.criar_reserva("p1", 3)
        self.estoque.cancelar_reserva(reserva_id)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 5)
        self.estoque.remover_unidades("p1", 5)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)

    def test_operacoes_invalidas_nao_alteram_estado_ou_arquivo(self) -> None:
        self.estoque.cadastrar_produto("p1", "Caneta", 2)
        antes = self.arquivo.read_bytes()

        with self.assertRaises(ValueError):
            self.estoque.cadastrar_produto("p1", "Duplicado", 3)
        with self.assertRaises(ValueError):
            self.estoque.adicionar_unidades("p1", 0)
        with self.assertRaises(KeyError):
            self.estoque.adicionar_unidades("ausente", 1)

        self.assertEqual(self.arquivo.read_bytes(), antes)
        self.assertEqual(len(self.estoque.consultar_historico()), 1)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)

    def test_reserva_e_consulta_rejeitam_produto_ausente(self) -> None:
        with self.assertRaises(KeyError):
            self.estoque.criar_reserva("ausente", 1)
        with self.assertRaises(KeyError):
            self.estoque.consultar_quantidade("ausente")
        self.assertEqual(json.loads(self.arquivo.read_text())["history"], [])


if __name__ == "__main__":
    unittest.main()
