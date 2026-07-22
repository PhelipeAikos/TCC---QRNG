import webbrowser  # Importa o módulo para abrir o navegador padrão do sistema
import os  # Importa o módulo para lidar com operações do sistema operacional
from qiskit import QuantumCircuit  # Importa a classe para criação de circuitos quânticos
from qiskit.providers.basic_provider import BasicSimulator  # Importa o simulador local básico do Qiskit
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2  # Importa os serviços do IBM Quantum Runtime
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager  # Importa o gerenciador de transpilação

# Cria um circuito quântico global com 6 qubits para gerar números de 0 a 63 (2^6 = 64 possíveis estados)
qc = QuantumCircuit(6)
# Aplica portas Hadamard (H) em todos os 6 qubits para colocá-los em estado de superposição quântica igual
qc.h(range(6))
# Adiciona a operação de medição em todos os qubits para colapsar o estado e obter valores binários
qc.measure_all()

# Função que processa os resultados binários e renderiza o tabuleiro do campo minado
def Resultado(bitstrings):
    # Armazena os números decimais únicos gerados pelas medições
    numeros_sorteados = []
    
    # Processa cada medição binária (bitstring) recebida
    for bitstring in bitstrings:
        # Converte a medição binária para número decimal inteiro em base 10 (valores de 0 a 63)
        numero = int(bitstring, 2)
        
        # Garante a unicidade e o intervalo correto (tabuleiro 8x8 possui 64 posições, indexadas de 0 a 63)
        if 0 <= numero <= 63:
            if numero not in numeros_sorteados:
                numeros_sorteados.append(numero)  # Adiciona à lista se for um valor inédito
                
        # Interrompe o processamento ao obter exatamente 8 valores distintos (as 8 minas quânticas)
        if len(numeros_sorteados) == 8:
            break
            
    # Cria a matriz 8x8 preenchida inicialmente com zeros (0 = casa vazia)
    tabuleiro = [[0 for _ in range(8)] for _ in range(8)]
    coordenadas = []  # Inicializa uma lista para armazenar as coordenadas (linha, coluna) das minas

    # Mapeia cada número sorteado para a respectiva coordenada bidimensional (linha e coluna)
    for numero in numeros_sorteados:
        linha = numero // 8  # Divisão inteira por 8 define a linha correspondente no grid (0 a 7)
        coluna = numero % 8   # O resto da divisão por 8 define a coluna correspondente no grid (0 a 7)
        coordenadas.append((linha, coluna))  # Guarda a coordenada da mina para referência
        
        # Substitui o valor 0 por 1 na matriz do tabuleiro para representar a mina (1 = mina)
        tabuleiro[linha][coluna] = 1
                
    # Exibe a saída formatada e visual do tabuleiro no console de forma estética
    print("\n" + "="*45)
    print("   GERADOR DE MINAS - CAMPO MINADO QUÂNTICO")
    print("="*45)
    print("\n   Tabuleiro:")
    # Percorre cada linha do tabuleiro e imprime os elementos separados por espaços
    for linha in tabuleiro: 
        print(" ".join(map(str, linha)))
    print("="*45 + "\n")
    return

# Função para reiniciar a aplicação ou encerrá-la
def reset():
    resposta = input("Gostaria de gerar outro campo minado? S ou N: ")  # Solicita a decisão do usuário
    if resposta.upper() == "S":  # Se o usuário escolheu sim
        os.system("cls" if os.name == "nt" else "clear")  # Limpa o console de texto do terminal
        print("\n")  # Pula uma linha
        Code()  # Chama novamente a função principal Code() para reiniciar o fluxo
    elif resposta.upper() == "N":  # Se o usuário escolheu não
        os.system("cls" if os.name == "nt" else "clear")  # Limpa o console
        print("Obrigado por utilizar o gerador!")  # Exibe mensagem de despedida
        exit()  # Fecha e encerra a execução do script
    else:  # Caso digite uma opção desconhecida
        print("Opção inválida. Digite S ou N.\n")  # Alerta sobre a opção incorreta
        reset()  # Chama a si mesma recursivamente para tentar novamente

# Função principal que controla o menu e executa a lógica quântica
def Code():
    print("Olá! Bem vindo ao gerador quântico de campo minado.")  # Mensagem de introdução
    Opcao = input("Digite 0 para rodar em hardware real, ou 1 para simulação: ")  # Solicita entrada de escolha do usuário

    if Opcao == "0":  # Opção para executar em computador quântico físico
        Account = input("O usuário possui token da IBM Quantum? S ou N: ")  # Pergunta se possui o token de API
        if Account.upper() == "S":  # Caso afirmativo
            IBM_TOKEN = input("Digite o seu token da IBM Quantum: ")  # Solicita o token da conta
            print("Conectando ao IBM Quantum para rodar em hardware real...")  # Informa a inicialização da conexão
            
            # Inicializa a conexão com os servidores IBM Quantum
            service = QiskitRuntimeService(channel="ibm_quantum_platform", token=IBM_TOKEN)
            # Escolhe o chip quântico físico com a menor fila de espera atual que esteja ativo
            backend = service.least_busy(simulator=False, operational=True)
            print(f"Executando no computador quântico real: {backend.name}")  # Exibe o nome da máquina selecionada
            
            print("Transpilando o circuito para as portas físicas nativas do chip (ISA)...")  # Mensagem de transpilação
            # Cria o otimizador com o backend escolhido para ajustar o circuito
            pm = generate_preset_pass_manager(optimization_level=1, backend=backend)
            # Roda a otimização/transpilação convertendo o circuito genérico em portas físicas
            isa_circuit = pm.run(qc)
            
            print("Executando circuito quântico no hardware real...")  # Informa início da execução remota
            sampler = SamplerV2(mode=backend)  # Inicializa o executor de amostragem
            job = sampler.run([isa_circuit], shots=1024)  # Envia o circuito quântico para rodar com 1024 shots
            result = job.result()  # Aguarda a finalização do job e obtém o resultado retornado
            
            pub_result = result[0]  # Obtém o resultado do circuito enviado
            bitstrings = pub_result.data.meas.get_bitstrings()  # Extrai as medições em formato de strings binárias
            Resultado(bitstrings)  # Processa as bitstrings e imprime o tabuleiro com as minas quânticas
            reset()  # Executa o fluxo de reinício
        elif Account.upper() == "N":  # Se o usuário não possui token da IBM
            print("Cadastre-se no site da IBM Quantum e obtenha o seu token.")  # Orienta a criação da conta
            webbrowser.open("https://quantum.cloud.ibm.com/signin?redirectTo=%2F")  # Abre o site da IBM no navegador padrão
            os.system("cls" if os.name == "nt" else "clear")  # Limpa o console
            Code()  # Reinicia o fluxo principal
        else:  # Caso digite uma resposta inválida para o token
            print("Opção inválida. Digite S ou N.\n")  # Exibe mensagem de erro
            reset()  # Executa o reset da aplicação
            
    elif Opcao == "1":  # Opção para executar no simulador local
        print("Usando o simulador quântico local (BasicSimulator)...")  # Mensagem explicativa
        backend = BasicSimulator()  # Cria uma instância do simulador básico local
        # Executa o circuito com 1024 shots para garantir amostragem estatística ampla
        job = backend.run(qc, shots=1024, memory=True)  # Roda a simulação guardando a memória dos resultados
        result = job.result()  # Recupera o resultado da simulação executada
        bitstrings = result.get_memory()  # Coleta todas as 1024 medições geradas individualmente no simulador
        Resultado(bitstrings)  # Passa as bitstrings para mapear e imprimir o tabuleiro do campo minado
        reset()  # Abre a opção para rodar novamente ou sair
        
    else:  # Se digitar uma opção inicial de menu incorreta
        print("Opção inválida. Digite 0 ou 1.\n")  # Informa o erro de digitação
        Code()  # Retorna para o início da escolha no menu principal

Code()  # Dispara a execução principal do script