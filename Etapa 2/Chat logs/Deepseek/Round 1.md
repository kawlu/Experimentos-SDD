Requested chat rename

Completed with input: {
  "title": "Classe Estoque em Python",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Get-ChildItem -Force -Recurse | Select-Object FullName, Length | Format-Table -AutoSize; python --version

Create

Create

Ran terminal command: python -m unittest -v test_estoque 2>&1 | Select-Object -Last 40

Implementei a classe em `estoque.py` com testes em `test_estoque.py`. Os 15 testes passam.

**API principal**

| Método                                                         | Descrição                                         |
| --------------------------------------------------------------- | --------------------------------------------------- |
| `cadastrar_produto(id, nome, preco)`                          | Cadastra produto (quantidade inicial 0)             |
| `adicionar_unidades(id, qtd)` / `remover_unidades(id, qtd)` | Entrada/saída de unidades                          |
| `consultar_quantidade(id)` / `consultar_disponivel(id)`     | Total físico / livre (não reservado)              |
| `consultar_produto(id)` / `listar_produtos()`               | Dados do produto                                    |
| `atualizar_preco(id, preco)`                                  | Atualiza preço unitário                           |
| `calcular_valor_total()`                                      | Soma `preço × quantidade` (retorna `Decimal`) |
| `criar_reserva(id, qtd)` → `"R0001"`                       | Reserva unidades                                    |
| `confirmar_reserva(rid)` / `cancelar_reserva(rid)`          | Efetiva a retirada / libera as unidades             |
| `consultar_reserva(rid)`                                      | Status da reserva                                   |
| `obter_historico()`                                           | Lista cronológica de eventos                       |

**Decisões de projeto**

- **Persistência**: arquivo JSON (`estoque.json` por padrão, caminho configurável no construtor), gravado de forma atômica (arquivo temporário + `os.replace`), recarregado ao instanciar. Apenas biblioteca padrão.
- **Estado consistente**: toda validação ocorre antes de qualquer mutação; se uma exceção é levantada, nada muda (nem o histórico). Testado em `test_operacao_invalida_nao_altera_estado`.
- **Reservas**: cada produto mantém `quantidade` (físico) e `reservado`; retiradas e novas reservas só podem usar `quantidade - reservado`. Confirmar uma reserva decrementa ambos; cancelar apenas libera o `reservado`.
- **Validações**: quantidades devem ser inteiros positivos (`bool`, `float` e strings são rejeitados); preços usam `Decimal` (evita erro de ponto flutuante) e devem ser finitos e não negativos; identificadores e nomes não podem ser vazios.
- **Exceções específicas** derivadas de `EstoqueError`: `ProdutoNaoCadastradoError`, `IdentificadorDuplicadoError`, `QuantidadeInvalidaError`, `EstoqueInsuficienteError`, `ReservaNaoEncontradaError`, `ReservaJaFinalizadaError`, `DadosInvalidosError`.

Exemplo de uso:

```python
from estoque import Estoque

e = Estoque("meu_estoque.json")
e.cadastrar_produto("P1", "Caneta", "2.50")
e.adicionar_unidades("P1", 10)
rid = e.criar_reserva("P1", 4)
e.confirmar_reserva(rid)
print(e.consultar_quantidade("P1"))   # 6
print(e.calcular_valor_total())       # 15.00
```
