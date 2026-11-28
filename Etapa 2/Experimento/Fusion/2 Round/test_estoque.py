import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from estoque import Estoque


class EstoqueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.diretorio = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.diretorio.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)

    def tearDown(self) -> None:
        self.diretorio.cleanup()

    def cadastrar_com_unidades(self, unidades: int = 5) -> None:
        self.estoque.cadastrar_produto("p1", "Produto", "2.50")
        self.estoque.adicionar_unidades("p1", unidades)

    def test_persiste_cadastro_quantidade_e_preco(self) -> None:
        self.cadastrar_com_unidades()
        self.estoque.atualizar_preco("p1", "3.25")

        reaberto = Estoque(self.arquivo)
        self.assertEqual(reaberto.consultar_quantidade_disponivel("p1"), 5)
        self.assertEqual(reaberto.calcular_valor_total(), Decimal("16.25"))

    def test_reserva_impede_saida_e_confirma_retirada(self) -> None:
        self.cadastrar_com_unidades(4)
        reserva = self.estoque.reservar("p1", 3)

        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 1)
        with self.assertRaises(ValueError):
            self.estoque.remover_unidades("p1", 2)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 1)

        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 1)

    def test_cancelar_reserva_libera_unidades(self) -> None:
        self.cadastrar_com_unidades(4)
        reserva = self.estoque.reservar("p1", 3)
        self.estoque.cancelar_reserva(reserva)

        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 4)

    def test_operacoes_invalidas_nao_alteram_estado_ou_arquivo(self) -> None:
        self.cadastrar_com_unidades(2)
        conteudo_antes = self.arquivo.read_bytes()
        historico_antes = self.estoque.obter_historico()

        with self.assertRaises(ValueError):
            self.estoque.adicionar_unidades("p1", 0)
        with self.assertRaises(ValueError):
            self.estoque.remover_unidades("p1", 3)
        with self.assertRaises(ValueError):
            self.estoque.reservar("p1", 3)
        with self.assertRaises(ValueError):
            self.estoque.cadastrar_produto("p1", "Duplicado", 1)

        self.assertEqual(self.arquivo.read_bytes(), conteudo_antes)
        self.assertEqual(self.estoque.obter_historico(), historico_antes)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 2)

    def test_falha_ao_salvar_nao_altera_estado_em_memoria(self) -> None:
        self.cadastrar_com_unidades(2)
        conteudo_antes = self.arquivo.read_bytes()
        historico_antes = self.estoque.obter_historico()

        with patch.object(self.estoque, "_salvar", side_effect=OSError("falha")):
            with self.assertRaises(OSError):
                self.estoque.adicionar_unidades("p1", 1)

        self.assertEqual(self.arquivo.read_bytes(), conteudo_antes)
        self.assertEqual(self.estoque.obter_historico(), historico_antes)
        self.assertEqual(self.estoque.consultar_quantidade_disponivel("p1"), 2)

    def test_historico_e_cronologico(self) -> None:
        self.cadastrar_com_unidades(3)
        registro = self.estoque.reservar("p1", 1)
        self.estoque.cancelar_reserva(registro)

        historico = self.estoque.obter_historico()
        datas = [item["data_hora"] for item in historico]
        self.assertEqual(datas, sorted(datas))
        self.assertEqual(
            [item["tipo"] for item in historico],
            ["cadastro", "entrada", "reserva", "cancelamento_reserva"],
        )

    def test_produto_ou_reserva_inexistente_sao_rejeitados(self) -> None:
        with self.assertRaises(KeyError):
            self.estoque.consultar_quantidade_disponivel("ausente")
        with self.assertRaises(KeyError):
            self.estoque.confirmar_reserva("ausente")
        self.assertEqual(self.estoque.obter_historico(), [])


if __name__ == "__main__":
    unittest.main()
