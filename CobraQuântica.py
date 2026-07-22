import pygame  # Importa a biblioteca Pygame para criação de jogos e elementos visuais
import time   # Importa o módulo de tempo para atrasar a execução da tela e mensagens
import random  # Importa o módulo random clássico para coordenadas de fallback
import os      # Importa o módulo de sistema operacional para manipular arquivos e comandos
import sys     # Importa o módulo sys para controle da execução do interpretador Python

# Função auxiliar para tentar ler um token do IBM Quantum previamente salvo
def obter_token():
    try:
        # Tenta abrir o arquivo "token.md" que armazena a chave de API da IBM Quantum
        with open("token.md", "r") as f:
            # Lê o conteúdo, remove espaços laterais, pega a primeira linha e remove possíveis caracteres de escape
            return f.read().strip().splitlines()[0].replace(r"\_", "_").replace("\\", "")
    except:
        return None  # Se o arquivo não existir ou ocorrer algum erro, retorna None

# Função que gera as coordenadas da comida do jogo usando computação quântica (real ou simulada)
def obter_coordenadas_quanticas(mode, token):
    from qiskit import QuantumCircuit  # Importa localmente o módulo de criação de circuito quântico
    qc = QuantumCircuit(10)  # Cria um circuito quântico com 10 qubits (capaz de representar 1024 estados)
    qc.h(range(10))  # Aplica portas Hadamard em todos os 10 qubits para deixá-los em superposição quântica
    qc.measure_all()  # Adiciona medições para todos os qubits
    
    if mode == 0:  # Modo 0 representa execução em Computador Quântico Real da IBM
        from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2  # Importa o serviço runtime do Qiskit
        from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager  # Importa o transpilador
        # Conecta à plataforma IBM Quantum utilizando o token fornecido pelo usuário
        service = QiskitRuntimeService(channel="ibm_quantum_platform", token=token)
        # Escolhe o computador quântico físico real que estiver com a menor fila de espera e ativo
        backend = service.least_busy(simulator=False, operational=True)
        # Otimiza o circuito quântico para a arquitetura de portas físicas desse computador selecionado
        pm = generate_preset_pass_manager(optimization_level=1, backend=backend)
        # Executa o circuito transpilado no backend selecionado com 1024 medições (shots)
        job = SamplerV2(mode=backend).run([pm.run(qc)], shots=1024)
        # Coleta os resultados das 1024 medições convertendo-as em strings binárias (bitstrings)
        bitstrings = job.result()[0].data.meas.get_bitstrings()
    else:  # Qualquer outro modo representa execução no simulador quântico local
        from qiskit.providers.basic_provider import BasicSimulator  # Importa o simulador local do Qiskit
        # Executa o circuito no simulador local com 1024 medições guardando o histórico das saídas
        bitstrings = BasicSimulator().run(qc, shots=1024, memory=True).result().get_memory()
        
    # Converte as bitstrings em coordenadas (x, y) válidas para a tela do jogo da cobrinha
    # Os primeiros 5 bits definem o x (eixo horizontal), e os 5 bits finais definem o y (eixo vertical)
    return [(int(b[:5], 2) % 30 * 20, int(b[5:], 2) % 20 * 20) for b in bitstrings]

# Inicializar o subsistema do Pygame e definir as configurações gerais de tela
pygame.init()  # Inicializa todos os módulos importados do Pygame
largura, altura, tamanho_bloco = 600, 400, 20  # Define as dimensões da janela e o tamanho de cada bloco (20x20 pixels)
tela = pygame.display.set_mode((largura, altura))  # Cria a janela gráfica com as dimensões especificadas
pygame.display.set_caption("Jogo da cobrinha - Aleatoriedade Quântica")  # Define o título da janela gráfica

# Define as cores RGB principais utilizadas no jogo
VERDE, VERMELHO, BRANCO = (0, 255, 0), (255, 0, 0), (255, 255, 255)
clock = pygame.time.Clock()  # Inicializa o relógio para controlar a taxa de quadros (FPS) do jogo
fonte = pygame.font.SysFont(None, 35)  # Define uma fonte padrão para escrita de textos na tela

# Função utilitária para renderizar e desenhar textos na tela gráfica
def desenhar_texto(texto, x, y, cor=BRANCO, tam=30):
    f = pygame.font.SysFont(None, tam)  # Cria um objeto de fonte com o tamanho especificado
    surf = f.render(texto, True, cor)  # Renderiza o texto gerando uma superfície colorida
    tela.blit(surf, (x, y))  # Desenha a superfície de texto nas coordenadas (x, y) da tela

# Função que renderiza o menu inicial do jogo para escolha do gerador
def menu():
    while True:  # Loop contínuo da interface do menu
        tela.fill((15, 23, 42))  # Preenche a tela com um fundo azul slate escuro
        # Desenha os textos do menu na tela nas posições indicadas
        desenhar_texto("COBRINHA QUÂNTICA", largura // 2 - 150, 80, (56, 189, 248), 40)
        desenhar_texto("Escolha o gerador de frutas:", largura // 2 - 120, 140, (148, 163, 184), 22)
        desenhar_texto("Pressione 1: Simulador Quântico (Local)", 80, 200, BRANCO, 26)
        desenhar_texto("Pressione 2: Computador Quântico Real (IBM)", 80, 260, BRANCO, 26)
        pygame.display.update()  # Atualiza a exibição da tela para o usuário
        
        for ev in pygame.event.get():  # Captura os eventos de entrada pendentes
            if ev.type == pygame.QUIT:  # Se o usuário clicar em fechar a janela
                pygame.quit()  # Desinicializa o Pygame
                sys.exit()  # Fecha e encerra o interpretador Python
            if ev.type == pygame.KEYDOWN:  # Se o usuário pressionar alguma tecla
                if ev.key == pygame.K_1: return 1  # Retorna 1 se escolheu Simulador Quântico
                if ev.key == pygame.K_2: return 0  # Retorna 0 se escolheu Computador Quântico Real

# Função que executa o loop de jogo propriamente dito
def jogo(coordenadas, fundo_cor, modo_nome):
    x, y = largura // 2, altura // 2  # Posição inicial da cabeça da cobra no centro da tela
    x_mudanca = y_mudanca = 0  # Velocidades iniciais zeradas (a cobra começa parada)
    cobra = []  # Lista que armazena as coordenadas de cada segmento do corpo da cobra
    comp_cobra = 1  # Comprimento inicial da cobra (1 bloco)
    
    # Define a coordenada inicial da comida. Tenta retirar da lista de coordenadas quânticas, senão gera aleatório clássico.
    comida_x, comida_y = coordenadas.pop(0) if coordenadas else (random.randrange(0, 30) * 20, random.randrange(0, 20) * 20)
    
    while True:  # Loop principal de atualização do jogo
        for ev in pygame.event.get():  # Trata eventos de jogo
            if ev.type == pygame.QUIT:  # Se fechar a janela
                pygame.quit()  # Encerra o pygame
                sys.exit()  # Fecha o programa
            elif ev.type == pygame.KEYDOWN:  # Se pressionar teclas de seta, muda a direção de movimento
                if ev.key == pygame.K_LEFT and x_mudanca == 0:  # Seta esquerda (só muda se não estiver movendo na horizontal)
                    x_mudanca, y_mudanca = -tamanho_bloco, 0
                elif ev.key == pygame.K_RIGHT and x_mudanca == 0:  # Seta direita
                    x_mudanca, y_mudanca = tamanho_bloco, 0
                elif ev.key == pygame.K_UP and y_mudanca == 0:  # Seta para cima
                    x_mudanca, y_mudanca = 0, -tamanho_bloco
                elif ev.key == pygame.K_DOWN and y_mudanca == 0:  # Seta para baixo
                    x_mudanca, y_mudanca = 0, tamanho_bloco

        # Atualiza a posição da cabeça da cobra de acordo com o sentido de movimento
        x += x_mudanca
        y += y_mudanca

        # Verifica colisão com as bordas da tela ou colisão da cabeça com o próprio corpo
        if x >= largura or x < 0 or y >= altura or y < 0 or [x, y] in cobra[:-1]:
            break  # Sai do loop de jogo para finalizar (Game Over)
            
        tela.fill(fundo_cor)  # Pinta a tela com a cor de fundo do modo atual
        # Desenha a comida como um retângulo vermelho na tela
        pygame.draw.rect(tela, VERMELHO, [comida_x, comida_y, tamanho_bloco, tamanho_bloco])
        
        cobra.append([x, y])  # Adiciona a nova posição da cabeça da cobra na lista do corpo
        if len(cobra) > comp_cobra:
            del cobra[0]  # Remove o segmento mais antigo para manter o tamanho correto da cobra
            
        for b in cobra:  # Desenha cada bloco do corpo da cobra na tela
            pygame.draw.rect(tela, VERDE, [b[0], b[1], tamanho_bloco, tamanho_bloco])
            
        # Desenha o painel de texto com os pontos e o modo de execução ativo
        desenhar_texto(f"Pontos: {comp_cobra - 1}", 10, 10, BRANCO, 30)
        desenhar_texto(f"MODO: {modo_nome}", largura - 220, 10, (203, 213, 225), 18)
        pygame.display.update()  # Atualiza os desenhos na tela do jogo

        # Verifica se a cabeça da cobra alcançou a comida
        if x == comida_x and y == comida_y:
            # Obtém a próxima coordenada quântica de comida (ou fallback clássico aleatório se acabarem as coordenadas)
            comida_x, comida_y = coordenadas.pop(0) if coordenadas else (random.randrange(0, 30) * 20, random.randrange(0, 20) * 20)
            comp_cobra += 1  # Incrementa o tamanho da cobra
            
        clock.tick(12)  # Controla a velocidade do jogo fixando em 12 quadros por segundo (FPS)

    # Exibe tela final de Game Over
    tela.fill(fundo_cor)  # Limpa o fundo com a cor do modo atual
    desenhar_texto(f"GAME OVER - PONTOS: {comp_cobra - 1}", largura // 6, altura // 3, VERMELHO, 35)  # Desenha texto final
    pygame.display.update()  # Atualiza a tela
    time.sleep(3)  # Aguarda 3 segundos para leitura do resultado
    pygame.quit()  # Fecha e encerra o pygame

# Desenha a tela gráfica para captura de token do usuário
def desenhar_tela_token(tela, token_input):
    tela.fill((15, 23, 42))  # Preenche o fundo com azul escuro slate
    desenhar_texto("TOKEN IBM QUANTUM REQUERIDO", largura // 2 - 190, 60, (56, 189, 248), 32)
    desenhar_texto("Cole seu token da IBM Quantum abaixo:", largura // 2 - 170, 110, (148, 163, 184), 20)
    
    # Caixa visual para entrada do input
    input_rect = pygame.Rect(50, 160, 500, 50)
    pygame.draw.rect(tela, (30, 41, 59), input_rect, border_radius=8)  # Desenha preenchimento da caixa
    pygame.draw.rect(tela, (56, 189, 248), input_rect, 2, border_radius=8)  # Desenha borda ciano da caixa
    
    # Renderiza o texto do token (mostra apenas os últimos caracteres se o token for muito longo)
    exibicao_token = token_input
    if len(token_input) > 35:
        exibicao_token = "..." + token_input[-35:]
        
    desenhar_texto(exibicao_token, 65, 175, (248, 250, 252), 24)  # Desenha o token digitado na caixa
    
    # Desenha os textos com instruções de comandos na tela
    desenhar_texto("Instruções:", 60, 240, (148, 163, 184), 18)
    desenhar_texto("- Pressione CTRL + V para colar o token da área de transferência", 60, 265, (203, 213, 225), 18)
    desenhar_texto("- Pressione ENTER para confirmar a conexão", 60, 290, (203, 213, 225), 18)
    desenhar_texto("- Pressione ESC para cancelar e ir para o Simulador", 60, 315, (203, 213, 225), 18)
    
    pygame.display.update()  # Renderiza as alterações na tela do token

# Captura o token via loop de eventos e teclado na tela gráfica
def capturar_token_gui(tela, token_padrao=""):
    token_input = token_padrao  # Inicializa o token com o valor do token padrão lido
    clock = pygame.time.Clock()  # Inicializa o relógio interno para taxa de amostragem de teclas
    
    while True:  # Loop de digitação
        desenhar_tela_token(tela, token_input)  # Atualiza os elementos gráficos da tela de inserção
        
        for ev in pygame.event.get():  # Trata eventos de teclado e controle
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:  # Se apertar ESC, cancela e vai pro simulador
                    return ""
                elif ev.key == pygame.K_RETURN:  # Se apertar ENTER, retorna o token atual digitado
                    return token_input.strip()
                elif ev.key == pygame.K_BACKSPACE:  # Se apertar BACKSPACE, apaga o último caractere
                    token_input = token_input[:-1]
                elif ev.key == pygame.K_v and (pygame.key.get_mods() & pygame.KMOD_CTRL):  # Se apertar CTRL + V
                    import tkinter as tk  # Importa tk para pegar dados da área de transferência do sistema operacional
                    try:
                        root = tk.Tk()  # Inicializa raiz invisível do tkinter
                        root.withdraw()  # Oculta a janela secundária do tkinter
                        clipboard = root.clipboard_get()  # Lê a área de transferência do Windows/OS
                        root.destroy()  # Destrói a raiz do tkinter para limpar memória
                        token_input += clipboard.strip()  # Concatena o texto copiado ao token de input
                    except:
                        pass
                else:
                    if ev.unicode and ev.unicode.isprintable():  # Para outros caracteres digitados e imprimíveis
                        token_input += ev.unicode  # Adiciona o caractere ao token digitado
        clock.tick(30)  # Sincroniza em até 30 iterações por segundo

# Ponto de entrada de execução principal do código
if __name__ == "__main__":
    opcao = menu()  # Executa o menu inicial e guarda a opção escolhida pelo usuário
    fundo_cor = (30, 41, 59)  # Define a cor de fundo padrão (azul escuro slate)
    modo_nome = "SIMULADOR"  # Nome padrão do modo de execução
    coordenadas = []  # Lista onde serão guardadas as coordenadas quânticas
    
    if opcao == 0:  # Se a opção escolhida foi Computador Quântico Real da IBM
        token = capturar_token_gui(tela, obter_token() or "")  # Executa a GUI para ler o token
        while True:
            if not token:  # Se o usuário cancelar ou deixar o token vazio
                opcao = 1  # Força a execução para o simulador local
                break
                
            tela.fill((15, 23, 42))  # Desenha fundo azul slate
            desenhar_texto("CONECTANDO AO IBM QUANTUM...", 120, altura // 2 - 20, BRANCO, 22)  # Desenha tela de espera
            pygame.display.update()  # Atualiza tela
            
            try:
                # Tenta conectar e buscar as coordenadas quânticas do computador físico real
                coordenadas = obter_coordenadas_quanticas(0, token)
                fundo_cor = (76, 29, 149)  # Se conectar com sucesso, altera fundo para roxo escuro
                modo_nome = "HARDWARE REAL"  # Atualiza o identificador do modo de execução
                break  # Sai do loop de conexão com sucesso
            except Exception as e:  # Se ocorrer falha na conexão ou o token for inválido
                print(f"\n[ERRO] Falha ao conectar: {e}")  # Exibe erro no console do terminal
                tela.fill((15, 23, 42))  # Limpa fundo da tela do jogo
                desenhar_texto("CONEXÃO FALHOU / TOKEN INVÁLIDO!", 120, altura // 2 - 20, VERMELHO, 22)  # Mensagem na GUI
                pygame.display.update()  # Atualiza a janela gráfica
                time.sleep(2)  # Exibe por 2 segundos antes de tentar novamente
                token = capturar_token_gui(tela)  # Reabre a caixa de entrada para digitar um token correto
            
    if opcao == 1:  # Se a opção escolhida foi o Simulador Quântico Local
        tela.fill((15, 23, 42))  # Desenha fundo azul slate
        desenhar_texto("INICIANDO SIMULADOR...", 150, altura // 2 - 20, BRANCO, 22)  # Desenha tela de carregamento do simulador
        pygame.display.update()  # Atualiza tela
        try:
            # Tenta gerar as coordenadas no simulador local básico
            coordenadas = obter_coordenadas_quanticas(1, None)
        except Exception as e:  # Se ocorrer erro incomum na simulação local
            print(f"Erro no simulador: {e}")  # Exibe no terminal
            modo_nome = "CLÁSSICO (SEM QUANTICA)"  # Configura modo de fallback puramente clássico
            
    jogo(coordenadas, fundo_cor, modo_nome)  # Inicia a execução do jogo com as configurações obtidas