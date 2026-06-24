import webbrowser
import os
from qiskit import QuantumCircuit
from qiskit.providers.basic_provider import BasicSimulator
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

qc = QuantumCircuit(6)
qc.h(range(6))
qc.measure_all()

def Resultado(bitstrings):
    # Armazena os números decimais únicos gerados
    numeros_sorteados = []
    
    # Processa cada bitstring medida
    for bitstring in bitstrings:
        # Converte a medição binária para número decimal em base 2 (valores de 0 a 63)
        numero = int(bitstring, 2)
        
        # Garante a unicidade e o intervalo correto
        if 0 <= numero <= 63:
            if numero not in numeros_sorteados:
                numeros_sorteados.append(numero)
                
        # Interrompe o processamento ao obter exatamente 8 valores distintos (as 8 minas)
        if len(numeros_sorteados) == 8:
            break
    # Cria a matriz 8x8 preenchida inicialmente com zeros (0 = vazio)
    tabuleiro = [[0 for _ in range(8)] for _ in range(8)]
    coordenadas = []

    # Mapeia cada número sorteado para a respectiva linha e coluna
    for numero in numeros_sorteados:
        linha = numero // 8
        coluna = numero % 8
        coordenadas.append((linha, coluna))
        
        # Substitui o valor 0 por 1 na matriz para representar a mina (1 = mina)
        tabuleiro[linha][coluna] = 1
                
    # Exibe a saída formatada de acordo com os requisitos
    print("\n" + "="*45)
    print("   GERADOR DE MINAS - CAMPO MINADO QUÂNTICO")
    print("="*45)
    print("\n   Tabuleiro:")
    for linha in tabuleiro: 
        print(" ".join(map(str, linha)))
    print("="*45 + "\n")
    return

def reset():
    resposta = input("Gostaria de gerar outro campo minado? S ou N: ")
    if resposta.upper() == "S":
        os.system("cls" if os.name == "nt" else "clear")
        print("\n")
        Code()
    elif resposta.upper() == "N":
        os.system("cls" if os.name == "nt" else "clear")
        print("Obrigado por utilizar o gerador!")
        exit()
    else:
        print("Opção inválida. Digite S ou N.\n")
        reset()
def Code():
    print("Olá! Bem vindo ao gerador quântico de campo minado.")
    Opcao = input("Digite 0 para rodar em hardware real, ou 1 para simulação: ")

    if Opcao == "0":
        Account = input("O usuário possui token da IBM Quantum? S ou N: ")
        if Account.upper() == "S":
            IBM_TOKEN = input("Digite o seu token da IBM Quantum: ")
            print("Conectando ao IBM Quantum para rodar em hardware real...")
            
            service = QiskitRuntimeService(channel="ibm_quantum_platform", token=IBM_TOKEN)
            backend = service.least_busy(simulator=False, operational=True)
            print(f"Executando no computador quântico real: {backend.name}")
            
            print("Transpilando o circuito para as portas físicas nativas do chip (ISA)...")
            pm = generate_preset_pass_manager(optimization_level=1, backend=backend)
            isa_circuit = pm.run(qc)
            
            print("Executando circuito quântico no hardware real...")
            sampler = SamplerV2(mode=backend)
            job = sampler.run([isa_circuit], shots=1024)
            result = job.result()
            
            pub_result = result[0]
            bitstrings = pub_result.data.meas.get_bitstrings()
            Resultado(bitstrings)
            reset()
        elif Account.upper() == "N":
            print("Cadastre-se no site da IBM Quantum e obtenha o seu token.")
            webbrowser.open("https://quantum.cloud.ibm.com/signin?redirectTo=%2F")
            os.system("cls" if os.name == "nt" else "clear")
            Code()
        else:
            print("Opção inválida. Digite S ou N.\n")
            reset()

    elif Opcao == "1":
        print("Usando o simulador quântico local (BasicSimulator)...")
        backend = BasicSimulator()
        # Executa com 1024 shots para garantir que teremos mais de 8 valores únicos sorteados
        job = backend.run(qc, shots=1024, memory=True)
        result = job.result()
        bitstrings = result.get_memory()
        Resultado(bitstrings)
        reset()
        
    else:
        print("Opção inválida. Digite 0 ou 1.\n")
        Code()

Code()