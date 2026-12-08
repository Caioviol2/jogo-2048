"""
Módulo de interface do jogo 2048: tudo que aparece na tela ou é digitado.
"""
import os  # pra limpar a tela
import argparse  # argumentos de console
from sys import platform  # descobre se é Windows ou Linux/Mac
import mecanica
import arquivos

if platform == 'win32':  # igual ao getch_teste da aula
    from msvcrt import getch  # lê uma tecla sem precisar de Enter
else:
    from getch import getch  # no Linux/Mac precisa de: pip install getch

DIRECOES = {'w': 'cima', 'a': 'esquerda', 's': 'baixo', 'd': 'direita'}  # tecla -> direção da mecânica
REGRAS = ['Use W (cima), A (esquerda), S (baixo) e D (direita).',
          'Duas peças iguais que se encontram viram uma só, com o dobro do valor.',
          'Cada soma vale pontos: o valor da peça que nasceu dela.',
          'A cada jogada nasce uma peça nova: 2 (90%) ou 4 (10%).',
          'Vitória: formar a peça 2048. Depois disso dá pra continuar jogando.',
          'Fim de jogo: tabuleiro cheio e sem nenhuma soma possível.',
          'Aperte P durante o jogo para abrir o pause.']
CREDITOS = ['Autor: Caio',
            'Disciplina: Algoritmos Computacionais - Versão 1.0',
            'Futuras features: interface gráfica (tkinter), desfazer jogada e ranking.']


def ler_argumentos():  # primeira coisa que a main chama (item 3.3.1)
    parser = argparse.ArgumentParser(description='Jogo 2048 no console.')
    parser.add_argument('--novo', action='store_true', help='começa um jogo novo direto')  # item 3.3.1.1
    parser.add_argument('--carregar', default='', help='nome do save (sem .save) para abrir direto')  # item 3.3.1.2
    parser.add_argument('--autosave', default='autosave', help='nome do arquivo de autosave (sem .save)')  # itens 3.3.1.3 e 3.3.1.4
    return parser.parse_args()


# ---------------- funções básicas de tela e teclado ----------------

def limpa_tela():  # igual ao getch_teste da aula
    if platform == 'win32':
        os.system('cls')
    else:
        os.system('clear')


def ler_tecla():  # lê uma tecla e devolve em minúscula
    codigo = ord(getch())  # ord como no getch_teste: funciona no Windows e no Linux
    if codigo == 0 or codigo == 224:  # no Windows as setas mandam 2 códigos (224 e depois uma letra)
        getch()  # descarta o segundo código, senão a seta pra baixo viraria a letra 'p' (pause)
        return '\x00'  # tecla "nenhuma": não está em nenhuma lista de teclas válidas
    return chr(codigo).lower()


def ler_opcao(validas):  # espera até apertar uma tecla que esteja em 'validas'
    tecla = ler_tecla()
    while tecla not in validas:
        tecla = ler_tecla()
    return tecla


def esperar_tecla():
    print('\n  Pressione qualquer tecla para continuar...')
    ler_tecla()


def perguntar_sim_nao(pergunta):  # True se apertar s, False se apertar n
    print('  ' + pergunta + ' (s/n)')
    return ler_opcao('sn') == 's'


def nome_valido(nome):  # 1 a 20 caracteres, só letras, números, espaço ou _ (pra não quebrar o save)
    return len(nome) > 0 and len(nome) <= 20 and nome.replace('_', '').replace(' ', '').isalnum()


def cabecalho(titulo):  # limpa a tela e mostra o título
    limpa_tela()
    print('\n  === 2048 ===  ' + titulo + '\n')


def menu(titulo, opcoes):  # serve pra todos os menus: mostra as opções numeradas e devolve a tecla escolhida
    cabecalho(titulo)
    for i in range(len(opcoes)):
        print(f'  {i + 1} - {opcoes[i]}')
    return ler_opcao('123456789'[:len(opcoes)])  # só aceita os números que existem no menu


def mostrar_texto(titulo, linhas):  # tela só de texto (regras, créditos, histórico, erro)
    cabecalho(titulo)
    for linha in linhas:
        print('  ' + linha)
    esperar_tecla()


# ---------------- partida ----------------

def mostrar_jogo(estado, mensagem):  # placar + tabuleiro + mensagem embaixo
    cabecalho('')
    print(f'  Jogador: {estado["jogador"]}   Meta: {estado["meta"]}')
    print(f'  Pontos: {estado["pontuacao"]}   Melhor: {estado["melhor_pontuacao"]}\n')
    borda = '  ' + '+------' * mecanica.TAMANHO + '+'  # linha de cima/baixo de cada linha do tabuleiro
    for linha in estado['tabuleiro']:
        print(borda)
        texto = '  |'
        for valor in linha:
            if valor == 0:
                texto += '      |'  # casa vazia
            else:
                texto += str(valor).center(6) + '|'  # número no meio de 6 espaços
        print(texto)
    print(borda)
    print('\n  W/A/S/D: mover   P: pause')
    print('  ' + mensagem)


def pedir_nome():  # pergunta até vir um nome válido
    nome = input('  Digite seu nome: ').strip()  # strip tira os espaços das pontas
    while not nome_valido(nome):
        print('  Nome inválido: até 20 letras, números, espaço ou _')
        nome = input('  Digite seu nome: ').strip()
    return nome


def novo_jogo(estado):  # todo jogo novo pede o nome e mostra o melhor score (item 4.1.2)
    cabecalho('NOVO JOGO')
    estado['jogador'] = pedir_nome()
    estado['melhor_pontuacao'] = arquivos.melhor_score(estado['jogador'])  # 0 se nunca jogou
    print(f'\n  Olá, {estado["jogador"]}! Seu melhor score: {estado["melhor_pontuacao"]}')
    mecanica.iniciar_partida(estado)
    esperar_tecla()


def fim_de_jogo(estado):  # grava no histórico e pergunta se quer jogar de novo
    if estado['venceu']:  # chegou na meta em algum momento
        resultado = 'vitoria'
    else:
        resultado = 'derrota'
    arquivos.registrar_historico(estado, resultado)  # item 3.4.5
    mostrar_jogo(estado, f'Fim de jogo! Resultado: {resultado}.')
    if perguntar_sim_nao('Jogar novamente?'):
        return 'novo'
    return 'menu'


def jogar(estado):  # loop da partida; devolve 'novo', 'menu' ou 'sair'
    mensagem = ''
    while mecanica.ha_movimentos(estado['tabuleiro']):  # roda enquanto ainda der pra mexer
        mostrar_jogo(estado, mensagem)
        mensagem = ''
        tecla = ler_tecla()
        if tecla == 'p':
            acao = menu_pause(estado)
            if acao != 'continuar':  # 'novo', 'menu' e 'sair' saem da partida
                return acao
        elif tecla not in DIRECOES:
            mensagem = 'Tecla inválida. Use W, A, S, D ou P.'
        elif not mecanica.mover(estado, DIRECOES[tecla]):  # o mover já soma os pontos e cria a peça nova
            mensagem = 'Esse movimento não muda nada.'
        else:  # a jogada valeu
            venceu_agora = mecanica.atingiu_meta(estado)
            if venceu_agora:
                estado['venceu'] = True  # marca pra não perguntar de novo
            arquivos.salvar_estado(estado, estado['arquivo_autosave'])  # autosave depois de cada jogada (item 3.4.2)
            if venceu_agora:
                mostrar_jogo(estado, f'Parabéns! Você chegou a {estado["meta"]}!')
                if not perguntar_sim_nao('Continuar jogando?'):
                    return fim_de_jogo(estado)
    return fim_de_jogo(estado)  # saiu do while: não tem mais movimento


def partidas(estado):  # joga partidas seguidas até voltar ao menu ou sair
    acao = jogar(estado)
    while acao == 'novo':  # 'novo' vem do fim de jogo ou do pause
        novo_jogo(estado)
        acao = jogar(estado)
    return acao  # 'menu' ou 'sair'


# ---------------- menus ----------------

def menu_pause(estado):  # item 3.3.3; devolve 'novo', 'continuar', 'menu' ou 'sair'
    while True:
        opcao = menu('PAUSE', ['Iniciar novo jogo', 'Carregar partida', 'Salvar partida',
                               'Voltar para o jogo', 'Voltar ao menu principal', 'Sair do jogo'])
        if opcao == '1':
            return 'novo'
        elif opcao == '2':
            if menu_carregar(estado):
                return 'continuar'  # volta pro jogo, agora com a partida carregada
        elif opcao == '3':
            menu_salvar(estado)  # salva e continua no pause
        elif opcao == '4':
            return 'continuar'
        elif opcao == '5':
            return 'menu'
        else:
            return 'sair'


def mostrar_saves():  # lista os saves numerados (item 3.3.4a)
    saves = arquivos.listar_saves()
    if len(saves) == 0:
        print('  Nenhum save ainda.')
    for i in range(len(saves)):
        print(f'  {i + 1} - {saves[i]}')
    print()
    return saves


def menu_carregar(estado):  # item 3.3.4; True se carregou
    while True:
        cabecalho('CARREGAR JOGO')
        saves = mostrar_saves()
        texto = input('  Número do save (0 para voltar): ').strip()
        if texto == '0':  # item 3.3.4c
            return False
        if texto.isdigit() and int(texto) >= 1 and int(texto) <= len(saves):
            if arquivos.carregar_estado(estado, saves[int(texto) - 1]):
                return True
            print('  Esse arquivo está com problema, não deu pra carregar.')
        else:
            print('  Opção inválida.')
        esperar_tecla()


def menu_salvar(estado):  # item 3.3.4
    while True:
        cabecalho('SALVAR JOGO')
        mostrar_saves()
        nome = input('  Nome do save, sem extensão (0 para voltar): ').strip()  # item 3.3.4b
        if nome == '0':  # item 3.3.4c
            return
        if not nome_valido(nome):
            print('  Nome inválido: até 20 letras, números, espaço ou _')
            esperar_tecla()
        else:
            confirmou = True
            if arquivos.existe_save(nome):  # já existe: avisa e pede confirmação
                print(f'  O save "{nome}" já existe e será SOBRESCRITO.')
                confirmou = perguntar_sim_nao('Confirma?')
            if confirmou:
                arquivos.salvar_estado(estado, nome)
                print(f'  Jogo salvo como "{nome}".')
                esperar_tecla()
                return


def menu_configuracoes(estado):  # a configuração do jogo é o arquivo de autosave (também dá com --autosave)
    cabecalho('CONFIGURAÇÕES')
    print(f'  Autosave atual: {estado["arquivo_autosave"]}.save\n')
    nome = input('  Novo nome do autosave, sem extensão (0 para voltar): ').strip()
    if nome == '0':
        return
    if nome_valido(nome):
        estado['arquivo_autosave'] = nome
    else:
        print('  Nome inválido: até 20 letras, números, espaço ou _')
        esperar_tecla()


def tela_historico():  # tela com as partidas que já terminaram
    linhas = ['Jogador              Pontos  Maior  Resultado']
    for p in arquivos.ler_historico():
        linhas.append(f'{p[0]:<21}{p[1]:<8}{p[2]:<7}{p[3]}')  # :<21 alinha à esquerda em 21 espaços
    if len(linhas) == 1:  # só tem o cabeçalho
        linhas = ['Nenhuma partida terminada ainda.']
    mostrar_texto('HISTÓRICO', linhas)


def menu_principal(estado):  # item 3.3.2
    while True:
        opcao = menu('MENU PRINCIPAL', ['Iniciar jogo', 'Carregar jogo', 'Histórico de partidas',
                                        'Configurações', 'Ver regras', 'Créditos', 'Sair'])
        acao = ''
        if opcao == '1':
            novo_jogo(estado)
            acao = partidas(estado)
        elif opcao == '2':
            if menu_carregar(estado):
                acao = partidas(estado)
        elif opcao == '3':
            tela_historico()
        elif opcao == '4':
            menu_configuracoes(estado)
        elif opcao == '5':
            mostrar_texto('REGRAS', REGRAS)
        elif opcao == '6':
            mostrar_texto('CRÉDITOS', CREDITOS)
        if opcao == '7' or acao == 'sair':  # escolheu sair aqui ou pelo pause
            return


def iniciar(estado, args):  # decide por onde o jogo começa
    if nome_valido(args.autosave):
        estado['arquivo_autosave'] = args.autosave
    acao = 'menu'
    if args.carregar != '':  # --carregar: abre o save direto, sem menu
        if arquivos.carregar_estado(estado, args.carregar):
            acao = partidas(estado)
        else:
            mostrar_texto('ERRO', [f'Não deu pra carregar "{args.carregar}".'])
    elif args.novo:  # --novo: começa um jogo direto, sem menu
        novo_jogo(estado)
        acao = partidas(estado)
    if acao != 'sair':
        menu_principal(estado)
    limpa_tela()
    print('\n  Até a próxima!\n')
