"""Interface Tkinter enriquecida do Sudoku Sweet Graph Lab."""
from pathlib import Path
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, messagebox
try:
    from .classes.tabuleiro import TabuleiroSudoku
except ImportError:
    from classes.tabuleiro import TabuleiroSudoku


class SudokuGUI:
    """Janela do jogo com imagens originais, animação por frames e áudio."""

    def __init__(self, raiz):
        self.raiz = raiz
        self.raiz.title("Sudoku • Sweet Graph Lab")
        self.raiz.minsize(760, 760)
        self.tabuleiro = TabuleiroSudoku()
        self.pistas_var = tk.IntVar(value=30)
        self.dificuldade_var = tk.StringVar(value="Médio")
        self.movimentos_var = tk.IntVar(value=0)
        self.progresso_var = tk.DoubleVar(value=0)
        self.status_var = tk.StringVar(value="Escolha as pistas e gere uma nova aventura.")
        self.animacao_ativa = True
        self.animacao_frame = 0
        self.som_ativo = True
        self._carregar_assets()
        self._configurar_estilo()
        self._montar_interface()
        self._gerar()
        self._animar_mascote()
        self._animar_confetes()

    def _selecionar_dificuldade(self, evento=None):
        """Atualiza o número de pistas a partir do modo selecionado."""
        pistas = {"Fácil": 40, "Médio": 30, "Difícil": 22, "Desafio": 17}
        self.pistas_var.set(pistas[self.dificuldade_var.get()])

    def _carregar_assets(self):
        pasta = Path(__file__).resolve().parent / "assets"
        self.assets = {}
        for nome in ("mascote_sprite.png", "personagens_sprite.png", "fundo_banner.png", "fundo_tabuleiro_suave.png"):
            caminho = pasta / nome
            if caminho.exists():
                self.assets[nome] = tk.PhotoImage(file=str(caminho))
        self.sons = {nome: pasta / f"{nome}.wav" for nome in ("click", "success", "error")}
        self.mascote_img = None
        self.personagens_img = None
        self.bg_img = None

    def _configurar_estilo(self):
        self.raiz.configure(bg="#fff5f7")
        estilo = ttk.Style()
        estilo.theme_use("clam")
        estilo.configure("TFrame", background="#fff5f7")
        estilo.configure("TLabel", background="#fff5f7", foreground="#54243d", font=("Arial", 10))
        estilo.configure("Titulo.TLabel", font=("Arial", 22, "bold"), foreground="#d53667")
        estilo.configure("Subtitulo.TLabel", font=("Arial", 10), foreground="#80506a")
        estilo.configure("TButton", font=("Arial", 10, "bold"), padding=7)
        estilo.configure("TNotebook", background="#fff5f7", borderwidth=0)

    def _montar_interface(self):
        topo = ttk.Frame(self.raiz, padding=(18, 12, 18, 4))
        topo.pack(fill="x")
        self.banner = tk.Canvas(topo, height=142, bg="#ffe5ef", highlightthickness=0)
        self.banner.pack(fill="x")
        self.banner.bind("<Configure>", self._redesenhar_banner)

        controles = ttk.Frame(self.raiz, padding=(18, 5))
        controles.pack(fill="x")
        ttk.Label(controles, text="Modo:").pack(side="left")
        modos = ttk.Combobox(controles, textvariable=self.dificuldade_var, values=("Fácil", "Médio", "Difícil", "Desafio"), state="readonly", width=9)
        modos.pack(side="left", padx=(4, 10))
        modos.bind("<<ComboboxSelected>>", self._selecionar_dificuldade)
        ttk.Label(controles, text="Pistas iniciais (17–81):").pack(side="left")
        ttk.Spinbox(controles, from_=17, to=81, textvariable=self.pistas_var, width=5).pack(side="left", padx=7)
        ttk.Button(controles, text="✦ Gerar", command=self._gerar).pack(side="left", padx=3)
        ttk.Button(controles, text="★ Resolver", command=self._resolver).pack(side="left", padx=3)
        ttk.Button(controles, text="♡ Dica", command=self._dar_dica).pack(side="left", padx=3)
        ttk.Button(controles, text="↺ Limpar", command=self._limpar).pack(side="left", padx=3)
        ttk.Button(controles, text="✓ Verificar", command=self._verificar).pack(side="left", padx=3)
        ttk.Button(controles, text="Som: ON/OFF", command=self._alternar_som).pack(side="right", padx=3)

        self.area = tk.Frame(self.raiz, bg="#ffe2ec", bd=0, highlightthickness=0)
        self.area.pack(fill="both", expand=True, padx=18, pady=7)
        if "fundo_tabuleiro_suave.png" in self.assets:
            self.board_bg_img = self.assets["fundo_tabuleiro_suave.png"]
            self.area_bg = tk.Label(self.area, image=self.board_bg_img, bd=0, bg="#ffe2ec")
            self.area_bg.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.area_bg.lower()
        self.celulas = []
        for linha in range(9):
            self.area.grid_rowconfigure(linha, weight=1)
            for coluna in range(9):
                self.area.grid_columnconfigure(coluna, weight=1)
                entrada = tk.Entry(self.area, justify="center", font=("Arial", 18, "bold"), width=2, relief="solid", bd=1)
                entrada.grid(row=linha, column=coluna, sticky="nsew", padx=(2 if coluna % 3 else 5, 2), pady=(2 if linha % 3 else 5, 2))
                entrada.bind("<KeyRelease>", lambda evento, l=linha, c=coluna: self._editar(l, c))
                self.celulas.append(entrada)

        rodape = ttk.Frame(self.raiz, padding=(18, 4, 18, 9))
        rodape.pack(fill="x")
        ttk.Label(rodape, textvariable=self.status_var).pack(side="left")
        ttk.Label(rodape, text="Movimentos:").pack(side="right", padx=(14, 3))
        ttk.Label(rodape, textvariable=self.movimentos_var, foreground="#c52f62", font=("Arial", 10, "bold")).pack(side="right")
        ttk.Label(rodape, text="Pistas: rosa • descobertas: lilás • vazio: branco", foreground="#80506a").pack(side="right", padx=12)

        self.progresso = ttk.Progressbar(self.raiz, variable=self.progresso_var, maximum=100, mode="determinate")
        self.progresso.pack(fill="x", padx=18, pady=(0, 5))

        abas = ttk.Notebook(self.raiz)
        abas.pack(fill="x", padx=18, pady=(0, 12))
        explicacao = ttk.Frame(abas, padding=10)
        creditos = ttk.Frame(abas, padding=10)
        abas.add(explicacao, text="Como funciona")
        abas.add(creditos, text="Créditos e assets")
        ttk.Label(explicacao, text="O tabuleiro é um grafo com 81 vértices. Cada célula se conecta às células da mesma linha, coluna e região 3×3. Os números 1–9 são as nove cores. O resolvedor usa backtracking com heurística MRV e apresenta tentativas e tempo.", wraplength=900, justify="left").pack(anchor="w")
        ttk.Label(creditos, text="Assets 2D originais gerados para este projeto: mascote, boneco de neve de algodão-doce, gato preto fofo e fundo pastel. Direção visual própria inspirada em paletas de confeitaria, Hello Kitty e Candy Crush, sem incorporar personagens, logotipos ou imagens oficiais. Sons sintetizados localmente em WAV. Referência conceitual: PDF da atividade e Wikipedia citada no enunciado. Código e integração: Carlos Eduardo Kuronuma / projeto acadêmico.", wraplength=900, justify="left").pack(anchor="w")

    def _redesenhar_banner(self, evento=None):
        self.banner.delete("all")
        largura = max(760, self.banner.winfo_width())
        if "fundo_banner.png" in self.assets:
            self.bg_img = self.assets["fundo_banner.png"]
            self.banner.create_image(0, 0, image=self.bg_img, anchor="nw")
        self.banner.create_text(22, 32, text="SUDOKU SWEET GRAPH LAB", anchor="w", fill="#c52f62", font=("Arial", 22, "bold"))
        self.banner.create_text(24, 63, text="Desafio lógico • coloração de grafos • edição manual", anchor="w", fill="#80506a", font=("Arial", 10))
        if "mascote_sprite.png" in self.assets:
            self.mascote_img = self.assets["mascote_sprite.png"]
            self.mascote_item = self.banner.create_image(largura - 80, 70, image=self.mascote_img, anchor="center")
        if "personagens_sprite.png" in self.assets:
            self.personagens_img = self.assets["personagens_sprite.png"]
            self.personagens_item = self.banner.create_image(largura - 190, 70, image=self.personagens_img, anchor="center")

    def _animar_mascote(self):
        if hasattr(self, "mascote_item"):
            altura = 70 + (4 if self.animacao_frame % 2 else -4)
            largura = max(760, self.banner.winfo_width())
            self.banner.coords(self.mascote_item, largura - 80, altura)
        self.animacao_frame += 1
        if self.animacao_ativa:
            self.raiz.after(420, self._animar_mascote)

    def _animar_confetes(self):
        if hasattr(self, "personagens_item"):
            largura = max(760, self.banner.winfo_width())
            deslocamento = (self.animacao_frame % 6) * 2
            self.banner.coords(self.personagens_item, largura - 190 + deslocamento, 70)
        if self.animacao_ativa:
            self.raiz.after(600, self._animar_confetes)

    def _tocar(self, nome):
        if not self.som_ativo:
            return
        caminho = self.sons.get(nome)
        try:
            if sys.platform.startswith("win"):
                import winsound
                winsound.PlaySound(str(caminho), winsound.SND_FILENAME | winsound.SND_ASYNC)
            elif sys.platform == "darwin":
                subprocess.Popen(["afplay", str(caminho)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif caminho and caminho.exists():
                programa = "aplay" if subprocess.call(["which", "aplay"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) == 0 else None
                if programa:
                    subprocess.Popen([programa, "-q", str(caminho)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    self.raiz.bell()
        except Exception:
            self.raiz.bell()

    def _alternar_som(self):
        self.som_ativo = not self.som_ativo
        self.status_var.set("Efeitos sonoros ativados." if self.som_ativo else "Efeitos sonoros desativados.")

    def _atualizar_visual(self):
        for posicao, entrada in enumerate(self.celulas):
            linha, coluna = divmod(posicao, 9)
            entrada.delete(0, "end")
            valor = self.tabuleiro.grade[linha][coluna]
            if valor:
                entrada.insert(0, str(valor))
            if posicao in self.tabuleiro.pistas:
                entrada.configure(bg="#ffb7d0", fg="#7a1747", state="disabled")
            else:
                entrada.configure(bg="#f5eaff", fg="#55247d", state="normal")

    def _gerar(self):
        try:
            self.tabuleiro.gerar(self.pistas_var.get())
        except ValueError as erro:
            self._tocar("error")
            messagebox.showerror("Quantidade inválida", str(erro))
            return
        self._tocar("click")
        self.movimentos_var.set(0)
        self.progresso_var.set(0)
        self._atualizar_visual()
        self.status_var.set(f"Modo {self.dificuldade_var.get()} • {len(self.tabuleiro.pistas)} pistas. Solução garantida.")

    def _resolver(self):
        if self.tabuleiro.resolver():
            pendentes = []
            for posicao in range(81):
                if posicao not in self.tabuleiro.pistas:
                    linha, coluna = divmod(posicao, 9)
                    pendentes.append((linha, coluna, self.tabuleiro.grade[linha][coluna]))
                    self.tabuleiro.grade[linha][coluna] = 0
            self._atualizar_visual()
            self.status_var.set("Coloração em andamento…")
            self.progresso_var.set(0)
            self._animar_solucao(pendentes, 0)

    def _animar_solucao(self, pendentes, indice):
        """Revela a solução gradualmente para tornar o algoritmo visível."""
        if indice >= len(pendentes):
            self._tocar("success")
            self.status_var.set(f"Resolvido em {self.tabuleiro.tempo_resolucao * 1000:.3f} ms; tentativas: {self.tabuleiro.tentativas}.")
            self.progresso_var.set(100)
            return
        linha, coluna, valor = pendentes[indice]
        self.tabuleiro.grade[linha][coluna] = valor
        self._atualizar_visual()
        self.progresso_var.set((indice + 1) * 100 / len(pendentes))
        self.raiz.after(28, lambda: self._animar_solucao(pendentes, indice + 1))

    def _dar_dica(self):
        """Preenche uma célula vazia usando a solução garantida da geração."""
        for posicao in range(81):
            if posicao not in self.tabuleiro.pistas:
                linha, coluna = divmod(posicao, 9)
                if self.tabuleiro.grade[linha][coluna] == 0:
                    self.tabuleiro.grade[linha][coluna] = self.tabuleiro._solucao_base[linha][coluna]
                    self.movimentos_var.set(self.movimentos_var.get() + 1)
                    self.progresso_var.set(sum(valor != 0 for valor in self.tabuleiro) * 100 / 81)
                    self._atualizar_visual()
                    self._tocar("click")
                    self.status_var.set(f"Dica aplicada na linha {linha + 1}, coluna {coluna + 1}.")
                    return
        self.status_var.set("Não há células vazias para receber uma dica.")

    def _limpar(self):
        for posicao in range(81):
            if posicao not in self.tabuleiro.pistas:
                linha, coluna = divmod(posicao, 9)
                self.tabuleiro.grade[linha][coluna] = 0
        self._tocar("click")
        self.movimentos_var.set(0)
        self.progresso_var.set(len(self.tabuleiro.pistas) * 100 / 81)
        self._atualizar_visual()
        self.status_var.set("Células preenchidas foram limpas; as pistas foram preservadas.")

    def _verificar(self):
        if self.tabuleiro.validar():
            self._tocar("success")
            messagebox.showinfo("Sudoku válido", "O tabuleiro está completo e respeita linhas, colunas e regiões.")
        else:
            self._tocar("error")
            messagebox.showwarning("Ainda não", "O tabuleiro está incompleto ou possui conflito.")

    def _editar(self, linha, coluna):
        entrada = self.celulas[linha * 9 + coluna]
        texto = entrada.get().strip()
        if texto and (not texto.isdigit() or not 1 <= int(texto) <= 9):
            entrada.delete(0, "end")
            self._tocar("error")
            return
        self.tabuleiro.editar(linha, coluna, int(texto) if texto else 0)
        self.movimentos_var.set(self.movimentos_var.get() + 1)
        self.progresso_var.set(sum(valor != 0 for valor in self.tabuleiro) * 100 / 81)
        self._tocar("click")


def criar_app():
    """Cria e retorna a aplicação sem iniciar o loop automaticamente."""
    raiz = tk.Tk()
    return raiz, SudokuGUI(raiz)
