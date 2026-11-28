import json
import tempfile
import unittest
from pathlib import Path

from estoque import Estoque


class EstoqueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.pasta = tempfile.TemporaryDirectory()
        self.arquivo = Path(self.pasta.name) / "estoque.json"
        self.estoque = Estoque(self.arquivo)

    def tearDown(self) -> None:
        self.pasta.cleanup()

    def cadastrar_com_unidades(self, quantidade: int = 10) -> None:
        self.estoque.cadastrar_produto("p1", "Produto", 2.5)
        self.estoque.adicionar_unidades("p1", quantidade)

    def test_persiste_produtos_e_movimentacoes(self) -> None:
        self.cadastrar_com_unidades(4)

        recarregado = Estoque(self.arquivo)

        self.assertEqual(recarregado.consultar_quantidade("p1"), 4)
        self.assertEqual(recarregado.calcular_valor_total(), 10.0)
        self.assertEqual(
            [evento["tipo"] for evento in recarregado.obter_historico()],
            ["cadastro", "entrada"],
        )

    def test_reserva_bloqueia_retirada_e_confirmacao_deduz_estoque(self) -> None:
        self.cadastrar_com_unidades(5)
        reserva_id = self.estoque.reservar("p1", 3)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 2)
        with self.assertRaises(ValueError):
            self.estoque.remover_unidades("p1", 3)
        with self.assertRaises(ValueError):
            self.estoque.reservar("p1", 3)

        self.estoque.confirmar_reserva(reserva_id)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 2)
        with self.assertRaises(ValueError):
            self.estoque.confirmar_reserva(reserva_id)

    def test_cancelar_reserva_libera_unidades(self) -> None:
        self.cadastrar_com_unidades(5)
        reserva_id = self.estoque.reservar("p1", 3)

        self.estoque.cancelar_reserva(reserva_id)

        self.assertEqual(self.estoque.consultar_quantidade("p1"), 5)

    def test_operacoes_invalidas_nao_alteram_estado_persistido(self) -> None:
        self.cadastrar_com_unidades(2)
        estado_antes = self.arquivo.read_bytes()

        with self.assertRaises(ValueError):
            self.estoque.remover_unidades("p1", 3)
        with self.assertRaises(ValueError):
            self.estoque.adicionar_unidades("p1", 0)
        with self.assertRaises(ValueError):
            self.estoque.cadastrar_produto("p1", "Duplicado", 1)
        with self.assertRaises(KeyError):
            self.estoque.atualizar_preco("inexistente", 1)
        with self.assertRaises(ValueError):
            self.estoque.atualizar_preco("p1", float("inf"))

        self.assertEqual(self.arquivo.read_bytes(), estado_antes)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 2)
        self.assertEqual(json.loads(estado_antes)["products"]["p1"]["quantity"], 2)

    def test_atualizar_preco_recalcula_valor_total(self) -> None:
        self.cadastrar_com_unidades(4)

        self.estoque.atualizar_preco("p1", 3)

        self.assertEqual(self.estoque.calcular_valor_total(), 12.0)

    def test_historico_retorna_copia_e_tem_ordem_cronologica(self) -> None:
        self.cadastrar_com_unidades(1)
        historico = self.estoque.obter_historico()
        historico.clear()

        persistido = self.estoque.obter_historico()
        datas = [evento["data"] for evento in persistido]
        self.assertEqual(len(persistido), 2)
        self.assertEqual(datas, sorted(datas))


if __name__ == "__main__":
    unittest.main()
