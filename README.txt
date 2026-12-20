Projeto Sudoku Sweet Graph Lab

Pastas:
- versao_com_docstrings: código documentado.
- versao_sem_docstrings: código equivalente sem docstrings/comentários.

Execução a partir da raiz:
  python3 -m versao_com_docstrings.main
  python3 -m versao_sem_docstrings.main

Para testar em ambiente sem monitor:
  sudo apt-get install -y python3-tk xvfb
  xvfb-run -a python3 teste_gui.py

Execução automática:
- Windows: abra a pasta da variante e dê duplo clique em executar_sudoku.bat.
- PowerShell: execute executar_sudoku.ps1.
- Linux/macOS: execute ./executar_sudoku.sh.
Na primeira execução, o lançador cria .sudoku_venv e instala Pillow automaticamente.

Atalho principal no Windows:
- Extraia o ZIP.
- Na raiz, dê duplo clique em INICIAR_SUDOKU.bat.
- Ele abre automaticamente a versão documentada e prepara as dependências.


========================================
MODO WEB (FASTAPI) — DESENVOLVIMENTO LOCAL
========================================

O modo desktop continua sendo iniciado por main.py ou pelos scripts executar_sudoku.
Para executar a versão web localmente, use Python 3.12 ou superior:

Windows (PowerShell):
  py -3.12 -m venv .venv
  .\.venv\Scripts\Activate.ps1
  python -m pip install --upgrade pip
  pip install -r requirements.txt
  uvicorn web_app:app --reload

Depois, abra:
  http://127.0.0.1:8000

A documentação interativa da API fica em:
  http://127.0.0.1:8000/docs

DEPLOY NA VERCEL
- Importe o repositório Sudoku_Sweet_Graft_LAB na Vercel.
- Para testar esta implementação sem alterar a produção, selecione a branch
  feature/vercel-hybrid-web como branch de Preview.
- A configuração do entrypoint FastAPI está em pyproject.toml.
- Os assets e arquivos do motor compartilhado são incluídos pelo vercel.json.
- O desktop continua usando main.py e interface_grafica.py.

Endpoints web:
  GET  /health
  POST /api/new
  POST /api/solve
  POST /api/hint
  POST /api/validate

Observação: esta é a primeira etapa da versão web. Faça os testes funcionais
e visuais antes de promover a branch para produção.
