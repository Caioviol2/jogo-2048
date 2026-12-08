"""
Arquivo principal do jogo 2048. É o único que deve ser executado:
    python jogo_2048.py          (abre o menu)
    python jogo_2048.py --help   (mostra os argumentos de console)
"""
import interface
import mecanica


def main():
    args = interface.ler_argumentos()  # o argparse é o primeiro comando executado (item 3.3.1)
    estado = mecanica.criar_estado()  # o dicionário único do jogo
    interface.iniciar(estado, args)


main()
