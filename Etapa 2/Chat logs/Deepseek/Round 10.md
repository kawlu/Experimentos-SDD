Requested chat rename

Completed with input: {
  "title": "Classe Estoque em Python",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Get-ChildItem -Force -Recurse | Select-Object FullName, Length | Format-Table -AutoSize; python --version

Create

Create

Ran terminal command: python -m unittest -v test_estoque 2>&1 | Select-Object -Last 30

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Remove-Item -Recurse -Force .\__pycache__; Get-ChildItem -Force | Select-Object Name

Implementado em `estoque.py` com testes em `test_estoque.py` — 14 testes passando.

## API

| Método                                                     | Descrição                                                    |
| ----------------------------------------------------------- | -------------------------------------------------------------- |
| `cadastrar_produto(id, nome, preco)`                      | Cadastra produto (quantidade inicial 0)                        |
| `adicionar_unidades(id, qtd)`                             | Entrada de estoque                                             |
| `remover_unidades(id, qtd)`                               | Saída, limitada ao **disponível** (total − reservado) |
| `consultar_quantidade(id)` / `consultar_disponivel(id)` | Quantidade total / livre de reservas                           |
| `consultar_produto(id)` / `listar_produtos()`           | Dados completos (preço como `Decimal`)                      |
| `atualizar_preco(id, preco)`                              | Atualiza preço unitário                                      |
| `calcular_valor_total()`                                  | Σ preço × quantidade (`Decimal`)                          |
| `criar_reserva(id, qtd)` → `"R0001"`                   | Reserva unidades                                               |
| `confirmar_reserva(rid)`                                  | Efetiva a retirada                                             |
| `cancelar_reserva(rid)`                                   | Libera as unidades                                             |
| `consultar_reserva(rid)`                                  | Status da reserva                                              |
| `obter_historico()`                                       | Lista cronológica de eventos                                  |

## Decisões de projeto

- **Atomicidade**: toda validação ocorre antes de qualquer mutação; a gravação usa arquivo temporário + `os.replace`, então falhas não corrompem o arquivo.
- **Disponibilidade**: `disponível = quantidade − reservas ativas`. Retiradas e novas reservas usam esse valor, impedindo uso de unidades reservadas.
- **Validações**: quantidades devem ser `int > 0` (rejeita `bool`, `float`, `str`); preços devem ser finitos e ≥ 0; identificadores são strings não vazias.
- **Exceções específicas**: `IdentificadorDuplicadoError`, `ProdutoNaoCadastradoError`, `QuantidadeInvalidaError`, `EstoqueInsuficienteError`, `PrecoInvalidoError`, `ReservaNaoEncontradaError` — todas derivam de `EstoqueError`.
- **Persistência**: JSON único (`estoque.json` por padrão) com produtos, reservas, histórico e contador de reservas; recarregado a cada instanciação.
- **Histórico**: eventos com timestamp ISO (`microseconds`), tipo, identificador, quantidade e detalhes (ex.: preço anterior/novo, `reserva_id`).

```python
from estoque import Estoque

e = Estoque("estoque.json")
e.cadastrar_produto("P1", "Caneta", "2.50")
e.adicionar_unidades("P1", 10)
r = e.criar_reserva("P1", 4)
e.remover_unidades("P1", 6)   # ok: disponível = 6
e.confirmar_reserva(r)        # quantidade final = 0
print(e.calcular_valor_total())
```

Executar testes: `python -m unittest -v test_estoque`
