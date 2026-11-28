import os
import tempfile
import unittest
from decimal import Decimal

from estoque import (
    Estoque,
    EstoqueError,
    EstoqueInsuficienteError,
    IdentificadorDuplicadoError,
    PrecoInvalidoError,
    ProdutoNaoCadastradoError,
    QuantidadeInvalidaError,
    ReservaJaFinalizadaError,
    ReservaNaoEncontradaError,
)


class EstoqueTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.diretorio = tempfile.TemporaryDirectory()
        self.caminho = os.path.join(self.diretorio.name, "estoque.json")
        self.estoque = Estoque(self.caminho)

    def tearDown(self) -> None:
        self.diretorio.cleanup()

    def _cadastrar(self, identificador="p1", nome="Caneta", preco="2.50"):
        self.estoque.cadastrar_produto(identificador, nome, preco)

    def test_cadastro_e_consulta(self):
        self._cadastrar()
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 0)
        self.assertEqual(self.estoque.consultar_preco("p1"), Decimal("2.50"))

    def test_identificador_duplicado(self):
        self._cadastrar()
        with self.assertRaises(IdentificadorDuplicadoError):
            self._cadastrar(nome="Outra")
        self.assertEqual(self.estoque.listar_produtos()["p1"]["nome"], "Caneta")

    def test_entrada_e_saida(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 10)
        self.estoque.remover_unidades("p1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 6)

    def test_quantidades_invalidas(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 5)
        for invalida in (0, -1, 1.5, "2", True, None):
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.adicionar_unidades("p1", invalida)
            with self.assertRaises(QuantidadeInvalidaError):
                self.estoque.remover_unidades("p1", invalida)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 5)

    def test_retirada_acima_do_disponivel(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("p1", 4)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 3)

    def test_produto_nao_cadastrado(self):
        operacoes = [
            lambda: self.estoque.adicionar_unidades("x", 1),
            lambda: self.estoque.remover_unidades("x", 1),
            lambda: self.estoque.consultar_quantidade("x"),
            lambda: self.estoque.atualizar_preco("x", 1),
            lambda: self.estoque.criar_reserva("x", 1),
        ]
        for operacao in operacoes:
            with self.assertRaises(ProdutoNaoCadastradoError):
                operacao()

    def test_atualizar_preco(self):
        self._cadastrar()
        self.estoque.atualizar_preco("p1", "3.75")
        self.assertEqual(self.estoque.consultar_preco("p1"), Decimal("3.75"))
        for invalido in (-1, "abc", None, float("nan")):
            with self.assertRaises(PrecoInvalidoError):
                self.estoque.atualizar_preco("p1", invalido)
        self.assertEqual(self.estoque.consultar_preco("p1"), Decimal("3.75"))

    def test_valor_total(self):
        self._cadastrar("p1", "Caneta", "2.50")
        self._cadastrar("p2", "Caderno", "10.10")
        self.estoque.adicionar_unidades("p1", 4)
        self.estoque.adicionar_unidades("p2", 3)
        self.assertEqual(self.estoque.calcular_valor_total(), Decimal("40.30"))

    def test_reserva_bloqueia_retirada_e_reserva(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 5)
        reserva = self.estoque.criar_reserva("p1", 3)
        self.assertEqual(self.estoque.consultar_disponivel("p1"), 2)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("p1", 3)
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.criar_reserva("p1", 3)
        self.estoque.remover_unidades("p1", 2)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 3)
        self.assertEqual(self.estoque.consultar_reserva(reserva)["status"], "ativa")

    def test_confirmar_reserva(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 5)
        reserva = self.estoque.criar_reserva("p1", 2)
        self.estoque.confirmar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 3)
        self.assertEqual(self.estoque.consultar_reservado("p1"), 0)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.confirmar_reserva(reserva)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.cancelar_reserva(reserva)

    def test_cancelar_reserva(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 5)
        reserva = self.estoque.criar_reserva("p1", 2)
        self.estoque.cancelar_reserva(reserva)
        self.assertEqual(self.estoque.consultar_disponivel("p1"), 5)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 5)
        with self.assertRaises(ReservaJaFinalizadaError):
            self.estoque.cancelar_reserva(reserva)

    def test_reserva_inexistente(self):
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.confirmar_reserva("R999999")
        with self.assertRaises(ReservaNaoEncontradaError):
            self.estoque.cancelar_reserva("R999999")

    def test_historico_cronologico(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 5)
        reserva = self.estoque.criar_reserva("p1", 2)
        self.estoque.confirmar_reserva(reserva)
        tipos = [entrada["tipo"] for entrada in self.estoque.obter_historico()]
        self.assertEqual(
            tipos,
            ["cadastro", "entrada", "reserva_criada", "reserva_confirmada"],
        )
        datas = [entrada["data_hora"] for entrada in self.estoque.obter_historico()]
        self.assertEqual(datas, sorted(datas))

    def test_operacoes_invalidas_nao_alteram_estado(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 5)
        antes = self.estoque.obter_historico()
        with self.assertRaises(EstoqueInsuficienteError):
            self.estoque.remover_unidades("p1", 6)
        with self.assertRaises(QuantidadeInvalidaError):
            self.estoque.adicionar_unidades("p1", -3)
        with self.assertRaises(ProdutoNaoCadastradoError):
            self.estoque.adicionar_unidades("nao-existe", 1)
        self.assertEqual(self.estoque.obter_historico(), antes)
        self.assertEqual(self.estoque.consultar_quantidade("p1"), 5)

    def test_persistencia_entre_instancias(self):
        self._cadastrar()
        self.estoque.adicionar_unidades("p1", 7)
        reserva = self.estoque.criar_reserva("p1", 2)

        recarregado = Estoque(self.caminho)
        self.assertEqual(recarregado.consultar_quantidade("p1"), 7)
        self.assertEqual(recarregado.consultar_reservado("p1"), 2)
        self.assertEqual(recarregado.consultar_reserva(reserva)["status"], "ativa")
        self.assertEqual(len(recarregado.obter_historico()), 3)

        recarregado.confirmar_reserva(reserva)
        terceiro = Estoque(self.caminho)
        self.assertEqual(terceiro.consultar_quantidade("p1"), 5)
        self.assertEqual(terceiro.consultar_reservado("p1"), 0)

    def test_arquivo_corrompido(self):
        with open(self.caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write("{invalido")
        with self.assertRaises(EstoqueError):
            Estoque(self.caminho)


if __name__ == "__main__":
    unittest.main()
