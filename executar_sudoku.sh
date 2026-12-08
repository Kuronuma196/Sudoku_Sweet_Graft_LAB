#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
PYTHON="$(command -v python3 || command -v python || true)"
if [ -z "$PYTHON" ]; then echo "Python 3 não foi encontrado."; exit 1; fi
if ! "$PYTHON" -c 'import tkinter' >/dev/null 2>&1; then
  echo "Tkinter não está instalado. Tentando instalar automaticamente..."
  if command -v apt-get >/dev/null && command -v sudo >/dev/null; then sudo apt-get update && sudo apt-get install -y python3-tk; else echo "Instale o pacote python3-tk e execute novamente."; exit 1; fi
fi
if [ ! -x ".sudoku_venv/bin/python" ]; then
  echo "Criando ambiente automático..."
  "$PYTHON" -m venv .sudoku_venv
  .sudoku_venv/bin/python -m pip install --upgrade pip --disable-pip-version-check
  .sudoku_venv/bin/python -m pip install -r requirements.txt --disable-pip-version-check
fi
.sudoku_venv/bin/python main.py
