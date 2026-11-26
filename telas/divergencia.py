from pathlib import Path
import streamlit as st
from telas.emitido import carregar_dados

BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVO_JSON = BASE_DIR / "arquivos" / "teste_api.json"
ARQUIVO_EXCEL = BASE_DIR / "arquivos" / "CR -NF 2026.xlsx"

LOGO = BASE_DIR / "img" / "LOGO OPALUS 1.svg"

RESULTADO = carregar_dados(ARQUIVO_JSON, ARQUIVO_EXCEL)
MERGE = RESULTADO['merge']
DADOS = RESULTADO['divergente']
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
    'DIVERGENTE',
    '_merge'
]


def filtro_pagina_inicial():
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        selecao_filial = st.selectbox(
            "***FILIAL:***",
            options=MERGE['FILIAL'].dropna().unique().tolist(),
            index=None,
            placeholder="Todas as filiais",
            key="filtro_filial_divergencia"
        )

    with col2:
        pesquisa_nf = st.text_input(
            "***NF:***",
            placeholder="Digite o número da NF...",
            key="pesquisa_nf_home"
        )

    with col3:
        pesquisa_valor_bruto = st.text_input(
                            "***VALOR:***",
                            placeholder="Digite o valor bruto...",
                            key="pesquisa_valor_bruto_home"
                        )

    with col4:
        selecao_empresas =  st.text_input(
                            "***EMPRESA:***",
                            placeholder="Digite o nome da empresa...",
                            key="pesquisa_empresa_home"
                        )

         
    dados = DADOS[True].copy()

    # FILTRANDO PELA FILIAL
    if selecao_filial is not None:
        dados = dados[
            dados['FILIAL'].astype("string").str.strip()
            == str(selecao_filial).strip()
        ].copy()


    # FILTRANDO PELA NF
    if pesquisa_nf.strip():
        dados = dados[
            dados['NF'].astype("string").str.strip()
            == pesquisa_nf.strip()
        ].copy()


    #FILTRANDO PELO VALOR BRUTO
    if pesquisa_valor_bruto.strip():
                dados = dados[
                    dados['BRUTO'].astype("string") == pesquisa_valor_bruto
                ].copy()


    if selecao_empresas is not None:
            busca = selecao_empresas.strip()
    
            dados = dados[
                dados['EMPRESA_API'].astype("string").str.contains(busca, case=False, na=False)
                |
                dados['EMPRESA_MANUAL'].astype("string").str.contains(busca, case=False, na=False)
            ].copy()


    dados = dados[COLUNAS].copy()

    st.caption(f"Total de notas encontradas: {len(dados)}")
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


def divergente():
    st.logo(LOGO, size="large")
    with st.container(width=1920):
        st.title("***NF's DIVERGENTES***",text_alignment="center")
        st.space('medium')
        filtro_pagina_inicial()


divergente()
