import pandas as pd

def soma_de_cada_arquivo(df):
    ambos = (df['_merge'] == 'AMBOS').sum()
    api = (df['_merge'] == 'API').sum()
    cr = (df['_merge'] == 'MANUAL').sum()

    return {
        'ambos': ambos,
        'api': api,
        'cr': cr
    }


def filtrando_filial(df):
    return {filial: grupo
        for filial, grupo in df.groupby("FILIAL")
    }


def obter_filial(filiais, nome):
    return filiais.get(nome)


def filtrando_divergente(df):
    dados = {filial: grupo
           for filial, grupo in df.groupby('DIVERGENTE')
           }

    return dados
