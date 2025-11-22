# Mini-Projeto de Pipeline de Dados: Análise de Qualidade de Vinhos

Este projeto implementa um pipeline de dados ponta a ponta para analisar e modelar a qualidade de vinhos tintos portugueses "Vinho Verde". O foco está na reprodutibilidade, clareza e qualidade do código, seguindo as melhores práticas de engenharia de dados.

## 1. Objetivo & Pergunta Orientadora

- **Objetivo:** Construir um pipeline de dados determinístico e auditável que transforma dados brutos de propriedades físico-químicas de vinhos em insights e um modelo preditivo básico.
- **Pergunta Orientadora:** Quais propriedades físico-químicas são os indicadores mais importantes para a qualidade percebida de um vinho tinto?

## 2. Fonte dos Dados

Os dados utilizados são o dataset "Wine Quality", publicamente disponível no repositório de Machine Learning da UCI.

- **URL:** [https://archive.ics.uci.edu/ml/machine-learning-databases/wine-quality/winequality-red.csv](https://archive.ics.uci.edu/ml/machine-learning-databases/wine-quality/winequality-red.csv)
- **Checksum (SHA-256):** `4a402cf041b025d4566d954c3b9ba8635a3a8a01e039005d97d6a710278cf05e`

O arquivo original (`winequality-red.csv`) está localizado no diretório `data/raw/` para garantir que o pipeline não dependa de acesso externo durante a execução.

## 3. Passo a Passo de Reprodução

O projeto foi desenvolvido em um ambiente Linux (Ubuntu 22.04) com Python 3.11. Para reproduzir o ambiente e os resultados, siga os passos abaixo.

### 3.1. Setup do Ambiente

1.  **Clone o repositório:**
    ```bash
    git clone <URL_DO_REPOSITORIO>
    cd data-pipeline-project
    ```

2.  **Instale as dependências:**
    Recomenda-se o uso de um ambiente virtual. As dependências estão listadas em `requirements.txt`.
    ```bash
    # Crie e ative um ambiente virtual (opcional, mas recomendado)
    python3 -m venv .venv
    source .venv/bin/activate

    # Instale os pacotes
    pip install -r requirements.txt
    ```

### 3.2. Execução do Pipeline

Para executar o pipeline completo (carregamento, limpeza, engenharia, visualização, modelagem e exportação), execute o script principal:

```bash
python src/pipeline.py
```

O script irá processar os dados de `data/raw/`, salvar os dados processados em `data/processed/` e as figuras em `reports/figuras/`.

### 3.3. Execução dos Testes

Para verificar a integridade e o comportamento esperado das funções do pipeline, execute os testes automatizados com `pytest`:

```bash
pytest -v
```

## 4. Descrição dos Artefatos Gerados

- **`data/processed/wine_quality_processed.parquet`**: Arquivo principal de saída, contendo os dados limpos e com as novas features. Formato Parquet para eficiência de armazenamento e leitura.
- **`data/processed/wine_quality_processed.csv`**: O mesmo dado do arquivo Parquet, mas em formato CSV para fácil visualização.
- **`reports/figuras/`**: Diretório contendo os gráficos gerados durante a análise exploratória (EDA).
  - `01_distribuicao_qualidade.png`: Histograma da variável alvo `quality`.
  - `02_matriz_correlacao.png`: Heatmap de correlação entre todas as variáveis numéricas.
  - `03_boxplots_por_categoria.png`: Boxplots de features importantes por categoria de qualidade.
  - `04_pairplot_features.png`: Relação entre pares de features importantes, coloridas por categoria de qualidade.
- **`reports/relatorio.md`**: Relatório técnico detalhando as decisões tomadas, a metodologia e os insights encontrados.
- **`reports/eda_statistics.json`**: Arquivo JSON com estatísticas descritivas detalhadas do dataset processado.
- **`tests/`**: Suíte de testes automatizados para garantir a qualidade e o determinismo do pipeline.

## 5. Limitações e Próximos Passos

### Limitações

1.  **Desbalanceamento de Classes:** A variável `quality` é desbalanceada, com a maioria das amostras concentradas nas qualidades 5 e 6. O modelo pode ter dificuldade em prever classes minoritárias (qualidade baixa ou alta).
2.  **Subjetividade da Variável Alvo:** A qualidade do vinho é uma avaliação sensorial e subjetiva, o que pode introduzir ruído nos dados.
3.  **Modelagem Simplificada:** O modelo Random Forest foi usado como um baseline, sem otimização de hiperparâmetros.

### Próximos Passos

1.  **Técnicas de Reamostragem:** Aplicar técnicas como SMOTE (Synthetic Minority Over-sampling Technique) para lidar com o desbalanceamento de classes.
2.  **Otimização de Hiperparâmetros:** Utilizar `GridSearchCV` ou `RandomizedSearchCV` para encontrar os melhores hiperparâmetros para o modelo.
3.  **Modelos Alternativos:** Experimentar outros algoritmos de classificação, como Gradient Boosting (XGBoost, LightGBM) ou Redes Neurais.
4.  **Interpretabilidade do Modelo:** Usar ferramentas como SHAP (SHapley Additive exPlanations) para entender melhor as predições do modelo.
5.  **Deploy:** Empacotar o modelo treinado e expô-lo através de uma API REST para predições em tempo real.
