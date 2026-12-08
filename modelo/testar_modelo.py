"""Carregar o modelo treinado salvo"""

from pathlib import Path
import joblib
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix
)

# 1. Definir os caminhos
PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_MODELO = PASTA_PROJETO / "modelo" / "perceptron.pkl"
ARQUIVO_TESTE = PASTA_PROJETO / "dados" / "teste_perceptron.csv"

CARACTERISTICAS = [
    "cpu",
    "ram",
    "leitura",
    "escrita",
    "processos"
]

# 2. Carregar o modelo e os dados de teste
modelo = joblib.load(ARQUIVO_MODELO)
dados_teste = pd.read_csv(ARQUIVO_TESTE)
X_teste = dados_teste[CARACTERISTICAS]
y_real = dados_teste["classe"].astype(int)

# 3. Realizar as previsões
y_previsto = modelo.predict(X_teste)

# 4. Calcular as métricas
acuracia = accuracy_score(y_real, y_previsto)
acuracia_balanceada = balanced_accuracy_score(
    y_real,
    y_previsto
)

# 5. Exibir os resultados
print("\n===== RESULTADOS DO PERCEPTRON =====")
print(f"Acurácia: {acuracia:.2%}")
print(f"Acurácia balanceada: {acuracia_balanceada:.2%}")
print("\nRelatório de classificação:")
print(
    classification_report(
        y_real,
        y_previsto,
        labels=[0, 1],
        target_names=["Uso leve", "Uso intenso"],
        zero_division=0
    )
)

# 6. Exibir a matriz de confusão
matriz = confusion_matrix(
    y_real,
    y_previsto,
    labels=[0, 1]
)
print("\nMatriz de confusão:")
print(matriz)

# 7. Comparar as previsões com as respostas reais
resultado = dados_teste[["cpu", "ram", "leitura", "escrita", "processos"]].copy()
resultado["classe_real"] = y_real.values
resultado["classe_prevista"] = y_previsto
resultado["resultado"] = ["Acerto" if real == previsto else "Erro" for real, previsto in zip(y_real, y_previsto)]
print("\nComparação das previsões:")
print(resultado.to_string(index=False))