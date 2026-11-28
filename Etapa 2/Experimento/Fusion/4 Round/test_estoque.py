import tempfile
import unittest
import math
from pathlib import Path

from estoque import Estoque


class EstoqueTest(unittest.TestCase):
    def setUp(self):
        self.diretorio = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.diretorio.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)
        self.estoque.cadastrar_produto("p1", "Cafe", 12.5)
        self.estoque.adicionar("p1", 10)

    def tearDown(self):
        self.diretorio.cleanup()

    def test_reserva_reduz_disponibilidade_e_confirmacao_remove_unidades(self):
        reserva = self.estoque.reservar("p1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 6)
        self.assertEqual(self.estoque.calcular_valor_total(), 125)
        with self.assertRaises(ValueError):
            self.estoque.remover("p1", 7)
        with self.assertRaises(ValueError):
            self.estoque.reservar("p1", 7)

        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 6)
        self.assertEqual(self.estoque.calcular_valor_total(), 75)

    def test_cancelar_reserva_libera_unidades(self):
        reserva = self.estoque.reservar("p1", 4)
        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 10)

    def test_operacoes_invalidas_nao_alteram_estado(self):
        historico = self.estoque.obter_historico()
        with self.assertRaises(ValueError):
            self.estoque.adicionar("p1", 0)
        with self.assertRaises(ValueError):
            self.estoque.remover("p1", 11)
        with self.assertRaises(ValueError):
            self.estoque.cadastrar_produto("p1", "Outro", 1)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 10)
        self.assertEqual(self.estoque.obter_historico(), historico)

    def test_estado_e_historico_persistem_apos_reabrir(self):
        self.estoque.reservar("p1", 3)
        reaberto = Estoque(self.arquivo)
        self.assertEqual(reaberto.consultar_quantidade("p1"), 7)
        self.assertEqual([e["tipo"] for e in reaberto.obter_historico()],
                         ["cadastro", "entrada", "reserva"])

    def test_produto_nao_cadastrado_e_reserva_inexistente_sao_rejeitados(self):
        with self.assertRaises(KeyError):
            self.estoque.consultar_quantidade("ausente")
        with self.assertRaises(KeyError):
            self.estoque.confirmar_reserva(99)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 10)

    def test_atualizar_preco_e_rejeitar_preco_invalido(self):
        self.estoque.atualizar_preco("p1", 15)
        self.assertEqual(self.estoque.calcular_valor_total(), 150)
        historico = self.estoque.obter_historico()

        with self.assertRaises(ValueError):
            self.estoque.atualizar_preco("p1", math.nan)

        self.assertEqual(self.estoque.calcular_valor_total(), 150)
        self.assertEqual(self.estoque.obter_historico(), historico)


if __name__ == "__main__":
    unittest.main()
