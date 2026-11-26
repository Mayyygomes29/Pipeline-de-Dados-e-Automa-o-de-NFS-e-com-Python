from datetime import datetime
import json
import os
import time
from dotenv import load_dotenv
import pandas as pd
import requests
from pathlib import Path
import xml.etree.ElementTree as ET


BASE_DIR = Path(__file__).resolve().parent.parent
ARQUIVOS_DIR = BASE_DIR / "arquivos"
ARQUIVO_JSON = ARQUIVOS_DIR / "teste_api.json"
ARQUIVO_EXCEL = "C:/Users/MayaraGomesSilva/OneDrive - Opalus - Ativos em saúde/Shortcuts/Ciclo da Receita - CONTROLE CR/CR - Notas Fiscais - 2026.xlsx"


#ONDRIVE = "C:/Users/MayaraGomesSilva/OneDrive - Opalus - Ativos em saúde/Shortcuts/Ciclo da Receita - CONTROLE CR/CR - Notas Fiscais - 2026.xlsx"
BASE_URL = "https://api.arquivei.com.br/v1/dfe/nfse"

load_dotenv()


headers = {
    "X-API-ID": os.getenv("QIVE_API_ID"),
    "X-API-KEY": os.getenv("QIVE_API_KEY"),
    "X-Use-ApiGateway": "always",
    "Content-Type": "application/json",
}

hoje = datetime.today()
hoje = str(hoje)

body = {
    "Filters": {
       
        "emissionDate": {
                        "From": "2026-01-01",
                        "To": hoje

    },
        "OwnerRoles": ["emitter"],
    }
    
}


#Faz a leitura do json 
def carregar_json_local():
    if not ARQUIVO_JSON.exists():
        return None

    try:
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except (json.JSONDecodeError, OSError):
        return None


#salva json 
def salvar_json(dados):
    ARQUIVOS_DIR.mkdir(parents=True, exist_ok=True)

    arquivo_temporario = ARQUIVO_JSON.with_suffix(".tmp")

    with open(arquivo_temporario, "w", encoding="utf-8") as arquivo:
        json.dump(
            dados,
            arquivo,
            ensure_ascii=False
        )

    arquivo_temporario.replace(ARQUIVO_JSON)


#CONECTANDO API, TEM CACHE E NÃO SALVA ID'S DUPLICADOS
def conectando_api(atualizar=False, ttl=600):

    #Verifica se existe cache local
    if ARQUIVO_JSON.exists() and not atualizar:
        idade = time.time() - ARQUIVO_JSON.stat().st_mtime

        if idade < ttl:
            print("Utilizando JSON local...")
            return carregar_json_local()

    print("Consultando API Qive...")

    dados_antigos = carregar_json_local() or []


    todas = []
    pagina = 1
    proximo_token = None

    try:
        with requests.Session() as session:

            while True:

                payload = body.copy()

                if proximo_token:
                    payload["paginator"] = proximo_token

                response = session.post(
                    BASE_URL,
                    headers=headers,
                    json=payload,
                    timeout=(10, 60)
                )

                print("Concluído o acesso")

                response.raise_for_status()
                resposta = response.json()

                dados = resposta.get("nfses", [])

                if not dados:
                    break

                todas.extend(dados)

                print(
                    f"Página {pagina}: {len(dados)} notas "
                    f"| Total: {len(todas)}"
                )

                proximo_token = resposta.get("paginator")

                if not proximo_token:
                    break

                pagina += 1

        #Atualiza os registros sem duplicar IDs
        notas_unicas = {}

        for nota in dados_antigos + todas:

            identificador = nota.get("id")

            if identificador is not None:
                notas_unicas[str(identificador)] = nota

        # Preserva registros sem ID
        sem_id = [
            nota for nota in dados_antigos + todas
            if nota.get("id") is None
        ]

        dados_finais = list(notas_unicas.values()) + sem_id

        #Salva somente depois de concluir a consulta
        salvar_json(dados_finais)

        print("JSON atualizado!")
        print("Total de notas:", len(dados_finais))
        
        return dados_finais

    except (requests.exceptions.RequestException, ValueError) as erro:

        print("Erro na API:", erro)

        # Se a API falhar, utiliza o último cache disponível
        if dados_antigos:
            print("Utilizando dados antigos do JSON.")
            return dados_antigos

        return None


#Lê arquivo excel do serviço controlado
def lendo_arquivo_excel():
    df_cr = pd.read_excel(ARQUIVO_EXCEL,sheet_name='UNIFICADO',dtype={'NF': 'string'}) 
    df_copia = df_cr.copy()
    df_copia = df_copia[df_copia['DATA'] >= '2026/01/01']
    df = df_copia.to_excel('arquivos/CR -NF 2026.xlsx')
    return df_copia







