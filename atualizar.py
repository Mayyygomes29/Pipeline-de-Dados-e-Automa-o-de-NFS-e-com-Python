
import logging
import time
from pathlib import Path
from src.conexao import conectando_api


# Diretório do projeto
BASE_DIR = Path(__file__).resolve().parent
ARQUIVO_LOG = BASE_DIR / "atualizacao_qive.log"

# Configuração do log
logging.basicConfig(
    filename=ARQUIVO_LOG,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


def atualizar():
    inicio = time.perf_counter()

    logging.info("=" * 50)
    logging.info("INICIANDO ATUALIZAÇÃO DA QIVE")

    print("\nIniciando atualização da Qive...")

    try:
        dados = conectando_api()
        if dados is None:
            raise RuntimeError("A API não retornou os dados.")

        # Tempo de execução
        tempo = time.perf_counter() - inicio

        mensagem = (
            f"Atualização concluída com sucesso! "
            f"Total de notas: {len(dados)} | "
            f"Tempo: {tempo:.2f} segundos"
        )

        print(mensagem)
        logging.info(mensagem)
        return dados

    except Exception as erro:
        mensagem = f"Erro na atualização: {erro}"
        print(mensagem)
        logging.exception(mensagem)
        raise


if __name__ == "__main__":
    atualizar()
