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
