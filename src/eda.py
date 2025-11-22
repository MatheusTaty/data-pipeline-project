"""
Análise Exploratória de Dados (EDA) - Qualidade de Vinhos Tintos
================================================================

Script para análise estatística detalhada e geração de relatório EDA.

Autor: Data Pipeline Project
Data: 2025-11-21
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json


def estatisticas_descritivas(df: pd.DataFrame) -> dict:
    """
    Calcula estatísticas descritivas completas.
    
    Args:
        df: DataFrame processado
        
    Returns:
        Dicionário com estatísticas
    """
    stats = {}
    
    # Estatísticas gerais
    stats['shape'] = {
        'linhas': df.shape[0],
        'colunas': df.shape[1]
    }
    
    # Estatísticas numéricas
    colunas_numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    stats['numericas'] = {}
    
    for col in colunas_numericas:
        stats['numericas'][col] = {
            'media': float(df[col].mean()),
            'mediana': float(df[col].median()),
            'desvio_padrao': float(df[col].std()),
            'minimo': float(df[col].min()),
            'maximo': float(df[col].max()),
            'q1': float(df[col].quantile(0.25)),
            'q3': float(df[col].quantile(0.75)),
            'assimetria': float(df[col].skew()),
            'curtose': float(df[col].kurtosis())
        }
    
    # Estatísticas categóricas
    if 'quality_category' in df.columns:
        stats['categoricas'] = {
            'quality_category': df['quality_category'].value_counts().to_dict()
        }
    
    # Correlações mais fortes com qualidade
    if 'quality' in df.columns:
        correlacoes = df[colunas_numericas].corr()['quality'].sort_values(ascending=False)
        stats['correlacoes_quality'] = correlacoes.to_dict()
    
    return stats


def gerar_relatorio_eda(caminho_dados: str, caminho_saida: str) -> None:
    """
    Gera relatório completo de EDA.
    
    Args:
        caminho_dados: Caminho do arquivo Parquet processado
        caminho_saida: Caminho para salvar relatório JSON
    """
    print("Carregando dados processados...")
    df = pd.read_parquet(caminho_dados)
    
    print("Calculando estatísticas descritivas...")
    stats = estatisticas_descritivas(df)
    
    print(f"Salvando relatório em: {caminho_saida}")
    with open(caminho_saida, 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
    
    print("Relatório EDA gerado com sucesso!")
    
    # Imprimir resumo
    print("\n" + "=" * 80)
    print("RESUMO DA ANÁLISE EXPLORATÓRIA")
    print("=" * 80)
    print(f"\nDimensões do dataset: {stats['shape']['linhas']} linhas × {stats['shape']['colunas']} colunas")
    
    print("\nDistribuição de Qualidade:")
    for categoria, count in stats['categoricas']['quality_category'].items():
        print(f"  - {categoria}: {count} vinhos ({count/stats['shape']['linhas']*100:.1f}%)")
    
    print("\nTop 5 Features mais correlacionadas com Qualidade:")
    top_corr = sorted(stats['correlacoes_quality'].items(), 
                     key=lambda x: abs(x[1]), reverse=True)[:6]  # 6 porque quality está incluído
    for feature, corr in top_corr:
        if feature != 'quality':
            print(f"  - {feature}: {corr:.4f}")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    PROJETO_DIR = Path(__file__).parent.parent
    CAMINHO_DADOS = PROJETO_DIR / "data" / "processed" / "wine_quality_processed.parquet"
    CAMINHO_SAIDA = PROJETO_DIR / "reports" / "eda_statistics.json"
    
    gerar_relatorio_eda(str(CAMINHO_DADOS), str(CAMINHO_SAIDA))
