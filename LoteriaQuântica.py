import webbrowser  # Importa o módulo para abrir páginas web no navegador padrão
import os  # Importa o módulo para interações com o sistema operacional (como limpar tela)
from qiskit import QuantumCircuit  # Importa a classe para construir circuitos quânticos
from qiskit.providers.basic_provider import BasicSimulator  # Importa o simulador quântico local básico
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2  # Importa serviços para rodar em hardware real da IBM
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager  # Importa gerenciador para transpilar o circuito

# Define um circuito quântico global com 6 qubits
qc = QuantumCircuit(6)
# Aplica a porta Hadamard (H) em todos os 6 qubits para colocá-los em superposição (0 e 1 ao mesmo tempo)
qc.h(range(6))
# Adiciona uma medição para todos os qubits (mede o estado final de cada um)
qc.measure_all()

# Função que processa os resultados binários e exibe os números sorteados
def Resultado(bitstrings, tipo_resultado):
    numeros_sorteados = []  # Inicializa uma lista vazia para guardar os números da loteria
    for bitstring in bitstrings:  # Percorre cada string binária gerada pelas medições
        numero = int(bitstring, 2)  # Converte a string binária (base 2) para um número inteiro (base 10)
        if 1 <= numero <= 60:  # Verifica se o número gerado está no intervalo válido da loteria (1 a 60)
            if numero not in numeros_sorteados:  # Garante que não haja números duplicados no sorteio
                numeros_sorteados.append(numero)  # Adiciona o número único à lista de sorteados
        if len(numeros_sorteados) == 6:  # Interrompe o loop quando obtiver exatamente 6 números
            break  # Sai do laço de repetição
    print("\n" + "="*45)  # Imprime uma linha divisória estética no console
    print(f"   {tipo_resultado}")  # Exibe o título contendo o modo de execução
    print("="*45)  # Imprime outra linha divisória estética
    print(f"Números sorteados: {tuple(numeros_sorteados)}")  # Exibe os 6 números gerados formatados como tupla
    print("="*45 + "\n")  # Imprime a linha divisória final

# Função para oferecer a opção de reiniciar ou sair do programa
def reset():
    resposta = input("Gostaria de gerar outro jogo? S ou N: ")  # Solicita a entrada do usuário
    if resposta.upper() == "S":  # Verifica se a resposta foi "S" (sim)
        os.system("cls" if os.name == "nt" else "clear")  # Limpa o console de acordo com o sistema operacional
        print("\n")  # Imprime uma linha em branco
        Code()  # Chama a função principal Code() novamente para rodar outro sorteio
    elif resposta.upper() == "N":  # Verifica se a resposta foi "N" (não)
        os.system("cls" if os.name == "nt" else "clear")  # Limpa o console
        print("Obrigado por utilizar o gerador!")  # Imprime mensagem de agradecimento
        exit()  # Finaliza e fecha o programa
    else:
        print("Opção inválida. Digite S ou N.\n")  # Mensagem de alerta caso a opção não seja S nem N
        reset()  # Chama recursivamente a função reset() para tentar novamente

# Função principal que contém o fluxo do menu e a conexão com backends quânticos
def Code():
    print("Olá! Bem vindo ao gerador de números quânticos.")  # Mensagem inicial de boas-vindas
    Opcao = input("Digite 0 para rodar em hardware real, ou 1 para simulação: ")  # Solicita escolha de execução

    if Opcao == "0":  # Fluxo para execução em Computador Quântico Real
        Account = input("O usuário possui token da IBM Quantum? S ou N: ")  # Verifica se possui conta na IBM
        if Account.upper() == "S":  # Caso possua conta e token
            IBM_TOKEN = input("Digite o seu token da IBM Quantum: ")  # Solicita a digitação do token
            print("Conectando ao IBM Quantum para rodar em hardware real...")  # Informa o status de conexão
            
            # Inicializa o serviço IBM Quantum utilizando o token inserido
            service = QiskitRuntimeService(channel="ibm_quantum_platform", token=IBM_TOKEN)
            # Busca o processador quântico físico disponível menos ocupado e que esteja operacional
            backend = service.least_busy(simulator=False, operational=True)
            print(f"Executando no computador quântico real: {backend.name}")  # Mostra o nome do processador selecionado
            
            print("Transpilando o circuito para as portas físicas nativas do chip (ISA)...")  # Informa transpilação
            # Gera o gerenciador de passagens para otimizar o circuito para o chip quântico selecionado
            pm = generate_preset_pass_manager(optimization_level=1, backend=backend)
            # Transpila o circuito global para adequá-lo à arquitetura física (Instruction Set Architecture - ISA)
            isa_circuit = pm.run(qc)
            
            print("Executando circuito quântico no hardware real...")  # Informa o início do processamento físico
            sampler = SamplerV2(mode=backend)  # Inicializa o amostrador SamplerV2 para o backend real
            job = sampler.run([isa_circuit], shots=1024)  # Envia o circuito transpilado para rodar com 1024 shots
            result = job.result()  # Aguarda na fila e recupera o resultado da execução
            
            pub_result = result[0]  # Obtém o resultado do primeiro (e único) circuito enviado
            bitstrings = pub_result.data.meas.get_bitstrings()  # Extrai as bitstrings das medições
            Resultado(bitstrings, "RESULTADO DA LOTERIA QUÂNTICA REAL")  # Processa e exibe o resultado final
            reset()  # Pergunta se deseja jogar de novo
        elif Account.upper() == "N":  # Caso o usuário não possua conta na IBM
            print("Cadastre-se no site da IBM Quantum e obtenha o seu token.")  # Orienta o cadastro
            webbrowser.open("https://quantum.cloud.ibm.com/signin?redirectTo=%2F")  # Abre o site da IBM no navegador
            os.system("cls" if os.name == "nt" else "clear")  # Limpa o console
            Code()  # Reinicia o fluxo principal do programa
        else:
            print("Opção inválida. Digite S ou N.\n")  # Alerta de entrada inválida
            reset()  # Executa o fluxo de reinício

    elif Opcao == "1":  # Fluxo para execução no Simulador Quântico Local
        print("Usando o simulador quântico local (BasicSimulator)...")  # Informa que usará simulação
        backend = BasicSimulator()  # Inicializa o simulador quântico básico local
        job = backend.run(qc, shots=1024, memory=True)  # Executa o circuito no simulador guardando a memória das medições
        result = job.result()  # Obtém o resultado da execução
        bitstrings = result.get_memory()  # Recupera a lista com todas as 1024 medições individuais
        Resultado(bitstrings, "RESULTADO DA LOTERIA QUÂNTICA (SIMULADOR)")  # Processa e exibe os números
        reset()  # Pergunta se deseja repetir
        
    else:  # Se a entrada do menu inicial for inválida
        print("Opção inválida. Digite 0 ou 1.\n")  # Exibe alerta de erro
        Code()  # Reinicia a função Code() para nova tentativa

Code()  # Executa a função Code pela primeira vez para iniciar o programa
