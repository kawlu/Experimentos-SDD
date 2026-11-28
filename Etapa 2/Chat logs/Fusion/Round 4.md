Requested chat rename

Completed with input: {
  "title": "Implementar classe Estoque",
  "automatic": true
}

Find files matching `**/*`

Search for `.`

Ran terminal command: Get-ChildItem -Force | Select-Object Mode,Name,Length

Vou criar o módulo com persistência JSON local e testes focados nas reservas, validações e recuperação do estado após reabrir o arquivo.

Edit ,

Ran terminal command: python -m py_compile estoque.py test_estoque.py

Ran terminal command: python -m unittest -v

Edit ,

Ran terminal command: python -m unittest -v

Search for `^(class Estoque|    def (cadastrar_produto|reservar|confirmar_reserva|cancela...`

Implementei a classe `Estoque` em `estoque.py`. Ela salva os dados e o histórico cronológico em JSON local, impede operações inválidas e controla reservas — que reduzem a quantidade disponível até serem confirmadas ou canceladas.

Adicionei testes em `test_estoque.py`. Validação: `python -m unittest -v` — 6 testes passaram.
