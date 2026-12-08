"""Treinamento do modelo Perceptron."""

from pathlib import Path
import joblib
import pandas as pd
from sklearn.linear_model import Perceptron
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Defini os caminhos dos arquivos
PASTA_PROJETO = Path(__file__).resolve().parent.parent
ARQUIVO_DADOS = PASTA_PROJETO / "dados" / "dados_perceptron_inicial.csv"
ARQUIVO_MODELO = PASTA_PROJETO / "modelo" / "perceptron.pkl"
ARQUIVO_TESTE = PASTA_PROJETO / "dados" / "teste_perceptron.csv"

# Defini as entradas do Perceptron
CARACTERISTICAS = [
    "cpu",
    "ram",
    "leitura",
    "escrita",
    "processos"
]
ALVO = "classe"

# Carregar a base de dados
dados = pd.read_csv(ARQUIVO_DADOS)

# Verifica se as colunas necessárias existem
colunas_necessarias = CARACTERISTICAS + [ALVO]
if not set(colunas_necessarias).issubset(dados.columns): raise ValueError("A base de dados não possui todas as colunas necessárias.")

# Remove registros incompletos nas colunas utilizadas
dados = dados.dropna(subset=colunas_necessarias)
X = dados[CARACTERISTICAS]
y = dados[ALVO].astype(int)

# Separar treinamento e teste
X_treino, X_teste, y_treino, y_teste = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# Criar o pipeline do Perceptron
modelo = Pipeline([
    ("normalizacao", StandardScaler()),
    ("perceptron", Perceptron(
        max_iter=1000,
        tol=0.001,
        random_state=42,
        class_weight="balanced"
    ))
])

# Treinar o modelo
modelo.fit(X_treino, y_treino)

# Salvar o modelo treinado
joblib.dump(modelo, ARQUIVO_MODELO)

# Salva os dados separados para teste
dados_teste = dados.loc[X_teste.index].copy()
dados_teste.to_csv(
    ARQUIVO_TESTE,
    index=False,
    encoding="utf-8-sig"
)

# Exibi informações do treinamento
print("\n===== TREINAMENTO CONCLUÍDO =====")
print(f"Total de medições: {len(dados)}")
print(f"Dados de treinamento: {len(X_treino)}")
print(f"Dados de teste: {len(X_teste)}")
print("\nDistribuição dos dados de treinamento:")
print(y_treino.value_counts().sort_index())
print("\nDistribuição dos dados de teste:")
print(y_teste.value_counts().sort_index())
print(f"\nModelo salvo em: {ARQUIVO_MODELO}")
print(f"Dados de teste salvos em: {ARQUIVO_TESTE}")