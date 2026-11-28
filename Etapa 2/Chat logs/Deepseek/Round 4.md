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

Ran terminal command: Remove-Item -Recurse -Force __pycache__; Get-ChildItem -Force | Select-Object Name

Implementado em `estoque.py` com testes em `test_estoque.py` — 14 testes passando.

## Decisões de projeto

- **Persistência**: JSON local (`estoque.json` por padrão), gravado de forma atômica (`tempfile` + `os.replace`), então uma falha de escrita não corrompe o arquivo. Apenas biblioteca padrão.
- **Preço**: `Decimal` internamente (armazenado como string no JSON) para evitar erros de ponto flutuante em `valor_total()`.
- **Validação antes de mutação**: toda operação valida produto, quantidade e disponibilidade *antes* de alterar qualquer campo; o histórico só é gravado após a validação, garantindo que operações inválidas não mudem o estado.
- **Reservas**: cada reserva tem status `ativa`/`confirmada`/`cancelada`. A quantidade disponível é `quantidade - reservas ativas`, e tanto `remover_unidades` quanto `criar_reserva` usam esse valor.
- **Histórico**: lista cronológica de entradas com `tipo`, `produto_id`, `quantidade`, `detalhes` e `timestamp` ISO.

## API

```python
from estoque import Estoque

e = Estoque("estoque.json")
e.cadastrar_produto("P1", "Caneta", "2.50")
e.adicionar_unidades("P1", 10)
e.remover_unidades("P1", 2)
e.consultar_quantidade("P1")            # 8
e.consultar_quantidade_disponivel("P1") # 8 (desconta reservas ativas)
e.atualizar_preco("P1", "3.00")
e.valor_total()                         # Decimal('24.00')

r = e.criar_reserva("P1", 3)            # "R0001"
e.confirmar_reserva(r)                  # efetiva a retirada
# ou e.cancelar_reserva(r)              # libera as unidades

e.historico()                           # lista cronológica
```

Exceções (todas derivam de `EstoqueError`): `ProdutoNaoCadastradoError`, `IdentificadorDuplicadoError`, `QuantidadeInvalidaError`, `EstoqueInsuficienteError`, `ReservaNaoEncontradaError`, `ReservaJaFinalizadaError`, `DadosInvalidosError`.

Para rodar os testes: `python -m unittest -v test_estoque`.
