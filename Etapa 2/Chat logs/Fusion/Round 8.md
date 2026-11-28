Read skill `python-fact-grounded-coding`

Completed with input: {"skill":"python-fact-grounded-coding"}

Requested chat rename
Completed with input: {
  "title": "Implement persistent inventory",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Mode,Length,Name

Find files matching `**/*`

Ran terminal command: Get-Location; Get-ChildItem -Force | Format-Table -AutoSize Name,Mode,Length

Vou implementar em `estoque.py` com persistência JSON atômica e testes focados nas regras de estoque, reservas e operações inválidas.

Edit ,

Ran terminal command: python -m unittest -v

Edit

Ran terminal command: python -m unittest -v

Edit

Edit

Ran terminal command: python -m unittest -v

Implementei a classe `Estoque` e os testes em `test_estoque.py`.

O estoque é salvo localmente em JSON (por padrão, `estoque.json`), sem dependências externas. A classe oferece cadastro, movimentações, consulta de disponibilidade, atualização de preços, cálculo do valor total, reservas, confirmação, cancelamento e histórico cronológico. Operações inválidas não alteram o estado persistido nem o histórico.

Validação: `python -m unittest -v` — **5 testes aprovados**.
