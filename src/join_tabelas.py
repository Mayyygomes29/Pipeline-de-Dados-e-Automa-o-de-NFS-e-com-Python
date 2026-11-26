from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVOS_DIR = BASE_DIR / "arquivos"
ARQUIVO_EXCEL = ARQUIVOS_DIR / "join_entre_tabelas.xlsx"

#Junção entre as duas tabelas
def join_entre_tabelas(df1, df_cr2):
    try:
        df_cr = df_cr2
        df_api = df1

        colunas_api = ['BRUTO','TOTAL','ISS','IR','PIS','COFINS','CSLL','VALOR LÍQUIDO','BASECALCULO',
            'ALIQUOTA','INSS']

        for coluna in colunas_api:
            if coluna in df_api.columns:
                df_api[coluna] = pd.to_numeric(
                    df_api[coluna].astype('string').str.replace(',', '.', regex=False),
                    errors='coerce'
                ).round(2)

            if coluna in df_cr.columns:
                df_cr[coluna] = pd.to_numeric(
                    df_cr[coluna], errors='coerce'
                ).round(2)

        df_cr['NF'] = df_cr['NF'].astype('string').str.strip()
        df_api['NF'] = df_api['NF'].astype('string').str.strip()

       
        # 6. Comparar as tabelas
        comparacao = pd.merge(
                df_api,
                df_cr,
                on=['NF', 'FILIAL', 'BRUTO'],
                how='outer',
                indicator=True,
                suffixes=('_API', '_MANUAL')
            )

        # Identificar divergências de BRUTO
        divergentes = pd.merge(
                df_api,
                df_cr,
                on=['NF', 'FILIAL'],
                how='inner',
                suffixes=('_API', '_MANUAL')
            )

        comparacao['DATA_MANUAL'] = pd.to_datetime(comparacao['DATA_MANUAL'],errors='coerce')
        comparacao['DATA_API'] = pd.to_datetime(comparacao['DATA_API'],errors='coerce')

        divergentes = divergentes[
        divergentes['BRUTO_API'] != divergentes['BRUTO_MANUAL']]
            
        chaves_divergentes = divergentes[['NF', 'FILIAL']].drop_duplicates()


        df = comparacao.merge(
                chaves_divergentes.assign(DIVERGENTE=True),
                on=['NF', 'FILIAL'],
                how='left'
            )
        
        df.to_excel(ARQUIVO_EXCEL, index=False)
        return df

    except Exception as erro:
        print('Não foi possível unir as duas tabelas:', erro)
        return None