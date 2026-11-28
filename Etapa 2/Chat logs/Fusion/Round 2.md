Read skill `python-fact-grounded-coding`

Completed with input: {"skill":"python-fact-grounded-coding"}

Requested chat rename
Completed with input: {
  "title": "Implementação de estoque",
  "automatic": true
}

Find files matching `**/*`

Ran terminal command: Get-Location; Get-ChildItem -Force

A pasta de trabalho está vazia, então vou criar a implementação e testes focados. Vou usar JSON local e gravação atômica para que falhas de validação ou de persistência não deixem alterações parciais no estoque.

Edit ,

Ran terminal command: python -m unittest -v

Os seis testes passaram, cobrindo persistência, reservas, histórico e rejeição de entradas inválidas. Vou acrescentar uma verificação de falha de gravação para garantir que o estado em memória também só seja atualizado depois que o arquivo for salvo.

Edit ,

Ran terminal command: python -B -m unittest -v; Get-ChildItem -Force

Ran terminal command: Remove-Item -LiteralPath '.\__pycache__' -Recurse -Force; Get-ChildItem -Force

Implementei a classe `Estoque` em `estoque.py` e os testes em `test_estoque.py`.

Os dados são persistidos em JSON (por padrão, `estoque.json`). A classe oferece cadastro, entradas e retiradas, consulta de disponibilidade, atualização de preço, cálculo do valor total, reservas, confirmação e cancelamento, além de histórico cronológico. Valida operações antes de alterar o estado e grava o arquivo atomicamente.

Validação: **7 testes passaram** com `python -B -m unittest -v`.
