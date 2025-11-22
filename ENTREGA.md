# Documento de Entrega - Mini-Projeto de Pipeline de Dados

**Trilha:** Python  
**Autor:** Data Pipeline Project  
**Data:** 21 de Novembro de 2025

## ✅ Checklist de Entrega

### Estrutura do Projeto

- [x] `README.md` completo com objetivo, fonte de dados, instruções de reprodução, artefatos e limitações
- [x] `LICENSE` (MIT License)
- [x] `data/raw/` contendo dataset original (`winequality-red.csv`)
- [x] `data/processed/` contendo dados processados (Parquet e CSV)
- [x] `src/` com código do pipeline (`pipeline.py`, `eda.py`)
- [x] `tests/` com testes automatizados (`test_pipeline.py`)
- [x] `reports/` com relatório técnico e figuras
- [x] `reports/figuras/` com ≥4 gráficos exportados (PNG)
- [x] `.gitignore` apropriado para Python

### Código e Pipeline

- [x] Python 3.11 (compatível com 3.10+)
- [x] Funções puras para cada etapa: `carregar()`, `limpar()`, `engenharia()`, `visualizar()`, `modelar()`, `exportar()`
- [x] Exportação para Parquet em `data/processed/`
- [x] Leitura de volta do Parquet como validação
- [x] Log básico e tratamento de erros com mensagens claras
- [x] Comando único de execução: `python src/pipeline.py` ou `./run_pipeline.sh`

### Análise de Dados

- [x] Diagnóstico completo (duplicatas, ausentes, tipos, outliers)
- [x] Limpeza de dados (240 duplicatas removidas, 142 outliers extremos removidos)
- [x] Engenharia de features (4 novas variáveis criadas)
- [x] EDA com estatísticas descritivas (`reports/eda_statistics.json`)
- [x] ≥4 gráficos relevantes (distribuição, correlação, boxplots, pairplot)
- [x] Modelo simples (Random Forest com 86.89% de acurácia)

### Testes

- [x] ≥2 testes automatizados (19 testes implementados)
- [x] Testes de unidade (transformações individuais)
- [x] Testes de integração (pipeline completo em amostra pequena)
- [x] Teste de determinismo (mesma entrada = mesma saída)
- [x] Todos os testes passando (19/19)

### Ambiente e Reprodutibilidade

- [x] `requirements.txt` com versões fixas
- [x] Instruções claras de setup no README
- [x] Checksum SHA-256 do dataset original
- [x] Script de execução automatizada (`run_pipeline.sh`)

### Documentação

- [x] `README.md` estruturado conforme especificação
- [x] `reports/relatorio.md` com decisões, metodologia e limitações
- [x] Docstrings em todas as funções
- [x] Comentários explicativos no código

## 📊 Resultados Principais

- **Dataset processado:** 1217 amostras (após remoção de 240 duplicatas e 142 outliers)
- **Features criadas:** 4 novas variáveis (`total_acidity`, `sulfur_ratio`, `quality_category`, `alcohol_density_ratio`)
- **Acurácia do modelo:** 86.89% na predição de categoria de qualidade
- **Principal insight:** Teor alcoólico é o fator mais importante para qualidade (correlação de 0.49)

## 📦 Arquivo de Entrega

O projeto completo está compactado em: **`data-pipeline-project.zip`** (809 KB)

## 🚀 Como Executar

```bash
# Descompactar
unzip data-pipeline-project.zip
cd data-pipeline-project

# Instalar dependências
pip install -r requirements.txt

# Executar pipeline completo
python src/pipeline.py

# Ou usar o script automatizado
./run_pipeline.sh

# Executar testes
pytest -v
```

## 📈 Artefatos Gerados

1. **Dados processados:**
   - `data/processed/wine_quality_processed.parquet` (52 KB)
   - `data/processed/wine_quality_processed.csv` (131 KB)

2. **Visualizações:**
   - `reports/figuras/01_distribuicao_qualidade.png`
   - `reports/figuras/02_matriz_correlacao.png`
   - `reports/figuras/03_boxplots_por_categoria.png`
   - `reports/figuras/04_pairplot_features.png`

3. **Relatórios:**
   - `reports/relatorio.md` (relatório técnico completo)
   - `reports/eda_statistics.json` (estatísticas em formato JSON)

## 🔬 Testes Implementados

- **TestCarregar:** 2 testes (arquivo existente, arquivo inexistente)
- **TestDiagnosticar:** 2 testes (retorno de dict, shape correto)
- **TestLimpar:** 3 testes (duplicatas, colunas, valores ausentes)
- **TestEngenharia:** 4 testes (features criadas, cálculos, categorias, preservação)
- **TestExportarValidar:** 3 testes (criação de arquivos, validação, preservação)
- **TestIntegracaoPipeline:** 2 testes (pipeline completo, determinismo)
- **TestTransformacoes:** 3 testes (valores infinitos, positividade, cobertura)

**Total:** 19 testes, todos passando ✅

## 📝 Observações Finais

Este projeto demonstra um pipeline de dados completo e profissional, seguindo as melhores práticas de engenharia de software e ciência de dados. O código é modular, testável e totalmente reprodutível, pronto para ser executado em qualquer máquina com Python 3.10+ instalado.
