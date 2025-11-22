#!/bin/bash
# Script para executar o pipeline completo de análise de qualidade de vinhos
# Autor: Data Pipeline Project
# Data: 2025-11-21

set -e  # Parar em caso de erro

echo "=========================================="
echo "Pipeline de Análise de Qualidade de Vinhos"
echo "=========================================="
echo ""

# Verificar se Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "ERRO: Python 3 não encontrado. Por favor, instale Python 3.10+"
    exit 1
fi

# Verificar se as dependências estão instaladas
echo "[1/3] Verificando dependências..."
python3 -c "import pandas, pyarrow, matplotlib, seaborn, sklearn, pytest" 2>/dev/null || {
    echo "Algumas dependências não estão instaladas."
    echo "Instalando dependências do requirements.txt..."
    pip install -r requirements.txt
}

# Executar o pipeline
echo ""
echo "[2/3] Executando pipeline de dados..."
python3 src/pipeline.py

# Executar testes
echo ""
echo "[3/3] Executando testes automatizados..."
pytest tests/ -v --tb=short

echo ""
echo "=========================================="
echo "Pipeline concluído com sucesso!"
echo "=========================================="
echo ""
echo "Artefatos gerados:"
echo "  - data/processed/wine_quality_processed.parquet"
echo "  - data/processed/wine_quality_processed.csv"
echo "  - reports/figuras/*.png (4 gráficos)"
echo "  - reports/eda_statistics.json"
echo ""
echo "Consulte README.md e reports/relatorio.md para mais informações."
