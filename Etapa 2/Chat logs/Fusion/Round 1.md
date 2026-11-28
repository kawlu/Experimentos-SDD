Read skill `python-fact-grounded-coding`

Completed with input: {"skill":"python-fact-grounded-coding"}

Requested chat rename
Completed with input: {
  "title": "Implementar classe Estoque",
  "automatic": true
}

Read
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Spec Determinist Test\\Fusion\\1 Round"
}

Read
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Spec Determinist Test\\Fusion\\1 Round"
}

Ran terminal command: Get-ChildItem -Force | Select-Object Mode,Length,Name

Ran terminal command: Get-Location; Get-ChildItem -Force -Recurse -Depth 2 | Select-Object FullName,Length

Edit ,

Ran terminal command: python -m py_compile estoque.py test_estoque.py

Ran terminal command: python -m unittest -v

Ran terminal command: $cache = Join-Path (Get-Location) '__pycache__'; if (Test-Path -LiteralPath $cache) { Get-ChildItem -LiteralPath $cache -Force | Select-Object Name,Length; Remove-Item -LiteralPath $cache -Recurse -Force }; Get-ChildItem -Force | Select-Object Name,Length

Implementei `estoque.py` com cadastro, movimentações, consultas, preços, reservas, histórico e persistência local em JSON. Operações inválidas são rejeitadas sem alterar o estoque ou o histórico.

Adicionei testes em `test_estoque.py`. Validação: **4 testes passaram** e os arquivos compilaram com `py_compile`.
