Requested chat rename

Completed with input: {
  "title": "Classe Estoque em Python",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Get-ChildItem -Force -Recurse | Select-Object FullName, Length | Format-Table -AutoSize

Ran terminal command: Get-Location; (Get-ChildItem -Force | Measure-Object).Count

Create

Create

Ran terminal command: python -m unittest -v test_estoque 2>&1 | Select-Object -Last 40

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Remove-Item -Recurse -Force .\__pycache__; Get-ChildItem -Force | Select-Object Name

Implementado em `estoque.py` com testes em `test_estoque.py` — 16 testes passando.

## API

| Método                                                                                 | Descrição                                                    |
| --------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| `cadastrar_produto(id, nome, preco)`                                                  | Cadastra produto (quantidade inicial 0); rejeita id duplicado  |
| `adicionar_unidades(id, qtd)`                                                         | Entrada de estoque                                             |
| `remover_unidades(id, qtd)`                                                           | Saída, limitada ao **disponível** (total − reservado) |
| `consultar_quantidade(id)` / `consultar_disponivel(id)` / `consultar_produto(id)` | Consultas                                                      |
| `atualizar_preco(id, preco)`                                                          | Atualiza preço unitário                                      |
| `valor_total()`                                                                       | Σ preço × quantidade                                        |
| `criar_reserva(id, qtd)` → `"R0001"`                                               | Reserva unidades                                               |
| `confirmar_reserva(rid)`                                                              | Efetiva a retirada das unidades reservadas                     |
| `cancelar_reserva(rid)`                                                               | Libera as unidades                                             |
| `consultar_reserva(rid)` / `listar_produtos()`                                      | Consultas                                                      |
| `historico()`                                                                         | Lista cronológica de movimentações                          |

## Decisões de projeto

- **Persistência**: JSON em arquivo local (`estoque.json` por padrão), gravado de forma atômica (temp file + `os.replace`), sem dependências externas.
- **Reservas**: unidades reservadas continuam no estoque físico, mas saem do *disponível*; por isso retiradas e novas reservas não podem consumi-las. Confirmar subtrai do estoque físico; cancelar apenas libera.
- **Atomicidade**: toda validação ocorre antes de qualquer mutação e o `_salvar()` só é chamado no fim, então operações inválidas não alteram estado nem histórico (coberto por `test_operacoes_invalidas_nao_alteram_estado`).
- **Validações**: quantidades devem ser inteiros > 0 (`bool` rejeitado), preços numéricos ≥ 0, ids/nomes não vazios.
- **Erros**: hierarquia sob `EstoqueError` — `ProdutoNaoCadastradoError`, `ProdutoJaCadastradoError`, `QuantidadeInvalidaError`, `EstoqueInsuficienteError`, `ReservaNaoEncontradaError`, `PrecoInvalidoError`.

```python
from estoque import Estoque

e = Estoque("estoque.json")
e.cadastrar_produto("P1", "Caneta", 2.50)
e.adicionar_unidades("P1", 10)
r = e.criar_reserva("P1", 4)      # disponível: 6
e.remover_unidades("P1", 6)       # ok
e.confirmar_reserva(r)            # estoque físico: 0
print(e.valor_total(), e.historico())
```

Executar testes: `python -m unittest -v test_estoque`
