"""
Módulo de mecânica do jogo 2048.
Só a lógica do jogo: nada de print nem input aqui.
"""
import random  # pra sortear onde nasce a peça nova e se ela é 2 ou 4

TAMANHO = 4  # padrão do jogo mesmo (4x4)


def criar_matriz():  # tamanho x tamanho usando 0, criando cada linha como uma lista nova
    matriz = []  # loop pra criar uma linha nova, sendo uma lista de 0
    for i in range(TAMANHO):
        linha = [0] * TAMANHO  # se fizesse [[0] * 4] * 4 as 4 linhas seriam a MESMA lista
        matriz.append(linha)
    return matriz


def criar_estado():  # dicionário único do jogo (regra 2.1.5)
    estado = {
        'tabuleiro': criar_matriz(),
        'pontuacao': 0,
        'melhor_pontuacao': 0,  # recorde do jogador, vem do histórico
        'jogador': '',  # começa vazio; o nome é pedido em todo jogo novo
        'meta': 2048,  # meta fixa do jogo original
        'venceu': False,  # vira True ao chegar no 2048; dá pra continuar até não ter mais movimento
        'arquivo_autosave': 'autosave'  # nome do save automático (muda com --autosave ou nas configurações)
    }
    return estado


def deslizar_linha(linha):  # recebe uma linha (lista de 4 números); na prática é o deslizar para a esquerda
    compacta = []  # 1- compactar os valores da linha que sejam diferentes de zero: [2, 0, 2, 8] -> [2, 2, 8]
    for valor in linha:
        if valor != 0:
            compacta.append(valor)  # aqui gera um problema: sem os zeros a linha fica com menos de 4 casas, por isso são 3 etapas

    fundida = []  # 2- somar os vizinhos idênticos
    pontos = 0  # esquema de pontuação por linha
    i = 0
    while i < len(compacta):  # len é da aula de strings: dá o tamanho da lista
        if i + 1 < len(compacta) and compacta[i] == compacta[i + 1]:  # existe vizinho e ele é igual?
            nova_peca = compacta[i] * 2  # como só números idênticos se somam, é o dobro
            fundida.append(nova_peca)
            pontos += nova_peca  # professor comentou que esse era o modo que a pontuação era feita
            i += 2  # pula 2: se andasse só 1, a peça que acabou de nascer da soma ia somar de novo com a próxima
        else:  # não há vizinho igual
            fundida.append(compacta[i])  # copia a peça como está, sem somar nem nada
            i += 1

    zeros = len(linha) - len(fundida)  # 3- completar com zeros até voltar a ter 4 casas
    nova_linha = fundida + [0] * zeros  # resolvendo o problema que criei na compacta, sempre na direção vazia
    return nova_linha, pontos


def inverter(tabuleiro):  # pra não ter que escrever um deslizar_linha pra cada direção:
                          # inverte o tabuleiro, desliza pra esquerda e desinverte
    invertido = []
    for linha in tabuleiro:
        invertido.append(linha[::-1])  # fatiamento com passo -1 lê a linha de trás pra frente
    # [2, 0, 0, 4] vira [4, 0, 0, 2]
    return invertido  # no mover ele é reinvertido


def transpor(tabuleiro):  # troca linhas por colunas, pra cima/baixo virarem esquerda/direita
    n = len(tabuleiro)
    transposto = []
    for i in range(n):  # i = 0 1 2 3
        nova_linha = []
        for j in range(n):  # j percorre as linhas do tabuleiro original
            nova_linha.append(tabuleiro[j][i])  # pega a coluna i, de cima para baixo
        transposto.append(nova_linha)  # a coluna i virou a linha i
    return transposto  # mesma coisa: no mover ele é transposto de volta


def mover_esquerda(tabuleiro):  # aplica a função deslizar_linha em todas as linhas do tabuleiro
    novo = []
    pontos = 0
    for linha in tabuleiro:  # percorre cada linha
        nova_linha, pontos_linha = deslizar_linha(linha)
        novo.append(nova_linha)
        pontos += pontos_linha
    return novo, pontos


def mover(estado, direcao):  # aqui junta tudo que foi arrumado entre os transpostos e invertidos
    tabuleiro = estado['tabuleiro']  # pega o tabuleiro atual do dicionário

    if direcao == 'esquerda':  # acaba sendo o mais simples por conta dos zeros sempre caírem à direita
        novo, pontos = mover_esquerda(tabuleiro)
    elif direcao == 'direita':
        novo, pontos = mover_esquerda(inverter(tabuleiro))
        novo = inverter(novo)  # inverte o invertido tratado
    elif direcao == 'cima':
        novo, pontos = mover_esquerda(transpor(tabuleiro))  # aquele processo das colunas agirem na função igual linha
        novo = transpor(novo)
    else:  # baixo: junta os dois truques
        novo, pontos = mover_esquerda(inverter(transpor(tabuleiro)))
        novo = transpor(inverter(novo))  # desfaz na ordem contrária

    if novo == tabuleiro:  # pode ser que os blocos já não se somem nem tenham espaço vazio na direção
        return False

    estado['tabuleiro'] = novo  # grava o tabuleiro novo no dicionário
    estado['pontuacao'] += pontos  # soma os pontos ganhos à pontuação
    if estado['pontuacao'] > estado['melhor_pontuacao']:  # passou o recorde?
        estado['melhor_pontuacao'] = estado['pontuacao']
    adicionar_peca(estado)  # toda jogada que mexe no tabuleiro faz nascer uma peça nova
    return True  # avisa que o tabuleiro mudou


def casas_vazias(tabuleiro):  # lista as posições (linha, coluna) que estão com 0
    vazias = []
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if tabuleiro[i][j] == 0:
                vazias.append((i, j))  # guarda a posição como tupla
    return vazias


def adicionar_peca(estado):  # nasce uma peça numa casa vazia sorteada
    vazias = casas_vazias(estado['tabuleiro'])
    if len(vazias) == 0:  # tabuleiro cheio, não tem onde colocar
        return
    i, j = vazias[random.randint(0, len(vazias) - 1)]  # sorteia uma das casas vazias e desempacota a tupla
    if random.randint(1, 10) == 10:  # 1 chance em 10 de ser 4, igual ao jogo original
        estado['tabuleiro'][i][j] = 4
    else:  # nas outras 9 vezes nasce um 2
        estado['tabuleiro'][i][j] = 2


def maior_peca(tabuleiro):  # maior valor do tabuleiro (usado na vitória e no histórico)
    maior = 0
    for linha in tabuleiro:
        for valor in linha:
            if valor > maior:
                maior = valor
    return maior


def ha_movimentos(tabuleiro):  # o jogo só acaba quando isso der False
    if len(casas_vazias(tabuleiro)) > 0:  # tendo casa vazia, sempre dá pra mexer
        return True
    # cheio: procura um par igual lado a lado. Só precisa olhar direita e baixo,
    # porque esquerda e cima já são cobertos quando a casa vizinha é analisada
    for i in range(TAMANHO):
        for j in range(TAMANHO):
            if j + 1 < TAMANHO and tabuleiro[i][j] == tabuleiro[i][j + 1]:  # vizinho da direita igual
                return True
            if i + 1 < TAMANHO and tabuleiro[i][j] == tabuleiro[i + 1][j]:  # vizinho de baixo igual
                return True
    return False  # cheio e sem par nenhum: fim de jogo


def atingiu_meta(estado):  # True só na PRIMEIRA vez que chega na meta
    if estado['venceu']:  # já venceu antes, então não avisa de novo
        return False
    return maior_peca(estado['tabuleiro']) >= estado['meta']


def iniciar_partida(estado):  # zera a partida, mas mantém jogador, recorde e meta
    estado['tabuleiro'] = criar_matriz()
    estado['pontuacao'] = 0
    estado['venceu'] = False
    adicionar_peca(estado)  # o jogo começa com 2 peças
    adicionar_peca(estado)
