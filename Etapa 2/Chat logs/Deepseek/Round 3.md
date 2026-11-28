Requested chat rename

Completed with input: {
  "title": "Classe Estoque em Python",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Get-ChildItem -Force -Recurse | Select-Object FullName, Length | Format-Table -AutoSize; python --version

Diretório vazio. Vou criar a implementação.

Create

Agora os testes.

Create

Ran terminal command: python -m unittest -v test_estoque 2>&1 | Select-Object -Last 40

Ran terminal command: Get-ChildItem -Force | Select-Object Name, Length

Ran terminal command: Remove-Item -Recurse -Force __pycache__; Get-ChildItem -Force | Select-Object Name

Implementação concluída e validada: **15 testes passando**.

## Arquivos

- `estoque.py` — classe `Estoque` + exceções específicas
- `test_estoque.py` — suíte `unittest` (só stdlib)

## API

| Método                                                                                 | Descrição                                                                      |
| --------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| `cadastrar_produto(id, nome, preco)`                                                  | Cadastra com id único; preço aceito como `str`/`int`/`Decimal`/`float` |
| `adicionar(id, qtd)`                                                                  | Entrada de unidades                                                              |
| `remover(id, qtd)`                                                                    | Saída, limitada ao **disponível** (total − reservado)                   |
| `consultar_quantidade(id)` / `consultar_disponivel(id)` / `consultar_produto(id)` | Consultas                                                                        |
| `atualizar_preco(id, preco)`                                                          | Atualiza preço unitário                                                        |
| `valor_total()`                                                                       | Soma `preço × quantidade` em `Decimal`                                     |
| `criar_reserva(id, qtd)` → `"R000001"`                                             | Reserva unidades                                                                 |
| `confirmar_reserva(rid)`                                                              | Efetiva a retirada                                                               |
| `cancelar_reserva(rid)`                                                               | Libera as unidades                                                               |
| `consultar_reserva(rid)` / `listar_produtos()` / `historico()`                    | Leitura                                                                          |

## Decisões de projeto

- **Validação antes de qualquer escrita**: cada operação valida tudo primeiro; só então muta o estado e persiste. Teste `test_operacao_invalida_nao_altera_arquivo` compara os bytes do arquivo antes/depois de falhas.
- **Disponibilidade**: `disponível = quantidade − reservas ativas`. Retiradas e novas reservas usam esse valor, impedindo consumir unidades reservadas.
- **Dinheiro em `Decimal`** (quantizado a 2 casas), nunca `float` — evita erro de arredondamento no valor total.
- **Quantidades**: apenas `int > 0`; `bool`, `float` e `str` são rejeitados com `QuantidadeInvalidaError`.
- **Persistência atômica**: grava em arquivo temporário no mesmo diretório + `os.replace`, com `fsync` — evita arquivo corrompido em falha de escrita.
- **Histórico** append-only com `timestamp` ISO, tipo (`cadastro`, `entrada`, `saida`, `preco`, `reserva`, `confirmacao`, `cancelamento`), produto, quantidade e detalhes (ex.: preço anterior/novo, id da reserva).
- **Exceções** herdam de `EstoqueError`: `ProdutoDuplicadoError`, `ProdutoNaoCadastradoError`, `QuantidadeInvalidaError`, `EstoqueInsuficienteError`, `ReservaNaoEncontradaError`, `DadosInvalidosError`.

## Uso

```python
from estoque import Estoque

e = Estoque("estoque.json")
e.cadastrar_produto("P1", "Caneta", "2.50")
e.adicionar("P1", 10)
rid = e.criar_reserva("P1", 4)
e.remover("P1", 6)          # ok: 6 disponíveis
e.confirmar_reserva(rid)    # quantidade final: 0
print(e.valor_total())      # 0.00
```

Executar testes: `python -m unittest -v test_estoque`
