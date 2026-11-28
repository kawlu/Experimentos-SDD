import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from estoque import Estoque


class EstoqueTestes(unittest.TestCase):
    def setUp(self) -> None:
        self.diretorio = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.diretorio.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)
        self.estoque.cadastrar_produto("P1", "Caneta", Decimal("2.50"))
        self.estoque.adicionar_unidades("P1", 10)

    def tearDown(self) -> None:
        self.diretorio.cleanup()

    def test_reservas_restringem_retiradas_e_confirmacao_efetiva_saida(self) -> None:
        reserva = self.estoque.criar_reserva("P1", 6)

        self.assertEqual(self.estoque.consultar_quantidade_disponivel("P1"), 4)
        with self.assertRaises(ValueError):
            self.estoque.remover_unidades("P1", 5)
        with self.assertRaises(ValueError):
            self.estoque.criar_reserva("P1", 5)

        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("P1"), 4)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("10.00"))

    def test_cancelar_reserva_libera_unidades(self) -> None:
        reserva = self.estoque.criar_reserva("P1", 7)
        self.estoque.cancelar_reserva(reserva)

        self.assertEqual(self.estoque.consultar_quantidade_disponivel("P1"), 10)

    def test_reserva_ativa_permanece_apos_reabrir_arquivo(self) -> None:
        reserva = self.estoque.criar_reserva("P1", 6)
        reaberto = Estoque(self.arquivo)

        self.assertEqual(reaberto.consultar_quantidade_disponivel("P1"), 4)
        reaberto.confirmar_reserva(reserva)
        self.assertEqual(reaberto.consultar_quantidade_disponivel("P1"), 4)

    def test_operacoes_invalidas_nao_alteram_estado_ou_historico(self) -> None:
        historico_antes = self.estoque.consultar_historico()

        with self.assertRaises(ValueError):
            self.estoque.adicionar_unidades("P1", 0)
        with self.assertRaises(ValueError):
            self.estoque.remover_unidades("P1", 11)
        with self.assertRaises(KeyError):
            self.estoque.atualizar_preco("inexistente", 3)

        self.assertEqual(self.estoque.consultar_quantidade_disponivel("P1"), 10)
        self.assertEqual(self.estoque.consultar_historico(), historico_antes)

    def test_persistencia_historico_e_valor_apos_reabrir(self) -> None:
        self.estoque.atualizar_preco("P1", Decimal("3.25"))
        reaberto = Estoque(self.arquivo)

        self.assertEqual(reaberto.calcular_valor_total(), Decimal("32.50"))
        historico = reaberto.consultar_historico()
        self.assertEqual([item["tipo"] for item in historico], [
            "cadastro",
            "entrada",
            "atualizacao_preco",
        ])
        self.assertEqual(
            [item["data_hora"] for item in historico],
            sorted(item["data_hora"] for item in historico),
        )

    def test_nao_permite_identificador_duplicado(self) -> None:
        historico_antes = self.estoque.consultar_historico()

        with self.assertRaises(ValueError):
            self.estoque.cadastrar_produto("P1", "Outra caneta", 1)

        self.assertEqual(self.estoque.consultar_historico(), historico_antes)


if __name__ == "__main__":
    unittest.main()
