Read skill `python-fact-grounded-coding`

Completed with input: {"skill":"python-fact-grounded-coding"}

Vou verificar a estrutura do projeto e os padrões existentes para integrar a classe e seus testes sem alterar o escopo.

Requested chat rename
Completed with input: {
  "title": "Implementar classe Estoque",
  "automatic": true
}

Read
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Spec Determinist Test\\Fusion\\5 Round"
}

Ran terminal command: Get-ChildItem -Force | Select-Object Mode,Name,Length

Ran terminal command: Get-Location; Get-ChildItem -Force -Recurse -Depth 3 | Select-Object FullName,Mode,Length

O diretório está vazio, então vou criar uma implementação autocontida em `estoque.py` e testes `unittest`. A persistência será JSON local, com gravações atômicas para que falhas de validação não alterem o estoque salvo.

Edit ,

Ran terminal command: python -m unittest -v

Ran terminal command: Select-String -Path .\estoque.py -Pattern '^class Estoque','^    def (cadastrar_produto|adicionar_unidades|remover_unidades|consultar_quantidade|atualizar_preco|calcular_valor_total|criar_reserva|confirmar_reserva|cancelar_reserva|consultar_historico)' | Select-Object LineNumber,Line; Get-ChildItem -Force | Select-Object Name,Mode

Implementei a classe `Estoque`, com persistência em JSON local, controle de reservas e histórico cronológico. O valor total usa `Decimal` para evitar imprecisão comum em cálculos monetários; operações inválidas não alteram o estado salvo.

Os testes em `test_estoque.py` passaram: **5 testes, todos aprovados** (`python -m unittest -v`).
