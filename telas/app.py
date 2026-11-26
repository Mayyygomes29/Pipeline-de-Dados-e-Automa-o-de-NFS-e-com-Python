import streamlit as st
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

st.markdown("""
<style>

/* Fundo principal */
.stApp {
    background-color: #FFFFFF;
}

/* Barra lateral */
[data-testid="stSidebar"] {
    background-color: #102A43;
}

/* Textos da barra lateral */
[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

/* Botões de navegação */
[data-testid="stSidebarNav"] a {
    color: #FFFFFF !important;
    border-radius: 8px;
    margin: 4px 8px;
}

/* Página selecionada */
[data-testid="stSidebarNav"] a[aria-current="page"] {
    background-color: #24476B !important;
    font-weight: bold;
}

/* Efeito ao passar o mouse */
[data-testid="stSidebarNav"] a:hover {
    background-color: #1B3A5B !important;
}

/* Títulos */
h1, h2, h3 {
    color: #102A43;
}

/* Indicadores */
[data-testid="stMetric"] {
    background-color: #F1F4F8;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #DCE4ED;
}

</style>
""", unsafe_allow_html=True)

# Criando páginas no Streamlit
pg = st.navigation([
    st.Page("emitido.py", title="Emitida", default=True),
    st.Page("divergencia.py", title="Divergente")
])

pg.run()
