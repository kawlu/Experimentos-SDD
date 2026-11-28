Requested chat rename

Completed with input: {
  "title": "Classe Estoque em Python",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Get-ChildItem -Force -Recurse | Select-Object FullName, Length | Format-Table -AutoSize

Ran terminal command: Write-Output "count: $((Get-ChildItem -Force -Recurse | Measure-Object).Count)"; Get-ChildItem -Force | ForEach-Object { $_.Name }

Ran terminal command: python --version; python -c "import sys; print(sys.executable)"

Create

Create

Ran terminal command: python -m unittest -v test_estoque 2>&1 | Select-Object -Last 40

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length; Get-ChildItem -Recurse -Filter "__pycache__" | Select-Object FullName

Ran terminal command: Remove-Item -Recurse -Force "__pycache__"; Get-ChildItem -Force | Select-Object Name

Implementei a classe em `estoque.py` com testes em `test_estoque.py`. Os 13 testes passam (`python -m unittest -v test_estoque`).

**API principal**

| Método                                                                     | Descrição                                         |
| --------------------------------------------------------------------------- | --------------------------------------------------- |
| `cadastrar_produto(id, nome, preco)`                                      | Cadastra produto (id único, preço em `Decimal`) |
| `adicionar_unidades(id, qtd)` / `remover_unidades(id, qtd)`             | Entrada/saída de unidades                          |
| `consultar_quantidade(id)`                                                | Quantidade total em estoque                         |
| `consultar_quantidade_livre(id)` / `consultar_quantidade_reservada(id)` | Quantidades não reservadas / reservadas            |
| `atualizar_preco(id, preco)`                                              | Atualiza preço unitário                           |
| `calcular_valor_total()`                                                  | Valor monetário total (`Decimal`)                |
| `criar_reserva(id, qtd)` → `reserva_id`                                | Reserva unidades livres                             |
| `confirmar_reserva(rid)` / `cancelar_reserva(rid)`                      | Efetiva retirada / libera unidades                  |
| `obter_historico()`                                                       | Histórico cronológico (cópias)                   |

**Decisões de projeto**

- **Persistência**: JSON local (`estoque.json` por padrão), gravado de forma atômica (arquivo temporário + `os.replace` + `fsync`), sem dependências externas. O estado é recarregado no construtor.
- **Atomicidade das operações**: toda validação ocorre antes de qualquer mutação; erros levantam exceções específicas (`ProdutoNaoEncontradoError`, `IdentificadorDuplicadoError`, `QuantidadeInvalidaError`, `EstoqueInsuficienteError`, `ReservaNaoEncontradaError`, `DadosInvalidosError`) e o estado/histórico permanecem intactos.
- **Reservas**: `quantidade` é o total físico; retiradas e novas reservas só usam a quantidade **livre** (total − reservas ativas). Confirmar uma reserva decrementa o total; cancelar apenas libera.
- **Preços**: `Decimal` internamente (armazenado como string no JSON) para evitar erros de ponto flutuante; preços negativos ou não numéricos são rejeitados.
- **Histórico**: cada movimentação bem-sucedida registra `tipo`, `produto_id`, `quantidade` e `timestamp` UTC em ordem cronológica.

Exemplo de uso:

```python
from estoque import Estoque

e = Estoque("estoque.json")
e.cadastrar_produto("p1", "Caneta", "2.50")
e.adicionar_unidades("p1", 10)
rid = e.criar_reserva("p1", 4)
e.confirmar_reserva(rid)
print(e.consultar_quantidade("p1"))   # 6
print(e.calcular_valor_total())       # 15.00
```
