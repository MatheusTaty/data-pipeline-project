"""
Testes Automatizados para Pipeline de Qualidade de Vinhos
==========================================================

Testes unitários e de integração para validar o pipeline.

Autor: Data Pipeline Project
Data: 2025-11-21
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from pipeline import (
    carregar, diagnosticar, limpar, engenharia,
    exportar, validar_parquet
)


# Fixtures
@pytest.fixture
def df_exemplo():
    """Cria DataFrame de exemplo para testes."""
    return pd.DataFrame({
        'fixed acidity': [7.4, 7.8, 7.8, 11.2, 7.4],
        'volatile acidity': [0.70, 0.88, 0.76, 0.28, 0.70],
        'citric acid': [0.00, 0.00, 0.04, 0.56, 0.00],
        'residual sugar': [1.9, 2.6, 2.3, 1.9, 1.9],
        'chlorides': [0.076, 0.098, 0.092, 0.075, 0.076],
        'free sulfur dioxide': [11.0, 25.0, 15.0, 17.0, 11.0],
        'total sulfur dioxide': [34.0, 67.0, 54.0, 60.0, 34.0],
        'density': [0.9978, 0.9968, 0.9970, 0.9980, 0.9978],
        'pH': [3.51, 3.20, 3.26, 3.16, 3.51],
        'sulphates': [0.56, 0.68, 0.65, 0.58, 0.56],
        'alcohol': [9.4, 9.8, 9.8, 9.8, 9.4],
        'quality': [5, 5, 5, 6, 5]
    })


@pytest.fixture
def df_com_duplicatas():
    """Cria DataFrame com duplicatas para teste de limpeza."""
    df = pd.DataFrame({
        'fixed acidity': [7.4, 7.4, 7.8],
        'volatile acidity': [0.70, 0.70, 0.88],
        'citric acid': [0.00, 0.00, 0.00],
        'residual sugar': [1.9, 1.9, 2.6],
        'chlorides': [0.076, 0.076, 0.098],
        'free sulfur dioxide': [11.0, 11.0, 25.0],
        'total sulfur dioxide': [34.0, 34.0, 67.0],
        'density': [0.9978, 0.9978, 0.9968],
        'pH': [3.51, 3.51, 3.20],
        'sulphates': [0.56, 0.56, 0.68],
        'alcohol': [9.4, 9.4, 9.8],
        'quality': [5, 5, 5]
    })
    return df


class TestCarregar:
    """Testes para função carregar()."""
    
    def test_carregar_arquivo_existente(self):
        """Testa carregamento de arquivo existente."""
        caminho = Path(__file__).parent.parent / 'data' / 'raw' / 'winequality-red.csv'
        
        if caminho.exists():
            df = carregar(str(caminho))
            assert isinstance(df, pd.DataFrame)
            assert len(df) > 0
            assert 'quality' in df.columns
        else:
            pytest.skip("Arquivo de dados não encontrado")
    
    def test_carregar_arquivo_inexistente(self):
        """Testa erro ao carregar arquivo inexistente."""
        with pytest.raises(FileNotFoundError):
            carregar('/caminho/inexistente.csv')


class TestDiagnosticar:
    """Testes para função diagnosticar()."""
    
    def test_diagnosticar_retorna_dict(self, df_exemplo):
        """Testa se diagnóstico retorna dicionário."""
        diagnostico = diagnosticar(df_exemplo)
        assert isinstance(diagnostico, dict)
        assert 'shape' in diagnostico
        assert 'duplicatas' in diagnostico
        assert 'valores_ausentes' in diagnostico
    
    def test_diagnosticar_shape_correto(self, df_exemplo):
        """Testa se shape está correto."""
        diagnostico = diagnosticar(df_exemplo)
        assert diagnostico['shape'] == (5, 12)


class TestLimpar:
    """Testes para função limpar()."""
    
    def test_limpar_remove_duplicatas(self, df_com_duplicatas):
        """Testa remoção de duplicatas."""
        df_limpo = limpar(df_com_duplicatas)
        assert len(df_limpo) < len(df_com_duplicatas)
        assert df_limpo.duplicated().sum() == 0
    
    def test_limpar_preserva_colunas(self, df_exemplo):
        """Testa se limpeza preserva colunas."""
        df_limpo = limpar(df_exemplo)
        assert set(df_limpo.columns) == set(df_exemplo.columns)
    
    def test_limpar_sem_valores_ausentes(self, df_exemplo):
        """Testa se dados limpos não têm valores ausentes."""
        df_limpo = limpar(df_exemplo)
        assert df_limpo.isnull().sum().sum() == 0


class TestEngenharia:
    """Testes para função engenharia()."""
    
    def test_engenharia_cria_novas_features(self, df_exemplo):
        """Testa criação de novas features."""
        df_eng = engenharia(df_exemplo)
        
        assert 'total_acidity' in df_eng.columns
        assert 'sulfur_ratio' in df_eng.columns
        assert 'quality_category' in df_eng.columns
        assert 'alcohol_density_ratio' in df_eng.columns
    
    def test_engenharia_total_acidity_correto(self, df_exemplo):
        """Testa cálculo de acidez total."""
        df_eng = engenharia(df_exemplo)
        
        # Verificar primeiro valor
        esperado = df_exemplo.iloc[0]['fixed acidity'] + df_exemplo.iloc[0]['volatile acidity']
        assert abs(df_eng.iloc[0]['total_acidity'] - esperado) < 0.001
    
    def test_engenharia_categorias_qualidade(self, df_exemplo):
        """Testa categorização de qualidade."""
        df_eng = engenharia(df_exemplo)
        
        categorias_validas = {'baixa', 'média', 'alta'}
        assert set(df_eng['quality_category'].unique()).issubset(categorias_validas)
    
    def test_engenharia_preserva_linhas(self, df_exemplo):
        """Testa se engenharia preserva número de linhas."""
        df_eng = engenharia(df_exemplo)
        assert len(df_eng) == len(df_exemplo)


class TestExportarValidar:
    """Testes para funções exportar() e validar_parquet()."""
    
    def test_exportar_cria_arquivos(self, df_exemplo, tmp_path):
        """Testa se exportação cria arquivos."""
        caminho_parquet = tmp_path / "test.parquet"
        caminho_csv = tmp_path / "test.csv"
        
        exportar(df_exemplo, str(caminho_parquet), str(caminho_csv))
        
        assert caminho_parquet.exists()
        assert caminho_csv.exists()
    
    def test_validar_parquet_arquivo_valido(self, df_exemplo, tmp_path):
        """Testa validação de arquivo Parquet válido."""
        caminho_parquet = tmp_path / "test.parquet"
        df_exemplo.to_parquet(caminho_parquet, index=False)
        
        assert validar_parquet(str(caminho_parquet)) is True
    
    def test_exportar_preserva_dados(self, df_exemplo, tmp_path):
        """Testa se dados exportados são idênticos aos originais."""
        caminho_parquet = tmp_path / "test.parquet"
        caminho_csv = tmp_path / "test.csv"
        
        exportar(df_exemplo, str(caminho_parquet), str(caminho_csv))
        
        df_lido = pd.read_parquet(caminho_parquet)
        pd.testing.assert_frame_equal(df_exemplo, df_lido)


class TestIntegracaoPipeline:
    """Testes de integração do pipeline completo."""
    
    def test_pipeline_completo_pequena_amostra(self, df_exemplo):
        """Testa execução do pipeline em amostra pequena."""
        # 1. Diagnosticar
        diagnostico = diagnosticar(df_exemplo)
        assert diagnostico is not None
        
        # 2. Limpar
        df_limpo = limpar(df_exemplo)
        assert len(df_limpo) > 0
        
        # 3. Engenharia
        df_processado = engenharia(df_limpo)
        assert 'total_acidity' in df_processado.columns
        assert 'quality_category' in df_processado.columns
        
        # Verificar integridade final
        assert df_processado.isnull().sum().sum() == 0
        assert len(df_processado) > 0
    
    def test_pipeline_determinismo(self, df_exemplo):
        """Testa se pipeline é determinístico (mesma entrada = mesma saída)."""
        # Executar pipeline duas vezes
        df_limpo1 = limpar(df_exemplo.copy())
        df_processado1 = engenharia(df_limpo1)
        
        df_limpo2 = limpar(df_exemplo.copy())
        df_processado2 = engenharia(df_limpo2)
        
        # Comparar resultados (exceto quality_category que é string)
        colunas_numericas = df_processado1.select_dtypes(include=[np.number]).columns
        pd.testing.assert_frame_equal(
            df_processado1[colunas_numericas],
            df_processado2[colunas_numericas]
        )


class TestTransformacoes:
    """Testes específicos de transformações de dados."""
    
    def test_sulfur_ratio_nao_infinito(self, df_exemplo):
        """Testa se razão de sulfatos não gera valores infinitos."""
        df_eng = engenharia(df_exemplo)
        assert not np.isinf(df_eng['sulfur_ratio']).any()
    
    def test_alcohol_density_ratio_positivo(self, df_exemplo):
        """Testa se razão álcool/densidade é sempre positiva."""
        df_eng = engenharia(df_exemplo)
        assert (df_eng['alcohol_density_ratio'] > 0).all()
    
    def test_categorias_qualidade_cobertura(self):
        """Testa se todas as qualidades possíveis são categorizadas."""
        df_test = pd.DataFrame({
            'fixed acidity': [7.0] * 10,
            'volatile acidity': [0.5] * 10,
            'citric acid': [0.0] * 10,
            'residual sugar': [2.0] * 10,
            'chlorides': [0.08] * 10,
            'free sulfur dioxide': [15.0] * 10,
            'total sulfur dioxide': [50.0] * 10,
            'density': [0.997] * 10,
            'pH': [3.3] * 10,
            'sulphates': [0.6] * 10,
            'alcohol': [10.0] * 10,
            'quality': [3, 4, 5, 6, 7, 8, 3, 5, 6, 7]
        })
        
        df_eng = engenharia(df_test)
        categorias = set(df_eng['quality_category'].unique())
        
        # Deve ter pelo menos 2 categorias diferentes
        assert len(categorias) >= 2
        # Todas devem ser válidas
        assert categorias.issubset({'baixa', 'média', 'alta'})


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
