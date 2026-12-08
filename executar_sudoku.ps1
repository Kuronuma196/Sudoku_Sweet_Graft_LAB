$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$python = Get-Command py -ErrorAction SilentlyContinue
if ($python) { $runner = 'py' ; $runnerArgs = @('-3') } else {
  $python = Get-Command python -ErrorAction SilentlyContinue
  if (-not $python) { Write-Host 'Python 3 nao foi encontrado. Instale em https://www.python.org/downloads/'; Read-Host 'Pressione Enter'; exit 1 }
  $runner = 'python'; $runnerArgs = @()
}
if (-not (Test-Path '.sudoku_venv\Scripts\python.exe')) {
  Write-Host 'Criando ambiente automatico...'
  & $runner @runnerArgs -m venv .sudoku_venv
  & .\.sudoku_venv\Scripts\python.exe -m pip install --upgrade pip --disable-pip-version-check
  & .\.sudoku_venv\Scripts\python.exe -m pip install -r requirements.txt --disable-pip-version-check
}
& .\.sudoku_venv\Scripts\python.exe main.py
