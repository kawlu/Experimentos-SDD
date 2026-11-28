import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from estoque import Estoque


class EstoqueTest(unittest.TestCase):
    def setUp(self):
        self.diretorio = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.diretorio.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)
        self.estoque.cadastrar_produto("p1", "Caneta", "2.50")
        self.estoque.adicionar_unidades("p1", 5)

    def tearDown(self):
        self.diretorio.cleanup()

    def test_reserva_restringe_disponibilidade_e_confirmacao_reduz_saldo(self):
        reserva = self.estoque.reservar("p1", 3)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 2)
        with self.assertRaises(ValueError):
            self.estoque.remover_unidades("p1", 3)

        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 2)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("5.00"))

    def test_cancelar_reserva_libera_unidades(self):
        reserva = self.estoque.reservar("p1", 4)
        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 5)

    def test_operacoes_invalidas_nao_alteram_estado_persistido(self):
        antes = self.arquivo.read_bytes()
        with self.assertRaises(ValueError):
            self.estoque.adicionar_unidades("p1", 0)
        with self.assertRaises(ValueError):
            self.estoque.reservar("p1", 6)
        with self.assertRaises(ValueError):
            self.estoque.cadastrar_produto("p1", "Duplicado", 1)
        self.assertEqual(self.arquivo.read_bytes(), antes)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 5)

    def test_recarrega_dados_e_historico_em_ordem_cronologica(self):
        reserva = self.estoque.reservar("p1", 1)
        self.estoque.cancelar_reserva(reserva)
        recarregado = Estoque(self.arquivo)

        self.assertEqual(recarregado.consultar_quantidade_disponivel("p1"), 5)
        historico = recarregado.obter_historico()
        datas = [item["data"] for item in historico]
        self.assertEqual(datas, sorted(datas))
        estado_salvo = json.loads(self.arquivo.read_text(encoding="utf-8"))
        self.assertEqual(estado_salvo["produtos"]["p1"]["quantidade"], 5)


if __name__ == "__main__":
    unittest.main()
