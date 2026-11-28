import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from estoque import Estoque


class EstoqueTests(unittest.TestCase):
    def setUp(self):
        self.diretorio = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.diretorio.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)
        self.estoque.cadastrar_produto("p1", "Produto", "2.50")
        self.estoque.adicionar("p1", 10)

    def tearDown(self):
        self.diretorio.cleanup()

    def test_movimentacoes_reservas_e_persistencia(self):
        reserva = self.estoque.reservar("p1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 6)
        with self.assertRaises(ValueError):
            self.estoque.remover("p1", 7)

        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 6)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("15.00"))

        reaberto = Estoque(self.arquivo)
        self.assertEqual(reaberto.consultar_quantidade("p1"), 6)
        tipos = [movimento["tipo"] for movimento in reaberto.historico()]
        self.assertEqual(
            tipos,
            ["cadastro", "adicao", "reserva", "confirmacao_reserva"],
        )

    def test_cancelar_reserva_libera_unidades(self):
        reserva = self.estoque.reservar("p1", 8)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 2)
        historico_antes = self.estoque.historico()
        with self.assertRaises(ValueError):
            self.estoque.reservar("p1", 3)
        self.assertEqual(self.estoque.historico(), historico_antes)

        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 10)
        self.estoque.remover("p1", 10)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)

    def test_operacoes_invalidas_nao_alteram_estado_ou_arquivo(self):
        estado_antes = self.estoque.historico()
        arquivo_antes = self.arquivo.read_bytes()

        operacoes_invalidas = (
            lambda: self.estoque.cadastrar_produto("p1", "Duplicado", 1),
            lambda: self.estoque.adicionar("p1", 0),
            lambda: self.estoque.remover("p1", 11),
            lambda: self.estoque.reservar("inexistente", 1),
            lambda: self.estoque.atualizar_preco("p1", -1),
        )
        for operacao in operacoes_invalidas:
            with self.subTest(operacao=operacao):
                with self.assertRaises((ValueError, KeyError)):
                    operacao()
                self.assertEqual(self.estoque.historico(), estado_antes)
                self.assertEqual(self.arquivo.read_bytes(), arquivo_antes)

    def test_reservas_nao_podem_ser_confirmadas_duas_vezes(self):
        reserva = self.estoque.reservar("p1", 3)
        self.estoque.confirmar_reserva(reserva)
        historico_antes = self.estoque.historico()

        with self.assertRaises(ValueError):
            self.estoque.confirmar_reserva(reserva)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 7)
        self.assertEqual(self.estoque.historico(), historico_antes)

    def test_atualizar_preco_e_valor_total(self):
        self.estoque.atualizar_preco("p1", Decimal("3.25"))
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("32.50"))
        self.assertEqual(self.estoque.historico()[-1]["tipo"], "atualizacao_preco")


if __name__ == "__main__":
    unittest.main()
