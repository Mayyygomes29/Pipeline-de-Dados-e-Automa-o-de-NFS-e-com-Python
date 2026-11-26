import json
from pathlib import Path 
import pandas as pd
import base64
import xml.etree.ElementTree as ET
from openpyxl import Workbook
from openpyxl.cell import WriteOnlyCell
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.styles import Font, PatternFill, Alignment





BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVOS_DIR = BASE_DIR / "arquivos"
ARQUIVO_JSON = ARQUIVOS_DIR / "teste_api.json"


#transforma o arq json em dataframe, no entanto, os dados ainda estão codificados aqui
def transformando_json_em_dataframe():
    try:
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)

        return pd.DataFrame(dados)

    except (FileNotFoundError, json.JSONDecodeError) as erro:
        print("Erro ao ler o arquivo JSON:", erro)
        return pd.DataFrame()


#descodificando o xml que está vindo como dataframe e retona um df
def descodificando_xml(nota):
    n = nota['xmlAbrasf']
    dados = []
    for key, values in n.items():
        xml_bytes = base64.b64decode(values)
        xml = xml_bytes.decode("utf-8")
        dados.append({
            "id": key,
            "xml": xml
        })
        
    return dados


#lendo o XML e pegando nichos importante e transformando em DataFrame
def lendo_xml(lista_xml):
    todos_dados = []
    for item in lista_xml:
        raiz = ET.fromstring(item["xml"])
        dados = {}

        def buscar_elemento(elemento, caminho):

            atual = elemento

            for nome in caminho:
                atual = next(
                    (filho for filho in atual
                     if filho.tag.split('}')[-1] == nome),
                    None
                )
                if atual is None:
                    return None
            return atual.text.strip() if atual.text and atual.text.strip() else None

        inf_nfse = next(
            (el for el in raiz.iter()
             if el.tag.split('}')[-1] == "InfNfse"),
            None
        )

        dados["IdNfse"] = inf_nfse.attrib.get("Id")
        dados["Numero"] = inf_nfse.find(
            "{http://www.abrasf.org.br/nfse.xsd}Numero"
        ).text

        dados["CodigoVerificacao"] = inf_nfse.find(
            "{http://www.abrasf.org.br/nfse.xsd}CodigoVerificacao"
        ).text
        
        numero_nf = next(
            (el for el in inf_nfse
            if el.tag.split('}')[-1] == "Numero"),
            None
        )

        dados["Numero"] = numero_nf.text.strip() if numero_nf is not None and numero_nf.text else None

        dados["NumeroRPS"] = buscar_elemento(
            inf_nfse,
            ["DeclaracaoPrestacaoServico", "InfDeclaracaoPrestacaoServico",
             "Rps", "IdentificacaoRps", "Numero"]
        )

        for elemento in inf_nfse.iter():
            nome = elemento.tag.split('}')[-1]
            if nome == "Numero":
                continue
            if elemento.text and elemento.text.strip():
                dados[nome] = elemento.text.strip()

        dados["ID_API"] = item["id"]

        raiz = ET.fromstring(item["xml"])
        namespace = {'ns': 'http://www.abrasf.org.br/nfse.xsd'}
        dados['FILIAL'] = raiz.find('.//ns:PrestadorServico/ns:RazaoSocial', namespace).text
        dados['FILIAL UF'] = raiz.find('.//ns:PrestadorServico/ns:Endereco//ns:Uf', namespace).text
        dados['CNPJ FILIAL'] = raiz.find('.//ns:PrestadorServico/ns:IdentificacaoPrestador/ns:CpfCnpj/ns:Cnpj', namespace).text
       
        todos_dados.append(dados)
        
    return pd.DataFrame(todos_dados)


#tratando dataframe
def tratando_df(df,col=None, renomear=None, remover=None, alterar=None):
    try:
        #Renomear colunas
        df = df.rename(columns={
            coluna: novo_nome
            for coluna, novo_nome in renomear.items()
            if coluna in df.columns and novo_nome not in df.columns
        })

        # Substituir valores de uma coluna
        if col in df.columns:
            df[col] = df[col].replace(alterar)

        #Remover colunas
        df = df.drop(
            columns=remover,
            errors='ignore'
        )

        # Remover colunas duplicadas
        df = df.loc[:, ~df.columns.duplicated()]

        #colocando todas as colunas com letra maiuscula
        df.columns = df.columns.str.upper()

        print("Colunas tratadas!")
        return df
    except Exception as e:
        print(f"Erro ao tratar DataFrame: {e}")
        return df


#alterando tipo de dados de uma coluna
def alterando_tipo_dados(df, dados = dict):
    df = df.astype(dados)
    return df


#Faz uma verificação nos cnpj's e retorna o nome correto na filial
def padronização_filial_api(df):
    df.loc[df['CNPJ FILIAL'] == '29366549000186','FILIAL'] = 'PREMIER NITEROI'
    df.loc[df['CNPJ FILIAL'] == '08670584000114', 'FILIAL'] = 'PLENO MATRIZ'
    df.loc[df['CNPJ FILIAL'] == '08670584000467', 'FILIAL'] = 'PLENO BSB'
    df.loc[df['CNPJ FILIAL'] == '08670584001005', 'FILIAL'] = 'PLENO ES'
    df.loc[df['CNPJ FILIAL'] == '08670584000890', 'FILIAL'] = 'PLENO RJ'
    df.loc[df['CNPJ FILIAL'] == '08670584000629', 'FILIAL'] = 'PLENO SP'
    return df


# excluindo colunas da tabela manual 
def excluindo_colunas_manual(df):
    df = df.drop(columns = ['EMP SIMPLE','VALIDACAO','Unnamed: 14','Unnamed: 15'])
    return df


# Padronizando nomes das filiais da tabela excel
def padronizacao_filial_manual(df):
    df['FILIAL'] = df['FILIAL'].replace({'GERIATRICS BARRA':'GERIATRICS', 
                                         'PREMIER NITERÓI' : 'PREMIER NITEROI', 
                                         'PREMIER SP': 'PREMIER BROOKLIN'})
    return df


#padronizando os nomes da _merge
def padronizando_merge_fonte_de_dados(df):
    df['_merge'] = df['_merge'].map({'both':'AMBOS',
                                    'left_only': 'API',
                                    'right_only': 'MANUAL'})


    return df


#exportando excel direto para a pasta do ondrive 
def exportando_excel():
    excel = pd.read_excel('arquivos/join_entre_tabelas.xlsx', dtype={'CODIGOVERIFICACAO': 'string','IDNFSE': 'string',
                                                                        'NF': 'string',
                                                                        'CODIGOVERIFICACAO': 'string',
                                                                        'CPF': 'string',
                                                                        'ID_API': 'string',
                                                                        'CNPJ FILIAL': 'string',
                                                                        'NFSESUBSTITUIDA': 'string'})

    filtrando = {
        filial: grupo
        for filial, grupo in excel.groupby('DIVERGENTE')
    }

    filtrando = filtrando[True].copy()
    filtrando = filtrando.convert_dtypes()


    # Criar arquivo
    wb = Workbook()
    nome_aba = "Divergentes"

    if nome_aba in wb.sheetnames:
        ws = wb[nome_aba]

        # Limpa os dados antigos
        ws.delete_rows(1, ws.max_row)

    else:
        ws = wb.create_sheet(nome_aba)

    # Estilos do cabeçalho
    fonte = Font(bold=True, color="FFFFFF", size=11)

    preenchimento = PatternFill(
        fill_type="solid",
        fgColor="1F4E78"
    )

    alinhamento = Alignment(horizontal="center")

    # Exportar dados
    linhas = dataframe_to_rows(
        filtrando,
        index=False,
        header=True
    )
    for indice, row in enumerate(linhas):
        nova_linha = []

        for coluna, valor in enumerate(row):
            if indice == 0:
                cell = WriteOnlyCell(ws, value=valor)
                cell.font = fonte
                cell.fill = preenchimento
                cell.alignment = alinhamento
            else:
                nome_coluna = filtrando.columns[coluna]
                tipo = filtrando[nome_coluna].dtype

                # Tratar valores nulos
                if pd.isna(valor):
                    valor = None

                elif pd.api.types.is_string_dtype(tipo):
                    valor = str(valor)

                elif pd.api.types.is_integer_dtype(tipo):
                    valor = int(valor)

                elif pd.api.types.is_float_dtype(tipo):
                    valor = float(valor)

                elif pd.api.types.is_bool_dtype(tipo):
                    valor = bool(valor)

                elif pd.api.types.is_datetime64_any_dtype(tipo):
                    valor = pd.Timestamp(valor).to_pydatetime()

                cell = WriteOnlyCell(ws, value=valor)

                # Formatação visual conforme o tipo
                if pd.api.types.is_float_dtype(tipo):
                    cell.number_format = '#,##0.00'

                elif pd.api.types.is_integer_dtype(tipo):
                    cell.number_format = '0'

                elif pd.api.types.is_string_dtype(tipo):
                    cell.number_format = '@'

                elif pd.api.types.is_datetime64_any_dtype(tipo):
                    cell.number_format = 'DD/MM/YYYY'

            nova_linha.append(cell)
        ws.append(nova_linha)

    # Criar tabela estruturada
    ultima_coluna = get_column_letter(len(filtrando.columns))
    ultima_linha = len(filtrando) + 1

    tabela = Table(
        displayName="TabelaDivergencias",
        ref=f"A1:{ultima_coluna}{ultima_linha}"
    )

    estilo = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False
    )

    tabela.tableStyleInfo = estilo

    ws.add_table(tabela)
    wb.save('./arquivos/divergente.xlsx')
    wb.save("C:/Users/MayaraGomesSilva/OneDrive - Opalus - Ativos em saúde/Shortcuts/Ciclo da Receita - CONTROLE CR/CR - NF's DIVERGENTES/NF'S DIVERGENTES.xlsx")
    print("Excel exportado com sucesso!")