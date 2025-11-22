"""
Pipeline de Análise de Qualidade de Vinhos Tintos
==================================================

Este módulo implementa um pipeline completo e reprodutível para análise
de dados de qualidade de vinhos tintos, incluindo:
- Carregamento de dados brutos
- Limpeza e validação
- Engenharia de features
- Análise exploratória de dados (EDA)
- Modelagem preditiva simples
- Exportação de resultados

Autor: Data Pipeline Project
Data: 2025-11-21
"""

import logging
import sys
from pathlib import Path
from typing import Tuple, Dict, Any

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def carregar(caminho: str) -> pd.DataFrame:
    """
    Carrega dados brutos do arquivo CSV.
    
    Args:
        caminho: Caminho para o arquivo CSV de entrada
        
    Returns:
        DataFrame com os dados brutos
        
    Raises:
        FileNotFoundError: Se o arquivo não existir
        pd.errors.EmptyDataError: Se o arquivo estiver vazio
    """
    logger.info(f"Carregando dados de: {caminho}")
    
    try:
        # Dataset usa ponto-e-vírgula como separador
        df = pd.read_csv(caminho, sep=';')
        logger.info(f"Dados carregados: {df.shape[0]} linhas, {df.shape[1]} colunas")
        return df
    except FileNotFoundError:
        logger.error(f"Arquivo não encontrado: {caminho}")
        raise
    except pd.errors.EmptyDataError:
        logger.error(f"Arquivo vazio: {caminho}")
        raise
    except Exception as e:
        logger.error(f"Erro ao carregar dados: {str(e)}")
        raise


def diagnosticar(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Realiza diagnóstico completo dos dados.
    
    Args:
        df: DataFrame a ser diagnosticado
        
    Returns:
        Dicionário com estatísticas de diagnóstico
    """
    logger.info("Realizando diagnóstico dos dados...")
    
    diagnostico = {
        'shape': df.shape,
        'duplicatas': df.duplicated().sum(),
        'valores_ausentes': df.isnull().sum().to_dict(),
        'tipos_dados': df.dtypes.to_dict(),
        'estatisticas': df.describe().to_dict()
    }
    
    logger.info(f"Duplicatas encontradas: {diagnostico['duplicatas']}")
    logger.info(f"Total de valores ausentes: {sum(diagnostico['valores_ausentes'].values())}")
    
    return diagnostico


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpa e valida os dados.
    
    Operações realizadas:
    - Remove duplicatas
    - Trata valores ausentes
    - Valida tipos de dados
    - Remove outliers extremos
    
    Args:
        df: DataFrame bruto
        
    Returns:
        DataFrame limpo
    """
    logger.info("Iniciando limpeza dos dados...")
    
    df_limpo = df.copy()
    
    # Remover duplicatas
    linhas_antes = len(df_limpo)
    df_limpo = df_limpo.drop_duplicates()
    duplicatas_removidas = linhas_antes - len(df_limpo)
    if duplicatas_removidas > 0:
        logger.info(f"Duplicatas removidas: {duplicatas_removidas}")
    
    # Verificar valores ausentes
    valores_ausentes = df_limpo.isnull().sum().sum()
    if valores_ausentes > 0:
        logger.warning(f"Valores ausentes encontrados: {valores_ausentes}")
        # Para este dataset, remover linhas com NaN
        df_limpo = df_limpo.dropna()
        logger.info(f"Linhas com valores ausentes removidas")
    
    # Validar tipos de dados - todas colunas exceto 'quality' devem ser numéricas
    colunas_numericas = df_limpo.columns.drop('quality')
    for col in colunas_numericas:
        if not pd.api.types.is_numeric_dtype(df_limpo[col]):
            logger.warning(f"Coluna {col} não é numérica, convertendo...")
            df_limpo[col] = pd.to_numeric(df_limpo[col], errors='coerce')
    
    # Remover outliers extremos usando IQR (apenas valores muito extremos)
    linhas_antes = len(df_limpo)
    for col in colunas_numericas:
        Q1 = df_limpo[col].quantile(0.25)
        Q3 = df_limpo[col].quantile(0.75)
        IQR = Q3 - Q1
        # Usar fator 3.0 (ao invés de 1.5) para manter mais dados
        limite_inferior = Q1 - 3.0 * IQR
        limite_superior = Q3 + 3.0 * IQR
        df_limpo = df_limpo[
            (df_limpo[col] >= limite_inferior) & 
            (df_limpo[col] <= limite_superior)
        ]
    
    outliers_removidos = linhas_antes - len(df_limpo)
    if outliers_removidos > 0:
        logger.info(f"Outliers extremos removidos: {outliers_removidos}")
    
    logger.info(f"Limpeza concluída. Linhas finais: {len(df_limpo)}")
    return df_limpo


def engenharia(df: pd.DataFrame) -> pd.DataFrame:
    """
    Realiza engenharia de features.
    
    Cria novas variáveis derivadas:
    - total_acidity: acidez total (fixed + volatile)
    - sulfur_ratio: razão entre SO2 livre e total
    - quality_category: categorização da qualidade (baixa/média/alta)
    - alcohol_density_ratio: razão álcool/densidade
    
    Args:
        df: DataFrame limpo
        
    Returns:
        DataFrame com novas features
    """
    logger.info("Realizando engenharia de features...")
    
    df_eng = df.copy()
    
    # Feature 1: Acidez total
    df_eng['total_acidity'] = df_eng['fixed acidity'] + df_eng['volatile acidity']
    
    # Feature 2: Razão de sulfatos
    df_eng['sulfur_ratio'] = df_eng['free sulfur dioxide'] / (df_eng['total sulfur dioxide'] + 1e-6)
    
    # Feature 3: Categorização de qualidade
    def categorizar_qualidade(quality):
        if quality <= 4:
            return 'baixa'
        elif quality <= 6:
            return 'média'
        else:
            return 'alta'
    
    df_eng['quality_category'] = df_eng['quality'].apply(categorizar_qualidade)
    
    # Feature 4: Razão álcool/densidade
    df_eng['alcohol_density_ratio'] = df_eng['alcohol'] / df_eng['density']
    
    logger.info(f"Features criadas: total_acidity, sulfur_ratio, quality_category, alcohol_density_ratio")
    
    return df_eng


def visualizar(df: pd.DataFrame, diretorio_saida: str) -> None:
    """
    Gera visualizações para análise exploratória.
    
    Gráficos gerados:
    1. Distribuição de qualidade
    2. Matriz de correlação
    3. Boxplots de features por categoria de qualidade
    4. Pairplot de features principais
    
    Args:
        df: DataFrame processado
        diretorio_saida: Diretório para salvar as figuras
    """
    logger.info("Gerando visualizações...")
    
    output_dir = Path(diretorio_saida)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Configurar estilo
    sns.set_style("whitegrid")
    plt.rcParams['figure.dpi'] = 100
    
    # 1. Distribuição de qualidade
    fig, ax = plt.subplots(figsize=(10, 6))
    df['quality'].value_counts().sort_index().plot(kind='bar', ax=ax, color='steelblue')
    ax.set_title('Distribuição de Qualidade dos Vinhos', fontsize=14, fontweight='bold')
    ax.set_xlabel('Qualidade', fontsize=12)
    ax.set_ylabel('Frequência', fontsize=12)
    ax.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / '01_distribuicao_qualidade.png', bbox_inches='tight')
    plt.close()
    logger.info("Gráfico 1 salvo: distribuição de qualidade")
    
    # 2. Matriz de correlação
    fig, ax = plt.subplots(figsize=(12, 10))
    colunas_numericas = df.select_dtypes(include=[np.number]).columns
    corr_matrix = df[colunas_numericas].corr()
    sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                center=0, ax=ax, square=True, linewidths=0.5)
    ax.set_title('Matriz de Correlação das Variáveis', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_dir / '02_matriz_correlacao.png', bbox_inches='tight')
    plt.close()
    logger.info("Gráfico 2 salvo: matriz de correlação")
    
    # 3. Boxplots de features principais por categoria
    features_principais = ['alcohol', 'volatile acidity', 'sulphates', 'citric acid']
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.ravel()
    
    for idx, feature in enumerate(features_principais):
        sns.boxplot(data=df, x='quality_category', y=feature, 
                   order=['baixa', 'média', 'alta'], ax=axes[idx],
                   palette='Set2')
        axes[idx].set_title(f'{feature.title()} por Categoria de Qualidade', 
                           fontsize=11, fontweight='bold')
        axes[idx].set_xlabel('Categoria de Qualidade', fontsize=10)
        axes[idx].set_ylabel(feature.title(), fontsize=10)
    
    plt.tight_layout()
    plt.savefig(output_dir / '03_boxplots_por_categoria.png', bbox_inches='tight')
    plt.close()
    logger.info("Gráfico 3 salvo: boxplots por categoria")
    
    # 4. Pairplot de features selecionadas
    features_pairplot = ['alcohol', 'volatile acidity', 'sulphates', 'quality']
    pairplot_data = df[features_pairplot + ['quality_category']]
    
    g = sns.pairplot(pairplot_data, hue='quality_category', 
                     hue_order=['baixa', 'média', 'alta'],
                     palette='Set1', diag_kind='kde', 
                     plot_kws={'alpha': 0.6, 's': 30})
    g.fig.suptitle('Pairplot de Features Principais', y=1.01, fontsize=14, fontweight='bold')
    plt.savefig(output_dir / '04_pairplot_features.png', bbox_inches='tight')
    plt.close()
    logger.info("Gráfico 4 salvo: pairplot de features")
    
    logger.info(f"Todas as visualizações salvas em: {output_dir}")


def modelar(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Treina modelo simples de classificação.
    
    Usa Random Forest para prever categoria de qualidade.
    
    Args:
        df: DataFrame com features engenheiradas
        
    Returns:
        Dicionário com métricas do modelo
    """
    logger.info("Iniciando modelagem preditiva...")
    
    # Preparar dados
    features = [
        'fixed acidity', 'volatile acidity', 'citric acid', 'residual sugar',
        'chlorides', 'free sulfur dioxide', 'total sulfur dioxide', 'density',
        'pH', 'sulphates', 'alcohol', 'total_acidity', 'sulfur_ratio',
        'alcohol_density_ratio'
    ]
    
    X = df[features]
    y = df['quality_category']
    
    # Split treino/teste
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    logger.info(f"Treino: {len(X_train)} amostras | Teste: {len(X_test)} amostras")
    
    # Treinar modelo
    modelo = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )
    
    modelo.fit(X_train, y_train)
    
    # Avaliar
    y_pred = modelo.predict(X_test)
    acuracia = accuracy_score(y_test, y_pred)
    
    logger.info(f"Acurácia no conjunto de teste: {acuracia:.4f}")
    
    # Relatório de classificação
    relatorio = classification_report(y_test, y_pred, output_dict=True)
    
    # Importância de features
    importancias = pd.DataFrame({
        'feature': features,
        'importancia': modelo.feature_importances_
    }).sort_values('importancia', ascending=False)
    
    resultados = {
        'acuracia': acuracia,
        'relatorio_classificacao': relatorio,
        'importancia_features': importancias.to_dict('records'),
        'matriz_confusao': confusion_matrix(y_test, y_pred).tolist()
    }
    
    logger.info("Modelagem concluída")
    
    return resultados


def exportar(df: pd.DataFrame, caminho_parquet: str, caminho_csv: str) -> None:
    """
    Exporta dados processados em formatos Parquet e CSV.
    
    Args:
        df: DataFrame processado
        caminho_parquet: Caminho de saída para arquivo Parquet
        caminho_csv: Caminho de saída para arquivo CSV
    """
    logger.info("Exportando dados processados...")
    
    # Criar diretórios se não existirem
    Path(caminho_parquet).parent.mkdir(parents=True, exist_ok=True)
    Path(caminho_csv).parent.mkdir(parents=True, exist_ok=True)
    
    # Exportar Parquet
    df.to_parquet(caminho_parquet, index=False, engine='pyarrow', compression='snappy')
    logger.info(f"Parquet exportado: {caminho_parquet}")
    
    # Exportar CSV
    df.to_csv(caminho_csv, index=False)
    logger.info(f"CSV exportado: {caminho_csv}")


def validar_parquet(caminho: str) -> bool:
    """
    Valida que o arquivo Parquet pode ser lido corretamente.
    
    Args:
        caminho: Caminho do arquivo Parquet
        
    Returns:
        True se válido, False caso contrário
    """
    logger.info(f"Validando arquivo Parquet: {caminho}")
    
    try:
        df_validacao = pd.read_parquet(caminho)
        logger.info(f"Validação OK: {df_validacao.shape[0]} linhas, {df_validacao.shape[1]} colunas")
        return True
    except Exception as e:
        logger.error(f"Erro na validação: {str(e)}")
        return False


def executar_pipeline(caminho_entrada: str, diretorio_saida: str, diretorio_figuras: str) -> None:
    """
    Executa pipeline completo de processamento.
    
    Args:
        caminho_entrada: Caminho do arquivo CSV bruto
        diretorio_saida: Diretório para dados processados
        diretorio_figuras: Diretório para figuras
    """
    logger.info("=" * 80)
    logger.info("INICIANDO PIPELINE DE ANÁLISE DE QUALIDADE DE VINHOS")
    logger.info("=" * 80)
    
    try:
        # 1. Carregar
        df_bruto = carregar(caminho_entrada)
        
        # 2. Diagnosticar
        diagnostico = diagnosticar(df_bruto)
        
        # 3. Limpar
        df_limpo = limpar(df_bruto)
        
        # 4. Engenharia de features
        df_processado = engenharia(df_limpo)
        
        # 5. Visualizar
        visualizar(df_processado, diretorio_figuras)
        
        # 6. Modelar
        resultados_modelo = modelar(df_processado)
        
        # 7. Exportar
        caminho_parquet = f"{diretorio_saida}/wine_quality_processed.parquet"
        caminho_csv = f"{diretorio_saida}/wine_quality_processed.csv"
        exportar(df_processado, caminho_parquet, caminho_csv)
        
        # 8. Validar
        validacao_ok = validar_parquet(caminho_parquet)
        
        if validacao_ok:
            logger.info("=" * 80)
            logger.info("PIPELINE CONCLUÍDO COM SUCESSO")
            logger.info("=" * 80)
        else:
            logger.error("Pipeline concluído com erros na validação")
            
    except Exception as e:
        logger.error(f"Erro crítico no pipeline: {str(e)}")
        raise


if __name__ == "__main__":
    # Configuração de caminhos
    PROJETO_DIR = Path(__file__).parent.parent
    CAMINHO_ENTRADA = PROJETO_DIR / "data" / "raw" / "winequality-red.csv"
    DIRETORIO_SAIDA = PROJETO_DIR / "data" / "processed"
    DIRETORIO_FIGURAS = PROJETO_DIR / "reports" / "figuras"
    
    # Executar pipeline
    executar_pipeline(
        str(CAMINHO_ENTRADA),
        str(DIRETORIO_SAIDA),
        str(DIRETORIO_FIGURAS)
    )
