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

Ran terminal command: Remove-Item -Recurse -Force .\__pycache__; Get-ChildItem -Force | Select-Object Name

Implementação concluída e verificada: **16 testes passando**.

## Arquivos

- `estoque.py` — classe `Estoque` + exceções específicas
- `test_estoque.py` — suíte `unittest` (sem dependências externas)

## API

| Método                                                                                   | Descrição                                          |
| ----------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| `cadastrar_produto(id, nome, preco)`                                                    | Cadastra produto (id único, preço via `Decimal`) |
| `adicionar_unidades(id, qtd)`                                                           | Entrada de estoque                                   |
| `remover_unidades(id, qtd)`                                                             | Saída, limitada ao disponível (não reservado)     |
| `consultar_quantidade(id)` / `consultar_disponivel(id)` / `consultar_reservado(id)` | Consultas                                            |
| `atualizar_preco(id, preco)`                                                            | Atualiza preço unitário                            |
| `calcular_valor_total()`                                                                | Soma `preço × quantidade` com `Decimal`        |
| `criar_reserva(id, qtd)` → `"R000001"`                                               | Reserva unidades                                     |
| `confirmar_reserva(rid)` / `cancelar_reserva(rid)`                                    | Efetiva a retirada / libera as unidades              |
| `consultar_reserva(rid)`, `listar_produtos()`, `obter_historico()`                  | Leitura                                              |

## Decisões de projeto

- **Persistência**: JSON local (`estoque.json` por padrão), gravado de forma atômica (`tempfile` + `os.replace` + `fsync`), então uma falha de escrita não corrompe o arquivo existente. Arquivo corrompido levanta `EstoqueError` na carga.
- **Atomicidade das operações**: toda validação ocorre *antes* de qualquer mutação; erros não geram entrada no histórico nem alteram quantidades (coberto por `test_operacoes_invalidas_nao_alteram_estado`).
- **Reservas**: `quantidade` é o total físico; `reservado` é o comprometido. `disponivel = quantidade - reservado` limita retiradas e novas reservas. Confirmar decrementa ambos; cancelar decrementa apenas `reservado`.
- **Validações**: quantidades devem ser `int` > 0 (rejeita `bool`, `float`, `str`); preços devem ser finitos e ≥ 0; ids devem ser strings não vazias.
- **Histórico**: lista cronológica com `tipo`, `data_hora` (UTC ISO-8601) e detalhes (`entrada`, `saida`, `cadastro`, `atualizacao_preco`, `reserva_criada`, `reserva_confirmada`, `reserva_cancelada`).

```python
from estoque import Estoque

e = Estoque("estoque.json")
e.cadastrar_produto("p1", "Caneta", "2.50")
e.adicionar_unidades("p1", 10)
r = e.criar_reserva("p1", 3)
e.confirmar_reserva(r)
print(e.consultar_quantidade("p1"), e.calcular_valor_total())  # 7 17.50
```

Execução dos testes: `python -m unittest -v test_estoque`
