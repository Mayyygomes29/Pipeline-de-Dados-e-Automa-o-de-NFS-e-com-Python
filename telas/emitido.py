import pandas as pd

from src.metricas import obter_filial
import streamlit as st
from pathlib import Path
from main import main

BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVO_JSON = BASE_DIR / "arquivos" / "teste_api.json"
ARQUIVO_EXCEL = BASE_DIR / "arquivos" / "CR -NF 2026.xlsx"
LOGO = BASE_DIR / "img" / "LOGO OPALUS 1.svg"

# CARREGAMENTO COM CACHE
@st.cache_data(max_entries=1,show_spinner="Carregando dados...")
def carregar_dados(versao_json, versao_excel):
    return main()

# VERIFICA SE OS ARQUIVOS EXISTEM
if not ARQUIVO_JSON.exists():
    st.error("Arquivo resposta_api.json não encontrado.")
    st.stop()

if not ARQUIVO_EXCEL.exists():
    st.error("Arquivo Excel não encontrado.")
    st.stop()


# CARREGA OS DADOS
RESULTADO = carregar_dados(
    ARQUIVO_JSON.stat().st_mtime_ns,
    ARQUIVO_EXCEL.stat().st_mtime_ns
)


MERGE = RESULTADO['merge']
METRICA = RESULTADO['metricas']
AGRUPAR_FILIAL = RESULTADO['agrupando']
DIVERGENTE = RESULTADO['divergente']
COLUNAS = [
    'FILIAL',
    'NF',
    'BRUTO',
    'EMPRESA_API',
    'DATA_API',
    'ISS_API',
    'IR_API',
    'PIS_API',
    'COFINS_API',
    'CSLL_API',
    'VALOR LÍQUIDO_API',
    'EMPRESA_MANUAL',
    'DATA_MANUAL',
    'ISS_MANUAL',
    'IR_MANUAL',
    'PIS_MANUAL',
    'COFINS_MANUAL',
    'CSLL_MANUAL',
    'VALOR LÍQUIDO_MANUAL',
    'CNPJ FILIAL',
    'NFSESUBSTITUIDA',
    '_merge'
]


def filtro_pagina_inicial():
    col1, col2, col3 = st.columns(3)
    col4, col5, col6 = st.columns(3)

    with col1:
        selecao_filial = st.selectbox(
            "***FILIAL:***",
            options=MERGE['FILIAL'].dropna().unique().tolist(),
            index=None,
            placeholder="Todas as filiais",
            key="filtro_filial_home"
        )

    with col2:
        pesquisa_nf = st.text_input(
            "***NF:***",
            placeholder="Digite o número da NF...",
            key="pesquisa_nf_home"
        )

    with col3:
        selecao_status = st.selectbox(
            '***FONTE DE DADOS:***',
            options= MERGE['_merge'].dropna().unique().tolist(),
            index= None,
            placeholder= "Origem da informação",
            key='filtro_origem_de_dados'
        )
    
    with col4: 
        pesquisa_valor_bruto = st.text_input(
                    "***VALOR:***",
                    placeholder="Digite o valor bruto...",
                    key="pesquisa_valor_bruto_home"
                )

    with col5:
        selecao_empresas=  st.text_input(
                    "***EMPRESA:***",
                    placeholder="Digite o nome da empresa...",
                    key="pesquisa_empresas_home"
                )
        
    with col6:
        selecao_data = st.date_input(
                        "***DATA:***",
                        value=None,
                        format="DD/MM/YYYY",
                        key="filtro_data_home"
                    )
                        
    dados = MERGE.copy()

    # FILTRO DE FILIAL
    if selecao_filial is not None:
       dados = obter_filial(
                   AGRUPAR_FILIAL,
                   selecao_filial
               ).copy()


    #FILTRO DE STATUS
    if selecao_status is not None:
        dados = dados[
        dados['_merge'].astype("string").str.strip()
            == str(selecao_status).strip()
                ].copy()

        
    # FILTRO DE NF EXATA
    if pesquisa_nf.strip():
        dados = dados[
            dados['NF'].astype("string").str.strip()
            == pesquisa_nf.strip()
        ].copy()


    #FILTRANDO PELO VALOR BRUTO
    if pesquisa_valor_bruto.strip():
        valor_busca = pesquisa_valor_bruto.strip()
        valor_busca = valor_busca.replace('.', '').replace(',', '.')
        valor_busca = float(valor_busca)
        dados = dados[
            pd.to_numeric(dados['BRUTO'], errors='coerce').round(2)
            == round(valor_busca, 2)
        ].copy() 


   # FILTRO DE EMPRESA
    if selecao_empresas is not None:
        busca = selecao_empresas.strip()

        dados = dados[
            dados['EMPRESA_API'].astype("string").str.contains(busca, case=False, na=False)
            |
            dados['EMPRESA_MANUAL'].astype("string").str.contains(busca, case=False, na=False)
        ].copy()


    # FILTRO DE DATA
    if selecao_data:
        data_busca = pd.Timestamp(selecao_data)
        dados = dados[
            (dados['DATA_API'].dt.date == selecao_data)
            |
            (dados['DATA_MANUAL'].dt.date == selecao_data)
        ].copy()


    dados = dados[COLUNAS].copy()

    st.caption(f"Total de registros encontrados: {len(dados)}")

    # CONFIGURAÇÃO DE FORMATAÇÃO BRASILEIRA
    configuracao_colunas = {
        'DATA_API': st.column_config.DateColumn(
            'DATA_API',
            format='DD/MM/YYYY'
        ),
        'DATA_MANUAL': st.column_config.DateColumn(
            'DATA_MANUAL',
            format='DD/MM/YYYY'
        )
    }

    # FORMATAÇÃO DAS COLUNAS NUMÉRICAS
    colunas_numericas = [
        'BRUTO',
        'ISS_API', 'IR_API', 'PIS_API', 'COFINS_API',
        'CSLL_API', 'VALOR LÍQUIDO_API',
        'ISS_MANUAL', 'IR_MANUAL', 'PIS_MANUAL',
        'COFINS_MANUAL', 'CSLL_MANUAL',
        'VALOR LÍQUIDO_MANUAL'
    ]

    for coluna in colunas_numericas:
        if coluna in dados.columns:
            configuracao_colunas[coluna] = st.column_config.NumberColumn(
                coluna,
                format="localized"
            )

    st.dataframe(
        dados,
        column_config=configuracao_colunas,
        hide_index=True,
        width="stretch",
        selection_mode=["multi-row", "multi-column"]
    )



def pagina_inicial():
    st.logo(LOGO, size="large")
    with st.container(width=1920):
        st.title("***NF's EMITIDAS***", text_alignment='center')
        st.space('medium')

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                label='***API***',
                value=METRICA['api'],
                border=True,
                format="compact"
            )

        with col2:
            st.metric(
                label='***AMBOS***',
                value=METRICA['ambos'],
                border=True,
                format="compact"
            )

        with col3:
            st.metric(
                label='***MANUAL***',
                value=METRICA['cr'],
                border=True,
                format="compact"
            )

        st.space('medium')

        filtro_pagina_inicial()


# Executa a página inicial
pagina_inicial()
