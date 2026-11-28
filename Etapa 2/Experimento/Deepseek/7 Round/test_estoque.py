import os
import tempfile
import unittest

from estoque import (
    Estoque,
    EstoqueInsuficienteError,
    PrecoInvalidoError,
    ProdutoJaCadastradoError,
    ProdutoNaoCadastradoError,
    QuantidadeInvalidaError,
    ReservaNaoEncontradaError,
)


class EstoqueTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._dir = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self._dir.name, "estoque.json")
        self.estoque = Estoque(self.caminho)

    def tearDown(self) -> None:
        self._dir.cleanup()

    def _novo_estoque(self) -> Estoque:
        return Estoque(self.caminho)

    def test_cadastro_e_consulta(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)
        self.assertEqual(self.estoque.consultar_produto("P1")["nome"], "Caneta")

    def test_identificador_duplicado(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        with self.assertRaises(ProdutoJaCadastradoError):
            self.estoque.cadastrar_produto("P1", "Outra", 1.0)
        self.assertEqual(self.estoque.consultar_produto("P1")["nome"], "Caneta")

    def test_produto_nao_cadastrado(self) -> None:
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.adicionar_unidades("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.remover_unidades("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.atualizar_preco("X", 1.0)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.criar_reserva("X", 1)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.consultar_quantidade("X")

    def test_quantidades_invalidas(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        for invalida in (0, -1, 1.5, "2", True, None):
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar_unidades("P1", invalida)
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.remover_unidades("P1", invalida)
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.criar_reserva("P1", invalida)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 0)

    def test_preco_invalido(self) -> None:
        with self.assertRaises(PrecoInvalidoError):
            self.estoque.cadastrar_produto("P1", "Caneta", -1)
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        with self.assertRaises(PrecoInvalidoError):
            self.estoque.atualizar_preco("P1", "abc")
        self.assertEqual(self.estoque.consultar_produto("P1")["preco"], 2.5)

    def test_entrada_saida_e_valor_total(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.cadastrar_produto("P2", "Caderno", 10.0)
        self.estoque.adicionar_unidades("P1", 10)
        self.estoque.adicionar_unidades("P2", 3)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 10)
        self.estoque.remover_unidades("P1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 6)
        self.assertAlmostEqual(self.estoque.valor_total(), 6 * 2.5 + 3 * 10.0)

    def test_retirada_acima_do_disponivel(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 6)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_atualizar_preco(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 4)
        self.estoque.atualizar_preco("P1", 3.0)
        self.assertAlmostEqual(self.estoque.valor_total(), 12.0)

    def test_reserva_bloqueia_retirada(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 3)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 2)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.criar_reserva("P1", 3)
        self.estoque.remover_unidades("P1", 2)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 3)
        self.assertEqual(self.estoque.consultar_reserva(reserva)["status"], "ativa")

    def test_confirmar_reserva(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 3)
        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 2)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 2)
        self.assertEqual(self.estoque.consultar_reserva(reserva)["status"], "confirmada")
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva(reserva)

    def test_cancelar_reserva(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 3)
        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_disponivel("P1"), 5)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva(reserva)

    def test_reserva_inexistente(self) -> None:
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva("R9999")
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva("R9999")

    def test_historico_cronologico(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 2)
        self.estoque.confirmar_reserva(reserva)
        tipos = [r["tipo"] for r in self.estoque.historico()]
        self.assertEqual(
            tipos,
            ["cadastro", "entrada", "reserva", "confirmacao_reserva"],
        )
        datas = [r["data_hora"] for r in self.estoque.historico()]
        self.assertEqual(datas, sorted(datas))

    def test_operacoes_invalidas_nao_alteram_estado(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        antes = self.estoque.historico()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("P1", 99)
        with self.assertRaises(ProdutoJaCadastradoError):
            self.estoque.cadastrar_produto("P1", "X", 1.0)
        with self.assertRaises(QuantidadeInvalidaError):
            self.estoque.adicionar_unidades("P1", -5)
        self.assertEqual(self.estoque.historico(), antes)
        self.assertEqual(self.estoque.consultar_quantidade("P1"), 5)

    def test_persistencia_entre_instancias(self) -> None:
        self.estoque.cadastrar_produto("P1", "Caneta", 2.5)
        self.estoque.adicionar_unidades("P1", 5)
        reserva = self.estoque.criar_reserva("P1", 2)

        recarregado = self._novo_estoque()
        self.assertEqual(recarregado.consultar_quantidade("P1"), 5)
        self.assertEqual(recarregado.consultar_disponivel("P1"), 3)
        self.assertEqual(recarregado.consultar_reserva(reserva)["status"], "ativa")
        self.assertEqual(len(recarregado.historico()), 3)

        recarregado.confirmar_reserva(reserva)
        terceiro = self._novo_estoque()
        self.assertEqual(terceiro.consultar_quantidade("P1"), 3)
        self.assertEqual(terceiro.consultar_reserva(reserva)["status"], "confirmada")

    def test_arquivo_vazio_e_inexistente(self) -> None:
        self.assertEqual(self.estoque.listar_produtos(), [])
        with open(self.caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write("")
        self.assertEqual(self._novo_estoque().listar_produtos(), [])


if __name__ == "__main__":
    unittest.main()
