from pathlib import Path
import sys
from src.join_tabelas import join_entre_tabelas
from src.metricas import metricas, filtrando_filial, filtrando_divergente
from src.conexao import lendo_arquivo_excel
from src.tratando_dados import (exportando_excel, transformando_json_em_dataframe, descodificando_xml,lendo_xml,
                                tratando_df, alterando_tipo_dados,padronização_filial_api,
                                excluindo_colunas_manual,padronizacao_filial_manual, padronizando_merge_fonte_de_dados, exportando_excel)


BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))



def main():
    #TRATANDO API
    df_xml = transformando_json_em_dataframe()
    descodificado = descodificando_xml(df_xml)
    lendo = lendo_xml(descodificado) 
    tratando = tratando_df(lendo, 'FILIAL', renomear={
                'Numero': 'NF',
                'RazaoSocial': 'EMPRESA',
                'ValorIss': 'ISS',
                'DataEmissao': 'DATA',
                'ValorLiquidoNfse': 'VALOR LÍQUIDO',
                'ValorIr': 'IR',
                'ValorCofins': 'COFINS',
                'ValorCsll': 'CSLL',
                'ValorInss': 'INSS',
                'ValorPis': 'PIS',
                'ValorServicos': 'BRUTO'
            },remover=[
                'Endereco', 'Bairro',
                'CodigoMunicipio', 'Cep', 'Telefone', 'Email',
                'Cnpj','Uf', 'Status',
                'Competencia', 'IssRetido', 'ItemListaServico',
                'CodigoPais', 'ExigibilidadeISS','Discriminacao',
                'MunicipioIncidencia','DescontoIncondicionado',
                'Complemento','RegimeEspecialTributacao','OptanteSimplesNacional','OpSimpNac','IncentivoFiscal',
                'Serie','FILIAL UF','ResponsavelRetencao','CodigoTributacaoMunicipio','Art'

            ], alterar={'RICARDO RODRIGUES E MARENIZIA B. S. RODRIGUES CONSULTORIOS S.A.': 'GERIATRICS',
                                                 'PREMIER RESIDENCE HOSPITAL S/A' : 'PREMIER BROOKLIN',
                                                 'CLINICA BARRA DA TIJUCA LTDA' : 'PREMIER BARRA',
                                                 'CASA GERIATRICA PAISSANDU LTDA': 'PREMIER FLAMENGO',
                                                 'GERIATRICA LEBLON LTDA' : 'PREMIER LEBLON'})
    alterando_dado = alterando_tipo_dados(tratando, {'CNPJ FILIAL': 'string'})
    df_tratado= padronização_filial_api(alterando_dado)

    #TRATANDO CR MANUAL
    lendo_excel = lendo_arquivo_excel()
    excel_manual = excluindo_colunas_manual(lendo_excel)
    padronizando_filial = padronizacao_filial_manual(excel_manual)

    #JOIN DAS TABELAS
    merge_tabelas = join_entre_tabelas(df_tratado, padronizando_filial)
    padronizando = padronizando_merge_fonte_de_dados(merge_tabelas)
    metricas_stremlit = metricas(padronizando)
    agrupando_filial = filtrando_filial(padronizando)
    dados_divergente = filtrando_divergente(padronizando)
    exportando_excel()
    
    return {'merge' : merge_tabelas,
            'metricas':metricas_stremlit,
            'agrupando': agrupando_filial,
            'divergente': dados_divergente}


if __name__ == "__main__":
    main()
