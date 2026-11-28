Requested chat rename

Completed with input: {
  "title": "Classe Estoque em Python",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Get-ChildItem -Force -Recurse -Depth 2 | Select-Object FullName, Length | Format-Table -AutoSize

Ran terminal command: Get-Location; (Get-ChildItem -Force | Measure-Object).Count

Ran terminal command: python --version; python -c "import sys; print(sys.executable)"

Create

Create

Ran terminal command: python -m unittest -v test_estoque 2>&1 | Select-Object -Last 40

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Remove-Item -Recurse -Force __pycache__; Get-ChildItem -Force | Select-Object Name

Implementado em `estoque.py` com testes em `test_estoque.py` — 16 testes passando.

## API

| Método                                                                                   | Descrição                                      |
| ----------------------------------------------------------------------------------------- | ------------------------------------------------ |
| `cadastrar_produto(id, nome, preco)`                                                    | Cadastra produto (quantidade inicial 0)          |
| `adicionar_unidades(id, qtd)`                                                           | Entrada de estoque                               |
| `remover_unidades(id, qtd)`                                                             | Saída, limitada ao disponível (não reservado) |
| `consultar_quantidade(id)` / `consultar_disponivel(id)` / `consultar_reservado(id)` | Consultas                                        |
| `atualizar_preco(id, preco)`                                                            | Atualiza preço unitário                        |
| `valor_total()`                                                                         | `preco × quantidade` somado, em `Decimal`   |
| `criar_reserva(id, qtd)` → `"R0001"`                                                 | Reserva unidades                                 |
| `confirmar_reserva(rid)`                                                                | Efetiva a retirada                               |
| `cancelar_reserva(rid)`                                                                 | Libera as unidades                               |
| `historico()`                                                                           | Lista cronológica de movimentações            |
| `listar_produtos()`                                                                     | Visão consolidada                               |

## Decisões de projeto

- **Persistência**: JSON local (`estoque.json` por padrão), escrita atômica via arquivo temporário + `os.replace`, com `fsync`. Só biblioteca padrão.
- **Invariantes**: cada operação valida *antes* de mutar; a gravação ocorre só após sucesso. Assim, exceções nunca deixam estado parcial nem entram no histórico.
- **Disponibilidade**: `disponivel = quantidade - reservado`. Retiradas e novas reservas usam esse valor, impedindo tocar unidades reservadas.
- **Reservas**: máquina de estados `ativa → confirmada | cancelada`; reutilizar uma reserva finalizada levanta `ReservaJaFinalizadaError`.
- **Preço**: `Decimal` (evita erro de ponto flutuante); valores negativos, `NaN`/`Infinity` e booleanos são rejeitados.
- **Quantidade**: exige `int` estrito (`bool` e `float` rejeitados) e `> 0`.
- **Histórico**: cada entrada tem `data_hora` ISO com microssegundos, `tipo`, `produto`, `quantidade` e detalhes (ex.: `reserva_id`, preços anterior/novo).

## Exceções

`EstoqueError` (base) → `ProdutoNaoCadastradoError`, `IdentificadorDuplicadoError`, `QuantidadeInvalidaError`, `EstoqueInsuficienteError`, `ReservaNaoEncontradaError`, `ReservaJaFinalizadaError`. Entradas malformadas de identificador/nome/preço levantam `ValueError`.

## Exemplo

```python
from estoque import Estoque

e = Estoque("estoque.json")
e.cadastrar_produto("P1", "Caneta", "2.50")
e.adicionar_unidades("P1", 10)
r = e.criar_reserva("P1", 4)      # disponível: 6
e.confirmar_reserva(r)            # quantidade: 6
print(e.valor_total())            # 15.00
```

Executar os testes: `python -m unittest -v test_estoque`
