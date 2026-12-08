"""Contratos abstratos mínimos para o modelo de tabuleiro do Sudoku."""
from abc import ABC, abstractmethod
from collections.abc import Collection


class InterfaceTabuleiro(Collection, ABC):
    """Interface de coleção para um tabuleiro Sudoku."""

    @abstractmethod
    def __iter__(self):
        """Percorre as 81 células do tabuleiro."""

    @abstractmethod
    def __len__(self):
        """Retorna a quantidade de células."""

    @abstractmethod
    def __contains__(self, item):
        """Verifica se um valor aparece no tabuleiro."""

    @abstractmethod
    def gerar(self, pistas):
        """Gera um novo tabuleiro com a quantidade de pistas indicada."""

    @abstractmethod
    def resolver(self):
        """Resolve o tabuleiro usando coloração de grafo."""
