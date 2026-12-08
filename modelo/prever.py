"""Carregar o modelo treinado salvo e realizar previsões com novos dados."""

from pathlib import Path
import math
import joblib
import pandas as pd

# Localização dos arquivos
PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_MODELO = PASTA_PROJETO / "modelo" / "perceptron.pkl"

# Carregar o modelo treinado
if not ARQUIVO_MODELO.exists():
    raise FileNotFoundError(
        "Modelo não encontrado. Execute primeiro treinar_modelo.py."
    )
modelo = joblib.load(ARQUIVO_MODELO)

def ler_numero(mensagem):
    """Recebe um número digitado e verifica se é válido."""
    while True:
        try:
            valor = float(input(mensagem).replace(",", "."))
            if not math.isfinite(valor) or valor < 0:
                print("Digite um número válido e não negativo.")
                continue
            return valor
        except ValueError:
            print("Entrada inválida. Digite um número.")

"""Classifica uma medição usando o Perceptron treinado."""
def classificar_medicao(cpu, ram, leitura, escrita, processos):

    # Organiza os dados na mesma ordem usada durante o treinamento
    entrada = pd.DataFrame([{
        "cpu": cpu,
        "ram": ram,
        "leitura": leitura,
        "escrita": escrita,
        "processos": processos
    }])

    # Realiza a previsão
    resultado = int(modelo.predict(entrada)[0])
    return resultado

def main():
    print("\n===== TESTE DO PERCEPTRON =====")
    print("Informe os dados de uma nova medição.\n")
    cpu = ler_numero("Uso da CPU (%): ")
    ram = ler_numero("Uso da RAM (%): ")
    leitura = ler_numero("Leitura do disco (MB/s): ")
    escrita = ler_numero("Escrita do disco (MB/s): ")
    processos = ler_numero("Quantidade de processos: ")

    # Verificações específicas das entradas
    if cpu > 100 or ram > 100:
        print("\nErro: CPU e RAM devem estar entre 0 e 100%.")
        return

    if not processos.is_integer():
        print("\nErro: a quantidade de processos deve ser um número inteiro.")
        return

    # Classificação
    resultado = classificar_medicao(
        cpu, ram, leitura, escrita, int(processos)
    )

    print("\n===== RESULTADO DA CLASSIFICAÇÃO =====")
    if resultado == 0:
        print("Classificação: USO LEVE")
    else:
        print("Classificação: USO INTENSO")

    print("\nMedições utilizadas:")
    print(f"CPU: {cpu}%")
    print(f"RAM: {ram}%")
    print(f"Leitura: {leitura} MB/s")
    print(f"Escrita: {escrita} MB/s")
    print(f"Processos: {int(processos)}")


if __name__ == "__main__":
    main()
