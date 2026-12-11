# Monitor do sistema com diagnóstico inteligente

Dashboard local que monitora o computador e classifica seu nível de utilização utilizando um modelo de Inteligência Artificial baseado em Perceptron simples.

A aplicação coleta e apresenta, a cada 2 segundos, o uso de CPU e RAM, as taxas de leitura e escrita de disco e os processos em execução. O modelo utiliza essas métricas para classificar o computador em duas categorias: **Uso leve (0)** e **Uso intenso (1)**.

- **Front-end:** Streamlit, com um único `st.fragment(run_every=2.0)`.
- **Back-end:** pacote Python que coleta as métricas com `psutil`.
- **Modelo de IA:** Perceptron simples, treinado com 203 medições iniciais.
- **Entradas do modelo:** CPU (%), RAM (%), leitura do disco (MB/s), escrita do disco (MB/s) e quantidade de processos.
- **Saída do modelo:** classificação do nível de utilização do computador.
- **Histórico:** janela deslizante de 10 amostras (20 segundos) nos gráficos e
  registro completo da sessão na tabela, com download em CSV.
- **Controles:** iniciar/pausar o monitoramento e limpar o histórico pela barra
  lateral.

A classificação representa uma estimativa experimental do nível de utilização do computador, não um diagnóstico definitivo de defeitos ou problemas no sistema.

## Requisitos

- Python 3.12+
- `python3-venv` (para criar o ambiente virtual)
- Dependências listadas em `requirements.txt`

## Instalação

Windows:

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Se `ensurepip` não estiver disponível no sistema (Debian/Ubuntu sem `python3-venv`), crie o ambiente sem pip e instale-o dentro dele:

```bash
python3 -m venv --without-pip .venv
curl -fsSL https://bootstrap.pypa.io/get-pip.py | .venv/bin/python
.venv/bin/pip install -r requirements.txt
```

## Execução

Com o ambiente virtual ativado

```bash
streamlit run app.py
```

No Linux, também é possível executar diretamente:

```bash
.venv/bin/streamlit run app.py
```

A interface abre em `http://localhost:8501`.

## Modelo de Inteligência Artificial

O projeto utiliza um **Perceptron simples**, implementado com a biblioteca `Scikit-learn`, para classificar o nível de utilização do computador a partir das métricas coletadas pelo monitoramento.

A classificação possui duas categorias:

- **Uso leve (0):** indica um cenário de menor utilização dos recursos do computador.
- **Uso intenso (1):** indica um cenário de maior utilização dos recursos do computador.

### Características utilizadas

O modelo recebe cinco informações coletadas pelo sistema:

1. Uso da CPU (%).
2. Uso da RAM (%).
3. Taxa de leitura do disco (MB/s).
4. Taxa de escrita do disco (MB/s).
5. Quantidade de processos em execução.

As colunas `contexto` e `sessao` presentes no conjunto de dados servem para identificar a situação e a origem das medições. Elas não são utilizadas como entradas do Perceptron.

### Base de dados

As medições utilizadas no treinamento estão armazenadas em:

```text
dados/dados_perceptron.csv
```

A base inicial contém 203 medições reais, organizadas com suas características, classes e contextos de coleta.
Para realizar o treinamento, o arquivo CSV precisa estar presente nesse caminho.

### Treinamento o modelo

Depois de ativar o ambiente virtual, execute na raiz do projeto:

```bash
python modelo/treinar_modelo.py
```

No Linux, também pode ser utilizado:

```bash
.venv/bin/python modelo/treinar_modelo.py
```

O script realiza as seguintes operações:

1. Carrega a base de dados.
2. Separa as medições em treinamento e teste.
3. Normaliza as características com `StandardScaler`.
4. Treina o Perceptron simples.
5. Salva o modelo treinado em `modelo/perceptron.pkl`.
6. Salva as amostras reservadas para teste em `dados/teste_perceptron.csv`.

A divisão utilizada reserva 75% das medições para treinamento e 25% para teste, mantendo a proporção entre as classes.

**Importante:** sempre que a base de dados for modificada, execute novamente o treinamento antes de utilizar o modelo atualizado.

### Avaliação do modelo

Para avaliar o desempenho do Perceptron com as amostras reservadas para teste, execute:

```bash
python modelo/testar_modelo.py
```

O script apresenta métricas como:

- Acurácia.
- Acurácia balanceada.
- Precisão, revocação e F1-score.
- Matriz de confusão.
- Comparação entre as classes reais e previstas.

Essas informações permitem verificar quantas classificações foram realizadas corretamente e identificar possíveis erros.

### Teste manual e automático com dados da máquina

Para informar manualmente os valores das cinco características e observar a classificação, execute:

```bash
python modelo/prever.py
```

O programa solicita os valores de CPU, RAM, leitura, escrita e quantidade de processos. Em seguida, utiliza o modelo salvo para apresentar a classificação.

---

Para testar o Perceptron utilizando diretamente as métricas coletadas do computador, execute:

```bash
python modelo/prever_automatico.py
```

Esse script utiliza o coletor de `backend/collector.py` para obter as informações do sistema e enviá-las ao modelo, sem necessidade de digitação manual.

### Integração com o dashboard

Na aplicação principal, a classificação é realizada automaticamente durante as atualizações do monitoramento.

O módulo `modelo/classificador.py` carrega o modelo treinado e recebe as métricas fornecidas pelo coletor. O resultado é apresentado na seção **Diagnóstico inteligente** do dashboard.

Para utilizar essa funcionalidade, certifique-se de que o arquivo `modelo/perceptron.pkl` foi gerado pelo treinamento.

## Skills do Streamlit

As skills oficiais para agentes de IA ficam em `.agents/skills/` (symlinks
para o pacote instalado no venv). Para reinstalá-las:

```bash
.venv/bin/streamlit skills --yes
```

Elas são específicas do ambiente e estão no `.gitignore`.

## Estrutura

```text
app.py                         # entrada Streamlit; fragment de atualização
backend/collector.py           # coleta psutil + estado entre amostras
frontend/dashboard.py          # orquestra a renderização do dashboard e diagnóstico
frontend/controls.py           # barra lateral: iniciar/pausar e limpar histórico
frontend/history.py            # janela dos gráficos + registro completo em memória
frontend/charts.py             # quatro gráficos de histórico
frontend/measurements.py       # tabela do histórico completo + download em CSV
frontend/processes.py          # top 5 + dialog com a lista completa
modelo/treinar_modelo.py       # treinamento e salvamento do Perceptron
modelo/testar_modelo.py        # avaliação do modelo com dados de teste
modelo/prever.py               # previsão com valores informados manualmente
modelo/prever_automatico.py    # previsão com métricas coletadas do computador
modelo/classificador.py        # carregamento e classificação para o dashboard
modelo/perceptron.pkl          # modelo treinado e salvo
dados/dados_perceptron.csv     # base inicial com 203 medições
dados/teste_perceptron.csv     # amostras reservadas para avaliação
.streamlit/config.toml         # tema nativo (dense-dashboard)
```

As decisões arquiteturais estão em [AGENTS.md](AGENTS.md).
