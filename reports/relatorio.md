# Relatório Técnico: Pipeline de Análise de Qualidade de Vinhos

**Autor:** Manus AI
**Data:** 21 de Novembro de 2025

## 1. Introdução

Este relatório detalha a construção de um pipeline de análise de dados para o dataset "Wine Quality" da UCI. O objetivo principal é identificar os fatores físico-químicos que mais influenciam a qualidade de vinhos tintos e desenvolver um modelo preditivo básico. O projeto enfatiza a reprodutibilidade, a clareza do código e a documentação completa do processo.

## 2. Metodologia

O pipeline foi estruturado em uma série de funções puras e determinísticas, garantindo que cada etapa seja testável e independente.

### 2.1. Ingestão e Diagnóstico dos Dados

Os dados foram carregados a partir do arquivo `winequality-red.csv`, que utiliza ponto-e-vírgula como separador. Uma análise inicial (`diagnosticar()`) revelou:

- **Dimensões:** 1599 linhas e 12 colunas.
- **Duplicatas:** 240 linhas duplicadas foram encontradas.
- **Valores Ausentes:** Nenhuma célula com valor ausente foi identificada.

### 2.2. Limpeza e Pré-processamento

A etapa de limpeza (`limpar()`) consistiu em:

1.  **Remoção de Duplicatas:** As 240 linhas duplicadas foram removidas, resultando em 1359 registros únicos.
2.  **Tratamento de Outliers:** Foi aplicada uma técnica de remoção de outliers baseada no método IQR (Intervalo Interquartil), utilizando um fator de 3.0 para identificar apenas os pontos mais extremos e evitar a perda excessiva de dados. Esta etapa removeu 142 linhas, resultando em um dataset final com **1217 amostras**.

### 2.3. Engenharia de Variáveis

Para enriquecer o dataset, foram criadas quatro novas variáveis (`engenharia()`):

- **`total_acidity`**: Soma da acidez fixa (`fixed acidity`) e volátil (`volatile acidity`).
- **`sulfur_ratio`**: Razão entre o dióxido de enxofre livre e o total (`free sulfur dioxide` / `total sulfur dioxide`), para capturar a proporção de SO2 não ligado.
- **`alcohol_density_ratio`**: Razão entre o teor alcoólico e a densidade (`alcohol` / `density`), que pode ser um proxy para o "corpo" do vinho.
- **`quality_category`**: A variável alvo `quality` (escala de 0 a 10) foi transformada em uma variável categórica com três níveis: `baixa` (≤ 4), `média` (5-6) e `alta` (≥ 7). Isso simplifica o problema de classificação e lida com o desbalanceamento nas extremidades da escala.

## 3. Análise Exploratória de Dados (EDA)

A análise exploratória revelou insights importantes sobre as características dos vinhos.

### 3.1. Distribuição da Qualidade

O gráfico de distribuição mostra que a maioria dos vinhos se concentra na categoria de qualidade "média", com uma minoria significativa na categoria "alta" e poucos vinhos de qualidade "baixa".

![Distribuição de Qualidade](./figuras/01_distribuicao_qualidade.png)

### 3.2. Correlações com a Qualidade

A matriz de correlação destacou as variáveis mais associadas à qualidade. As correlações mais fortes (positivas e negativas) com a variável `quality` foram:

| Variável               | Correlação | Influência | 
| :--------------------- | :--------- | :--------- | 
| `alcohol`              | 0.49       | Positiva   | 
| `volatile acidity`     | -0.39      | Negativa   | 
| `sulphates`            | 0.38       | Positiva   | 
| `citric acid`          | 0.24       | Positiva   | 

![Matriz de Correlação](./figuras/02_matriz_correlacao.png)

O **teor alcoólico (`alcohol`)** é o fator com a correlação positiva mais forte, sugerindo que vinhos de maior qualidade tendem a ser mais alcoólicos. Por outro lado, a **acidez volátil (`volatile acidity`)**, associada a odores de vinagre, tem a correlação negativa mais forte, o que é esperado.

### 3.3. Características por Categoria de Qualidade

Os boxplots confirmam visualmente as tendências observadas nas correlações. Vinhos de alta qualidade consistentemente apresentam maior teor alcoólico, mais sulfatos e menor acidez volátil.

![Boxplots por Categoria](./figuras/03_boxplots_por_categoria.png)

## 4. Modelagem Preditiva

Um modelo `RandomForestClassifier` foi treinado para prever a `quality_category` com base nas features físico-químicas.

- **Acurácia:** O modelo alcançou uma acurácia de **86.89%** no conjunto de teste.
- **Importância das Features:** As features mais importantes para o modelo, em ordem, foram:
  1. `alcohol`
  2. `sulphates`
  3. `volatile acidity`
  4. `density`
  5. `total sulfur dioxide`

Esses resultados estão alinhados com a análise de correlação, reforçando que o álcool, os sulfatos e a acidez volátil são os principais preditores da qualidade do vinho neste dataset.

## 5. Conclusão

O pipeline desenvolvido foi capaz de processar os dados brutos, extrair insights relevantes e treinar um modelo preditivo com desempenho razoável. A análise confirmou que o **teor alcoólico é o principal indicador positivo de qualidade**, enquanto a **acidez volátil é o principal indicador negativo**.

O projeto demonstrou a importância de um fluxo de trabalho estruturado, desde a limpeza dos dados até a validação por meio de testes automatizados, resultando em um artefato de análise de dados robusto e reprodutível.
