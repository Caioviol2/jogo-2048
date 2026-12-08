# 2048 no terminal

![Python](https://img.shields.io/badge/python-3.8%2B-blue)

Versão do clássico jogo de números 2048 feita em Python puro, jogada direto no terminal.
Trabalho integrador da disciplina de Algoritmos Computacionais.

<!-- Dica: grave um GIF do jogo rodando (ex.: com o asciinema ou o ScreenToGif) e coloque aqui:
![Jogo rodando](docs/demo.gif) -->

## Funcionalidades

- Tabuleiro 4x4 com movimentos por W, A, S, D
- Pontuação e recorde por jogador, lidos do histórico de partidas
- Salvar e carregar partidas, com autosave a cada jogada
- Histórico de todas as partidas terminadas
- Menu principal, menu de pause, regras e créditos
- Argumentos de linha de comando (`--novo`, `--carregar`, `--autosave`)
- Funciona no Windows, Linux e macOS

## Como jogar

Requer Python 3.8 ou mais recente.

```bash
git clone https://github.com/Caioviol2/jogo-2048.git
cd jogo-2048
pip install getch   # só no Linux/macOS; no Windows não precisa
python jogo_2048.py
```

Opções de linha de comando:

```bash
python jogo_2048.py --novo                # começa um jogo direto, sem menu
python jogo_2048.py --carregar jogo1      # abre o save "jogo1"
python jogo_2048.py --autosave meu_auto   # muda o nome do arquivo de autosave
python jogo_2048.py --help
```

**Regras:** peças iguais que se encontram viram uma só, com o dobro do valor. Cada jogada faz nascer uma peça nova (2 com 90% de chance, 4 com 10%). Você vence ao formar a peça 2048 e pode continuar jogando. O jogo acaba quando o tabuleiro está cheio e não há mais somas possíveis.

## Estrutura do projeto

```
jogo-2048/
├── jogo_2048.py      # ponto de entrada: lê os argumentos e inicia o jogo
├── mecanica.py       # regras do jogo (sem print nem input)
├── interface.py      # telas, menus e leitura do teclado
├── arquivos.py       # saves, autosave e histórico em arquivos de texto
└── saves/            # partidas salvas (lista.txt + arquivos .save)
```

A lógica fica separada da interface: `mecanica.py` não sabe nada de tela, o que facilita trocar a interface no futuro.

Um detalhe da implementação: em vez de escrever um movimento para cada direção, o jogo só sabe deslizar para a esquerda. Para as outras direções ele inverte e/ou transpõe o tabuleiro, desliza para a esquerda e desfaz a transformação.

## Sobre a disciplina

Este jogo foi o trabalho integrador da disciplina de **Algoritmos Computacionais**, que junta num projeto só o que foi visto ao longo do semestre: variáveis, condicionais, laços, listas e matrizes, funções, leitura e escrita de arquivos texto e divisão do código em módulos.

## Restrições do trabalho

O projeto seguiu as regras da disciplina: só recursos vistos em aula, sem `with`, `try`, `json` ou `pickle`. Por isso, por exemplo, os saves são validados linha a linha antes de serem carregados, em vez de tratar exceções.

## Próximos passos

- Interface gráfica com tkinter
- Desfazer jogada
- Ranking entre jogadores

## Autor

Caio Viol. [GitHub](https://github.com/Caioviol2)
