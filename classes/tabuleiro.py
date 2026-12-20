"""Modelo e algoritmo do Sudoku como problema de coloração de grafos."""
import random
import time
from collections.abc import Collection
from .interfaces import InterfaceTabuleiro


class TabuleiroSudoku(InterfaceTabuleiro, Collection):
    """Mantém o tabuleiro, as pistas e resolve por backtracking colorido."""

    def __init__(self, gerar_solucao_inicial=True):
        self.grade = [[0 for _ in range(9)] for _ in range(9)]
        self.pistas = set()
        self.tentativas = 0
        self.tempo_resolucao = 0.0
        self._solucao_base = (
            self._criar_grade_completa()
            if gerar_solucao_inicial
            else [[0 for _ in range(9)] for _ in range(9)]
        )

    def __iter__(self):
        """Itera pelos valores das 81 células."""
        for linha in self.grade:
            yield from linha

    def __len__(self):
        """Retorna 81, o número de vértices do grafo Sudoku."""
        return 81

    def __contains__(self, item):
        """Permite consultar se um número está presente no tabuleiro."""
        return any(item in linha for linha in self.grade)

    def _criar_grade_completa(self):
        base = [[0 for _ in range(9)] for _ in range(9)]

        def preencher(pos):
            if pos == 81:
                return True
            linha, coluna = divmod(pos, 9)
            candidatos = list(range(1, 10))
            random.shuffle(candidatos)
            for valor in candidatos:
                if self._pode_colocar(base, linha, coluna, valor):
                    base[linha][coluna] = valor
                    if preencher(pos + 1):
                        return True
                    base[linha][coluna] = 0
            return False

        preencher(0)
        return base

    @staticmethod
    def _pode_colocar(grade, linha, coluna, valor):
        if valor in grade[linha]:
            return False
        for indice_linha in range(9):
            if grade[indice_linha][coluna] == valor:
                return False
        inicio_linha = (linha // 3) * 3
        inicio_coluna = (coluna // 3) * 3
        for l in range(inicio_linha, inicio_linha + 3):
            for c in range(inicio_coluna, inicio_coluna + 3):
                if grade[l][c] == valor:
                    return False
        return True

    def gerar(self, pistas):
        """Remove células da solução completa, preservando uma solução válida."""
        if not 17 <= pistas <= 81:
            raise ValueError("A quantidade de pistas deve estar entre 17 e 81.")
        self._solucao_base = self._criar_grade_completa()
        self.grade = [linha[:] for linha in self._solucao_base]
        self.pistas = set(random.sample(range(81), pistas))
        for posicao in range(81):
            if posicao not in self.pistas:
                linha, coluna = divmod(posicao, 9)
                self.grade[linha][coluna] = 0
        self.tentativas = 0
        self.tempo_resolucao = 0.0

    def resolver(self):
        """Colore os vértices vazios com backtracking e MRV."""
        inicio = time.perf_counter()
        grade = [linha[:] for linha in self.grade]
        self.tentativas = 0

        def candidatos(linha, coluna):
            usados = set(grade[linha])
            usados.update(grade[i][coluna] for i in range(9))
            inicio_linha = (linha // 3) * 3
            inicio_coluna = (coluna // 3) * 3
            for l in range(inicio_linha, inicio_linha + 3):
                for c in range(inicio_coluna, inicio_coluna + 3):
                    usados.add(grade[l][c])
            return [valor for valor in range(1, 10) if valor not in usados]

        def colorir():
            vazias = []
            for l in range(9):
                for c in range(9):
                    if grade[l][c] == 0:
                        opcoes = candidatos(l, c)
                        if not opcoes:
                            return False
                        vazias.append((len(opcoes), l, c, opcoes))
            if not vazias:
                return True
            _, linha, coluna, opcoes = min(vazias)
            for valor in opcoes:
                self.tentativas += 1
                grade[linha][coluna] = valor
                if colorir():
                    return True
                grade[linha][coluna] = 0
            return False

        sucesso = colorir()
        self.tempo_resolucao = time.perf_counter() - inicio
        if sucesso:
            self.grade = grade
        return sucesso

    def validar(self):
        """Confere se todas as linhas, colunas e blocos contêm 1 a 9."""
        conjunto = set(range(1, 10))
        for linha in self.grade:
            if set(linha) != conjunto:
                return False
        for coluna in range(9):
            if {self.grade[linha][coluna] for linha in range(9)} != conjunto:
                return False
        for inicio_linha in range(0, 9, 3):
            for inicio_coluna in range(0, 9, 3):
                bloco = []
                for l in range(inicio_linha, inicio_linha + 3):
                    for c in range(inicio_coluna, inicio_coluna + 3):
                        bloco.append(self.grade[l][c])
                if set(bloco) != conjunto:
                    return False
        return True

    def editar(self, linha, coluna, valor):
        """Edita uma célula não-pista no modo manual."""
        if (linha * 9 + coluna) in self.pistas:
            return False
        if not (0 <= linha < 9 and 0 <= coluna < 9 and 0 <= valor <= 9):
            return False
        self.grade[linha][coluna] = valor
        return True
