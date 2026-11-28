Requested chat rename

Completed with input: {
  "title": "Classe Estoque em Python",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Get-ChildItem -Force -Recurse | Select-Object FullName, Length | Format-Table -AutoSize

Ran terminal command: $p = (Get-Location).Path; Write-Output "PWD: $p"; (Get-ChildItem -Force | Measure-Object).Count

Ran terminal command: python --version; python -c "import sys; print(sys.executable)"

Create

Create

Ran terminal command: python -m unittest -v test_estoque 2>&1 | Select-Object -Last 40

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Remove-Item -Recurse -Force __pycache__; Get-ChildItem -Force | Select-Object Name

Implementei a classe em `estoque.py` com testes em `test_estoque.py` — 14 testes passando.

## API

| Método                                                                                   | Descrição                                                |
| ----------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| `cadastrar_produto(id, nome, preco)`                                                    | Cadastra produto (rejeita ID duplicado)                    |
| `adicionar_unidades(id, qtd)`                                                           | Entrada de estoque                                         |
| `remover_unidades(id, qtd)`                                                             | Saída, limitada ao **disponível** (não reservado) |
| `consultar_quantidade(id)` / `consultar_disponivel(id)` / `consultar_reservado(id)` | Consultas                                                  |
| `consultar_produto(id)` / `listar_produtos()`                                         | Ficha completa                                             |
| `atualizar_preco(id, preco)`                                                            | Atualiza preço unitário                                  |
| `valor_total()`                                                                         | Soma `preço × quantidade` de todos os produtos         |
| `criar_reserva(id, qtd)` → `"R000001"`                                               | Reserva unidades                                           |
| `confirmar_reserva(rid)`                                                                | Efetiva a retirada                                         |
| `cancelar_reserva(rid)`                                                                 | Libera as unidades                                         |
| `consultar_reserva(rid)`                                                                | Status da reserva                                          |
| `historico()`                                                                           | Lista cronológica de movimentações                      |

## Decisões de projeto

- **Disponibilidade**: cada produto guarda `quantidade` (física) e `reservado`. Retiradas e novas reservas só podem usar `quantidade - reservado`, o que impede tocar unidades reservadas.
- **Atomicidade**: toda validação ocorre **antes** de qualquer mutação; a gravação em disco é feita por arquivo temporário + `os.replace` (escrita atômica). Operações inválidas lançam exceção e deixam estado e histórico intactos.
- **Dinheiro**: `Decimal` com quantização em 2 casas, evitando erros de ponto flutuante (`28.30`, não `28.299999`).
- **Validação de quantidade**: exige `int` real (rejeita `bool`, `float`, `str`) e `> 0`.
- **Histórico**: cada entrada tem `data_hora` ISO com microssegundos, `tipo`, `produto`, `quantidade` e `detalhes` (ex.: preço anterior/novo, `reserva_id`).
- **Persistência**: JSON único (`estoque.json` por padrão) com produtos, reservas, histórico e contador de reservas; recarregado no construtor.
- **Exceções**: hierarquia sob `EstoqueError` — `ProdutoNaoCadastradoError`, `IdentificadorDuplicadoError`, `QuantidadeInvalidaError`, `EstoqueInsuficienteError`, `ReservaNaoEncontradaError`, `ReservaJaFinalizadaError`, `DadosInvalidosError`.

## Exemplo

```python
from estoque import Estoque

e = Estoque("estoque.json")
e.cadastrar_produto("P1", "Caneta", "2.50")
e.adicionar_unidades("P1", 10)

r = e.criar_reserva("P1", 4)      # disponível: 6
e.remover_unidades("P1", 7)       # EstoqueInsuficienteError
e.confirmar_reserva(r)            # quantidade: 6, reservado: 0
print(e.valor_total())            # 15.00
```

Execução dos testes: `python -m unittest -v test_estoque`.
