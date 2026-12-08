"""Ponto de entrada executável do Sudoku Sweet Graph Lab."""
from pathlib import Path
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from .interface_grafica import criar_app
except ImportError:
    from interface_grafica import criar_app


if __name__ == "__main__":
    janela, _ = criar_app()
    janela.mainloop()
