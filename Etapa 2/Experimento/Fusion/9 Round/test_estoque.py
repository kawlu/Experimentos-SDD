import json
import tempfile
import unittest
from pathlib import Path

from estoque import Estoque


class EstoqueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.diretorio = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.diretorio.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)
        self.estoque.cadastrar_produto("p1", "Produto", 2.5)
        self.estoque.adicionar("p1", 10)

    def tearDown(self) -> None:
        self.diretorio.cleanup()

    def test_reservas_bloqueiam_retiradas_e_confirmacao_remove_unidades(self) -> None:
        reserva = self.estoque.reservar("p1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 6)
        with self.assertRaises(ValueError):
            self.estoque.remover("p1", 7)
        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 6)

    def test_cancelar_reserva_libera_unidades(self) -> None:
        reserva = self.estoque.reservar("p1", 4)
        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 10)
        self.estoque.remover("p1", 10)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)

    def test_operacao_invalida_nao_altera_estado_ou_arquivo(self) -> None:
        estado_antes = self.estoque.historico
        arquivo_antes = self.arquivo.read_text(encoding="utf-8")
        with self.assertRaises(ValueError):
            self.estoque.remover("p1", 11)
        self.assertEqual(self.estoque.historico, estado_antes)
        self.assertEqual(self.arquivo.read_text(encoding="utf-8"), arquivo_antes)

    def test_identificador_duplicado_e_quantidades_invalidas_sao_rejeitados(self) -> None:
        with self.assertRaises(ValueError):
            self.estoque.cadastrar_produto("p1", "Outro", 1)
        for quantidade in (0, -1, 1.5, True):
            with self.subTest(quantidade=quantidade):
                with self.assertRaises(ValueError):
                    self.estoque.adicionar("p1", quantidade)

    def test_persistencia_historico_e_valor_total(self) -> None:
        self.estoque.atualizar_preco("p1", 3)
        reserva = self.estoque.reservar("p1", 2)
        self.estoque.confirmar_reserva(reserva)

        recarregado = Estoque(self.arquivo)
        self.assertEqual(recarregado.consultar_quantidade("p1"), 8)
        self.assertEqual(recarregado.valor_total(), 24)
        eventos = [evento["tipo"] for evento in recarregado.historico]
        self.assertEqual(
            eventos,
            [
                "produto_cadastrado",
                "unidades_adicionadas",
                "preco_atualizado",
                "reserva_criada",
                "reserva_confirmada",
            ],
        )
        dados_salvos = json.loads(self.arquivo.read_text(encoding="utf-8"))
        self.assertEqual(len(dados_salvos["historico"]), 5)

    def test_produtos_nao_cadastrados_geram_erro(self) -> None:
        with self.assertRaises(KeyError):
            self.estoque.consultar_quantidade("inexistente")


if __name__ == "__main__":
    unittest.main()
