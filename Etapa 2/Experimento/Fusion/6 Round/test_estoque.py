import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from estoque import Estoque


class EstoqueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.temp_dir.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)
        self.estoque.cadastrar_produto("p1", "Produto", "2.50")
        self.estoque.adicionar("p1", 10)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_reserva_bloqueia_retirada_e_confirma_retirada(self) -> None:
        reserva = self.estoque.reservar("p1", 4)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 6)
        antes = self.arquivo.read_text(encoding="utf-8")

        with self.assertRaises(ValueError):
            self.estoque.remover("p1", 7)
        self.assertEqual(self.arquivo.read_text(encoding="utf-8"), antes)

        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 6)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("15.00"))

    def test_cancelar_reserva_libera_unidades(self) -> None:
        reserva = self.estoque.reservar("p1", 6)
        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 10)
        self.estoque.remover("p1", 10)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 0)

    def test_erro_nao_altera_estado(self) -> None:
        antes = self.arquivo.read_text(encoding="utf-8")

        with self.assertRaises(ValueError):
            self.estoque.cadastrar_produto("p1", "Duplicado", 1)
        with self.assertRaises(ValueError):
            self.estoque.adicionar("p1", 0)
        with self.assertRaises(KeyError):
            self.estoque.remover("ausente", 1)

        self.assertEqual(self.arquivo.read_text(encoding="utf-8"), antes)

    def test_persistencia_e_historico_cronologico(self) -> None:
        self.estoque.atualizar_preco("p1", "3.25")
        reaberto = Estoque(self.arquivo)

        self.assertEqual(reaberto.calcular_valor_total(), Decimal("32.50"))
        historico = reaberto.historico()
        datas = [evento["data"] for evento in historico]
        self.assertEqual(datas, sorted(datas))
        self.assertEqual(
            [evento["tipo"] for evento in historico],
            ["cadastro", "entrada", "atualizacao_preco"],
        )


if __name__ == "__main__":
    unittest.main()
