import webbrowser
import os
from qiskit import QuantumCircuit
from qiskit.providers.basic_provider import BasicSimulator
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

qc = QuantumCircuit(6)
qc.h(range(6))
qc.measure_all()

def Resultado(bitstrings, tipo_resultado):
    numeros_sorteados = []
    for bitstring in bitstrings:
        numero = int(bitstring, 2)
        if 1 <= numero <= 60:
            if numero not in numeros_sorteados:
                numeros_sorteados.append(numero)
        if len(numeros_sorteados) == 6:
            break
    print("\n" + "="*45)
    print(f"   {tipo_resultado}")
    print("="*45)
    print(f"Números sorteados: {tuple(numeros_sorteados)}")
    print("="*45 + "\n")

def reset():
    resposta = input("Gostaria de gerar outro jogo? S ou N: ")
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
    print("Olá! Bem vindo ao gerador de números quânticos.")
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
            Resultado(bitstrings, "RESULTADO DA LOTERIA QUÂNTICA REAL")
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
        job = backend.run(qc, shots=1024, memory=True)
        result = job.result()
        bitstrings = result.get_memory()
        Resultado(bitstrings, "RESULTADO DA LOTERIA QUÂNTICA (SIMULADOR)")
        reset()
        
    else:
        print("Opção inválida. Digite 0 ou 1.\n")
        Code()

Code()
