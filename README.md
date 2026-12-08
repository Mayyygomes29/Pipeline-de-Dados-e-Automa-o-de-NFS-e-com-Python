
# Pipeline ETL para Integração e Validação de Dados Fiscais | Python & Engenharia de Dados

## Sobre o projeto

Projeto desenvolvido com Python, com foco em Engenharia de Dados, para automatizar o processo de conferência e identificação de divergências entre Notas Fiscais de Serviço Eletrônicas (NFS-e) e os registros financeiros da planilha de Contas a Receber (CR).

O principal objetivo foi integrar duas fontes de dados distintas: as informações fiscais disponibilizadas pela API REST da Qive e uma planilha Excel de Contas a Receber, armazenada no ambiente corporativo do SharePoint e acessada por meio do OneDrive sincronizado.

A partir da integração dessas fontes, foi desenvolvido um pipeline ETL responsável pela ingestão, transformação, cruzamento e validação dos dados.

Para complementar a solução, também desenvolvi uma aplicação com Streamlit para consultas interativas e análise das divergências identificadas.

## Objetivos

- Automatizar a conferência de notas fiscais entre diferentes fontes de dados.
- Identificar divergências entre os registros da Qive e da planilha de Contas a Receber.
- Reduzir atividades manuais e retrabalho operacional.
- Estruturar um processo de ingestão e transformação de dados.
- Disponibilizar os resultados para consulta e análise.

## Arquitetura da solução

O projeto foi estruturado seguindo os conceitos de ETL (Extract, Transform, Load), separando as etapas de ingestão, processamento e disponibilização dos dados.

## Arquitetura do Pipeline ETL

![Pipeline ETL para Dados Fiscais](Pipeline%20ETL%20para%20Dados%20Fiscais%20%281%29.png)

### 1. Extract — Extração e ingestão

**API REST Qive**
- Consumo de dados fiscais por meio de requisições HTTP.
- Extração das informações de NFS-e.
- Leitura e extração de informações dos documentos XML.

**Planilha Excel de Contas a Receber (CR)**
- Leitura da planilha disponibilizada no ambiente corporativo.
- Acesso pelo diretório do OneDrive sincronizado com o SharePoint.
- Utilização como fonte de dados financeiros para cruzamento com as informações fiscais.

### 2. Consumo da API, armazenamento e agendamento

Separei o consumo da API Qive do processamento principal, criando um módulo independente para realizar as requisições e armazenar os dados extraídos em JSON.

Também implementei logs para registrar as execuções e possíveis erros.

Utilizei o Agendador de Tarefas do Windows (Task Scheduler) para automatizar a execução diária da extração, permitindo atualizar os dados sem precisar consumir a API novamente a cada processamento.

### 3. Transform — Transformação e integração

Utilizando Python e Pandas, desenvolvi o processamento responsável por:

- Ler e organizar os arquivos Excel e JSON.
- Padronizar as estruturas de dados.
- Tratar os tipos de dados.
- Integrar as informações das duas fontes.
- Cruzar os registros considerando filial, número da nota fiscal e valores.
- Identificar e classificar divergências.

O processo considera que uma mesma nota fiscal pode estar associada a filiais diferentes, tornando necessário utilizar critérios combinados para realizar a validação.

### 4. Load — Geração e disponibilização dos resultados

Após o processamento, os resultados são consolidados em um arquivo Excel.

- Geração de uma planilha com os registros divergentes.
- Organização das informações para facilitar a conferência.
- Exportação do arquivo final para uma pasta sincronizada com o SharePoint.

### 5. Aplicação de consulta — Streamlit

Desenvolvi uma aplicação utilizando Streamlit para disponibilizar os dados processados de forma interativa.

A aplicação permite:

- Consultar os registros divergentes.
- Visualizar as informações de forma estruturada.
- Aplicar filtros para localizar registros específicos.
- Facilitar a conferência e análise das inconsistências.

![Resultado do processamento](Captura%20de%20tela%202026-12-08%20160156.png)


![Visualização das divergências](Captura%20de%20tela%202026-12-08%20160310.png)

### 6. Agendamento da ingestão

Utilizei o Agendador de Tarefas do Windows (Task Scheduler) para automatizar a execução diária do consumo da API Qive, atualizando os dados armazenados em JSON e registrando as execuções em logs.

## Fluxo do projeto

1. Consumo dos dados fiscais pela API REST da Qive.
2. Armazenamento dos dados extraídos em JSON.
3. Registro das execuções por meio de logs.
4. Agendamento diário da extração pelo Windows Task Scheduler.
5. Leitura da planilha Excel de Contas a Receber pelo OneDrive sincronizado com SharePoint.
6. Processamento e transformação com Python e Pandas.
7. Cruzamento das informações fiscais e financeiras.
8. Identificação das divergências.
9. Geração do Excel consolidado.
10. Disponibilização dos resultados no SharePoint e consultas pelo Streamlit.

## Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Desenvolvimento do pipeline |
| Pandas | Manipulação e transformação dos dados |
| Requests | Consumo da API REST |
| XML / ElementTree | Extração de informações dos XMLs |
| JSON | Armazenamento dos dados extraídos |
| Logging | Registro das execuções e erros |
| Windows Task Scheduler | Agendamento diário da ingestão |
| OpenPyXL | Manipulação de arquivos Excel |
| Streamlit | Aplicação de consulta |
| OneDrive | Acesso à planilha de origem |
| SharePoint | Armazenamento e disponibilização dos arquivos |
| Git / GitHub | Versionamento do projeto |

## Resultados e benefícios

- Integração de diferentes fontes de dados.
- Automatização das etapas de conferência.
- Redução de chamadas desnecessárias à API.
- Atualização diária automatizada dos dados fiscais.
- Reutilização dos dados armazenados em JSON.
- Identificação estruturada de divergências.
- Rastreabilidade das execuções por meio de logs.
- Centralização dos resultados no SharePoint.
- Consultas interativas por meio do Streamlit.

## Aprendizados e aplicação de Engenharia de Dados

O projeto proporcionou experiência prática com:

- Construção de pipelines ETL.
- Ingestão de dados via API REST.
- Integração de fontes heterogêneas.
- Armazenamento e reutilização de dados.
- Transformação e validação de informações.
- Agendamento e automação de processos.
- Registro e monitoramento de execuções.
- Disponibilização de dados para consumo por aplicações.

## Estrutura do projeto

```text
projeto/
│
├── main.py
├── atualizar.py
├── atualizacao.qive.log
│
├── src/
│   ├── conexao.py
│   ├── tratando_dados.py
│   ├── filtros.py
│   ├── config_demo.py
│   └── join_tabelas.py
│
├── telas/
│   ├── app.py
│   ├── emitido.py
│   ├── divergencia.py
│   └── config.toml
│
├── arquivos/
│   ├── api.json
│   ├── divergente.xlsx
│   ├── join_entre_tabelas.xlsx
│   ├── CR - NF 2026.xlsx
│   └── notas_fiscais_ficticias.xlsx
│
├── img/
│   └── logo.svg
│
├── requirements.txt
└── README.md
```

## Tecnologias e competências

Python | Engenharia de Dados | ETL | API REST | Pandas | Streamlit | JSON | Logging | SharePoint | OneDrive

---

**Projeto desenvolvido com foco em integração, qualidade e disponibilização de dados.**
