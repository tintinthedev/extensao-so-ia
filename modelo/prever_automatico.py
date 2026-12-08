"""Realiza a previsão automática do uso do computador usando o Perceptron treinado."""

from pathlib import Path
import sys
import time
import joblib
import pandas as pd

# Localização da pasta principal do projeto
PASTA_PROJETO = Path(__file__).resolve().parent.parent

# Permite importar módulos da pasta principal
sys.path.insert(0, str(PASTA_PROJETO))

# Importa o coletor já desenvolvido na parte 1
from backend.collector import get_collector

# Localização do modelo treinado
ARQUIVO_MODELO = PASTA_PROJETO / "modelo" / "perceptron.pkl"

def carregar_modelo():
    """Carrega o Perceptron treinado."""

    if not ARQUIVO_MODELO.exists():
        raise FileNotFoundError(
            "Modelo não encontrado. Execute treinar_modelo.py primeiro."
        )
    return joblib.load(ARQUIVO_MODELO)


def coletar_medicao():
    """Obtém uma nova medição do computador."""

    coletor = get_collector()
    print("\nPreparando a coleta das métricas...")

    # Primeira coleta: inicializa os contadores
    coletor.sample()

    # Aguarda o intervalo mínimo entre as medições
    time.sleep(1.1)

    # Segunda coleta: obtém os valores atualizados
    medicao = coletor.sample()
    return medicao


def classificar_medicao(modelo, medicao):
    """Utiliza o Perceptron para classificar os dados coletados."""

    entrada = pd.DataFrame([{
        "cpu": medicao.cpu_percent,
        "ram": medicao.ram_percent,
        "leitura": medicao.disk_read_mb_s,
        "escrita": medicao.disk_write_mb_s,
        "processos": medicao.process_count
    }])

    resultado = int(modelo.predict(entrada)[0])
    return resultado

def main():
    print("\n===== DIAGNÓSTICO INTELIGENTE DO COMPUTADOR =====")

    # Carrega o modelo treinado
    modelo = carregar_modelo()

    # Coleta as informações do computador
    medicao = coletar_medicao()

    # Realiza a classificação
    resultado = classificar_medicao(modelo, medicao)

    # Exibe as métricas coletadas
    print("\n===== MÉTRICAS COLETADAS =====")
    print(f"Uso da CPU: {medicao.cpu_percent:.2f}%")
    print(f"Uso da RAM: {medicao.ram_percent:.2f}%")
    print(f"Leitura do disco: {medicao.disk_read_mb_s:.2f} MB/s")
    print(f"Escrita do disco: {medicao.disk_write_mb_s:.2f} MB/s")
    print(f"Quantidade de processos: {medicao.process_count}")

    # Exibe a classificação
    print("\n===== RESULTADO DA CLASSIFICAÇÃO =====")
    if resultado == 0:
        print("Classificação: \033[32mUSO LEVE\033[0m")
    else:
        print("Classificação: \033[31mUSO INTENSO\033[0m")

    print("\nDiagnóstico concluído!")


if __name__ == "__main__":
    main()
