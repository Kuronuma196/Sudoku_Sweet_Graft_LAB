# Relatório — Sudoku como coloração de grafos

## Requisitos atendidos

O produto permite escolher de 17 a 81 pistas, gerar aleatoriamente um tabuleiro válido, resolver as células vazias, distinguir visualmente pistas e valores encontrados, medir o tempo do algoritmo, gerar novas simulações, editar manualmente e verificar a solução.

## Modelagem matemática

O Sudoku é representado por um grafo com 81 vértices, um para cada célula. Dois vértices são adjacentes quando pertencem à mesma linha, coluna ou subgrade 3×3. Os valores de 1 a 9 são as nove cores disponíveis. Uma solução é uma coloração própria: vértices adjacentes não podem possuir a mesma cor.

## Algoritmo

Primeiro é construída uma grade completa válida por retrocesso. Em seguida, algumas células são apagadas aleatoriamente, mantendo as demais como pistas; por isso o tabuleiro gerado sempre possui pelo menos uma solução. Para resolver, o programa usa backtracking com a heurística MRV (Minimum Remaining Values): seleciona a célula vazia com menor quantidade de candidatos, testa as cores de 1 a 9 e retrocede quando uma restrição é violada. O número de tentativas e o tempo em milissegundos são apresentados na interface.

## Interface e créditos

A interface usa Tkinter, é redimensionável e possui painel de explicação e créditos. A identidade visual é própria, com cores pastel, laços e doces apenas como referências estilísticas gerais a Hello Kitty e Candy Crush. O cabeçalho utiliza a mascote principal, um boneco de neve de algodão-doce e um gato preto fofo, todos em assets originais do projeto. Não foram incluídos personagens, imagens, logotipos ou arquivos oficiais de terceiros. A referência conceitual do Sudoku é o PDF da atividade, que cita a Wikipedia. Código e arte visual original do projeto: Carlos Eduardo Kuronuma, para fins acadêmicos.

## Melhorias visuais da versão 2

A interface recebeu assets 2D originais em PNG, mascote e personagens com animação de posição usando `after`, fundo pastel atrás do cabeçalho e do tabuleiro, além de três efeitos sonoros WAV sintetizados localmente para clique, sucesso e erro. O carregamento das imagens usa `tk.PhotoImage`, sem dependência de Pillow no runtime, e os créditos aparecem na aba própria da aplicação.

## Melhorias de experiência

A terceira versão adiciona quatro modos de dificuldade, barra de progresso de preenchimento, contador de movimentos, dicas que respeitam a solução garantida e resolução animada célula a célula. A animação torna visível a etapa de coloração sem sacrificar a solução determinística do backend.
