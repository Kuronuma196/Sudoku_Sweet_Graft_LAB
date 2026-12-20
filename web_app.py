"""Aplicação web FastAPI do Sudoku Sweet Graph Lab.

A interface Tkinter continua disponível pelo ponto de entrada main.py.
A Vercel carrega esta aplicação através de [tool.vercel].entrypoint.
"""
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from classes.tabuleiro import TabuleiroSudoku

ROOT = Path(__file__).resolve().parent
WEB_DIR = ROOT / "web"
ASSETS_DIR = ROOT / "assets"

app = FastAPI(
    title="Sudoku Sweet Graph Lab",
    description="Sudoku como problema de coloração de grafos, com backtracking e MRV.",
    version="1.0.0",
)

app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")


class NewGameRequest(BaseModel):
    clues: Annotated[int, Field(ge=17, le=81)] = 30


class GameRequest(BaseModel):
    board: list[list[Annotated[int, Field(ge=0, le=9)]]]
    clues: list[Annotated[int, Field(ge=0, le=80)]] = Field(default_factory=list)


def _engine(board: list[list[int]], clues: list[int]) -> TabuleiroSudoku:
    if len(board) != 9 or any(len(row) != 9 for row in board):
        raise HTTPException(status_code=422, detail="O tabuleiro deve ter 9 linhas e 9 colunas.")
    if any(value not in range(10) for row in board for value in row):
        raise HTTPException(status_code=422, detail="As células devem conter valores entre 0 e 9.")
    if any(index not in range(81) for index in clues):
        raise HTTPException(status_code=422, detail="Há uma posição de pista inválida.")

    engine = TabuleiroSudoku(gerar_solucao_inicial=False)
    engine.grade = [row[:] for row in board]
    engine.pistas = set(clues)
    return engine


def _payload(engine: TabuleiroSudoku) -> dict:
    return {
        "board": engine.grade,
        "clues": sorted(engine.pistas),
        "attempts": engine.tentativas,
        "elapsed_ms": round(engine.tempo_resolucao * 1000, 3),
    }


def _has_conflicts(board: list[list[int]]) -> bool:
    """Detecta números repetidos em linhas, colunas e regiões 3×3."""
    for row in board:
        values = [value for value in row if value]
        if len(values) != len(set(values)):
            return True

    for column in range(9):
        values = [board[row][column] for row in range(9) if board[row][column]]
        if len(values) != len(set(values)):
            return True

    for box_row in range(0, 9, 3):
        for box_column in range(0, 9, 3):
            values = [
                board[row][column]
                for row in range(box_row, box_row + 3)
                for column in range(box_column, box_column + 3)
                if board[row][column]
            ]
            if len(values) != len(set(values)):
                return True
    return False


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok", "application": "Sudoku Sweet Graph Lab"}


@app.post("/api/new")
def new_game(request: NewGameRequest):
    engine = TabuleiroSudoku(gerar_solucao_inicial=False)
    engine.gerar(request.clues)
    return _payload(engine)


@app.post("/api/solve")
def solve_game(request: GameRequest):
    engine = _engine(request.board, request.clues)
    if _has_conflicts(engine.grade):
        raise HTTPException(status_code=422, detail="Há números repetidos em uma linha, coluna ou região 3×3.")
    if not engine.resolver():
        raise HTTPException(status_code=422, detail="O tabuleiro contém conflitos ou não possui solução.")
    return _payload(engine)


@app.post("/api/hint")
def give_hint(request: GameRequest):
    engine = _engine(request.board, request.clues)
    if _has_conflicts(engine.grade):
        raise HTTPException(status_code=422, detail="Há números repetidos em uma linha, coluna ou região 3×3.")
    if not engine.resolver():
        raise HTTPException(status_code=422, detail="Não foi possível encontrar uma solução para este tabuleiro.")

    for position in range(81):
        row, column = divmod(position, 9)
        if position not in engine.pistas and request.board[row][column] == 0:
            value = engine.grade[row][column]
            updated_board = [line[:] for line in request.board]
            updated_board[row][column] = value
            return {
                "board": updated_board,
                "clues": sorted(engine.pistas),
                "attempts": engine.tentativas,
                "elapsed_ms": round(engine.tempo_resolucao * 1000, 3),
                "hint": {"row": row, "column": column, "value": value},
            }

    raise HTTPException(status_code=409, detail="Não há células vazias para receber uma dica.")


@app.post("/api/validate")
def validate_game(request: GameRequest):
    engine = _engine(request.board, request.clues)
    complete = all(value != 0 for row in engine.grade for value in row)
    conflicts = _has_conflicts(engine.grade)
    return {"complete": complete, "valid": complete and not conflicts and engine.validar(), "conflicts": conflicts}
