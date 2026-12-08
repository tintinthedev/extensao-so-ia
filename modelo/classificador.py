"""Exibe no dashboard o diagnóstico do sistema com base nas medições coletadas."""

from pathlib import Path
import joblib
import pandas as pd
import streamlit as st

# Localização do modelo treinado
PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_MODELO = PASTA_PROJETO / "modelo" / "perceptron.pkl"

@st.cache_resource
def carregar_modelo():
    """Carrega o modelo uma única vez e reutiliza nas atualizações."""

    if not ARQUIVO_MODELO.exists():
        raise FileNotFoundError(
            "O arquivo perceptron.pkl não foi encontrado."
        )
    return joblib.load(ARQUIVO_MODELO)


def classificar_medicao(medicao):
    """Classifica uma medição recebida do coletor do sistema."""

    modelo = carregar_modelo()
    entrada = pd.DataFrame([{
        "cpu": medicao.cpu_percent,
        "ram": medicao.ram_percent,
        "leitura": medicao.disk_read_mb_s,
        "escrita": medicao.disk_write_mb_s,
        "processos": medicao.process_count
    }])

    resultado = int(modelo.predict(entrada)[0])
    return resultado
