"""
Módulo de arquivos do jogo 2048: saves (.save), autosave e histórico.
Só usa o que vimos na aula de arquivos: open (modos 'r', 'w' e 'a'), read, write e close.
Nada de with, try, json ou pickle (proibidos no trabalho).
"""
import mecanica  # pra usar o TAMANHO e a maior_peca

PASTA = 'saves'  # todos os saves ficam aqui (item 3.4.1); a pasta já vai pronta no zip
LISTA = PASTA + '/lista.txt'  # nomes dos saves que existem, um por linha (é como o jogo sabe quais saves tem)
HISTORICO = 'historico.txt'  # uma linha por partida que terminou (item 3.4.5)


def ler_texto(caminho):  # lê o arquivo inteiro; se ele não existir, cria vazio antes
    arquivo = open(caminho, 'a', encoding='utf-8')  # o modo 'a' cria o arquivo se não existir e não apaga nada
    arquivo.close()
    arquivo = open(caminho, 'r', encoding='utf-8')  # agora dá pra ler sem o erro FileNotFoundError da aula
    texto = arquivo.read()
    arquivo.close()
    return texto


def caminho_save(nome):  # 'jogo1' vira 'saves/jogo1.save'
    return PASTA + '/' + nome + '.save'


def listar_saves():  # nomes dos saves, lidos da lista.txt
    nomes = []
    for linha in ler_texto(LISTA).split('\n'):
        if linha != '':  # pula a linha vazia do final
            nomes.append(linha)
    nomes.sort()  # ordem alfabética
    return nomes


def existe_save(nome):  # True se o nome está na lista de saves
    return nome in listar_saves()


def salvar_estado(estado, nome):  # grava uma linha 'chave=valor' por informação no saves/nome.save
    pecas = ''  # o tabuleiro vira os 16 números em sequência, separados por vírgula
    for linha in estado['tabuleiro']:
        for valor in linha:
            pecas += str(valor) + ','
    arquivo = open(caminho_save(nome), 'w', encoding='utf-8')  # 'w' apaga o que tinha e escreve de novo
    arquivo.write('jogador=' + estado['jogador'] + '\n')
    arquivo.write('pontuacao=' + str(estado['pontuacao']) + '\n')  # str porque o write só aceita String
    arquivo.write('melhor_pontuacao=' + str(estado['melhor_pontuacao']) + '\n')
    arquivo.write('venceu=' + str(estado['venceu']) + '\n')
    arquivo.write('tabuleiro=' + pecas[:-1] + '\n')  # [:-1] tira a última vírgula
    arquivo.close()  # sem with, então precisa fechar na mão (a escrita só é salva depois do close)
    if not existe_save(nome):  # save novo: anota o nome no fim da lista
        lista = open(LISTA, 'a', encoding='utf-8')
        lista.write(nome + '\n')
        lista.close()


def carregar_estado(estado, nome):  # True se carregou; False se o save não existe ou está com problema
    if not existe_save(nome):  # só abre saves que estão na lista
        return False
    texto = ler_texto(caminho_save(nome))

    dados = {}  # dicionário temporário: chave -> texto lido do arquivo
    for linha in texto.split('\n'):
        partes = linha.split('=')
        if len(partes) == 2:  # só aceita linhas no formato chave=valor
            dados[partes[0]] = partes[1]

    # confere tudo ANTES de mexer no jogo, já que não dá pra usar try
    for chave in ['jogador', 'pontuacao', 'melhor_pontuacao', 'venceu', 'tabuleiro']:
        if chave not in dados:
            return False
    if not dados['pontuacao'].isdigit() or not dados['melhor_pontuacao'].isdigit():
        return False
    numeros = []
    for peca in dados['tabuleiro'].split(','):
        if not peca.isdigit():  # isdigit evita erro no int() com texto estranho
            return False
        numeros.append(int(peca))
    if len(numeros) != mecanica.TAMANHO * mecanica.TAMANHO:  # tem que ter os 16 números
        return False

    # deu tudo certo: agora sim passa para o dicionário do jogo
    estado['jogador'] = dados['jogador']
    estado['pontuacao'] = int(dados['pontuacao'])
    estado['melhor_pontuacao'] = int(dados['melhor_pontuacao'])
    estado['venceu'] = dados['venceu'] == 'True'  # a comparação já vira True ou False
    estado['tabuleiro'] = []
    for i in range(0, len(numeros), mecanica.TAMANHO):  # anda de 4 em 4
        estado['tabuleiro'].append(numeros[i:i + mecanica.TAMANHO])  # fatiamento: cada 4 números viram uma linha
    return True


def registrar_historico(estado, resultado):  # escreve a partida que terminou: jogador;pontos;maior peça;resultado
    maior = mecanica.maior_peca(estado['tabuleiro'])
    arquivo = open(HISTORICO, 'a', encoding='utf-8')  # 'a' escreve no final sem apagar o que já tinha
    arquivo.write(estado['jogador'] + ';' + str(estado['pontuacao']) + ';' + str(maior) + ';' + resultado + '\n')
    arquivo.close()


def ler_historico():  # devolve a lista de partidas; cada uma é [jogador, pontos, maior, resultado]
    partidas = []
    for linha in ler_texto(HISTORICO).split('\n'):
        campos = linha.split(';')
        if len(campos) == 4 and campos[1].isdigit():  # ignora linha vazia ou quebrada
            partidas.append(campos)
    return partidas


def melhor_score(nome):  # maior pontuação do jogador no histórico (0 se nunca jogou, item 4.1.2)
    melhor = 0
    for partida in ler_historico():
        if partida[0].lower() == nome.lower() and int(partida[1]) > melhor:  # mesmo jogador, ignorando maiúsculas
            melhor = int(partida[1])
    return melhor
