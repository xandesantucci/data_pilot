import pandas as pd
import streamlit as st

from process_sales import main as run_process_sales, process_dataframe

st.set_page_config(
    page_title="Data Pilot",
    page_icon="💼",
    layout="wide",
)

with st.sidebar:
    st.subheader("Base de Dados")
    if st.button("🔄 Reprocessar sales.csv", width="stretch"):
        with st.spinner("Processando sales.csv..."):
            run_process_sales()
            st.cache_data.clear()
        st.success("Base reprocessada com sucesso!")
        st.rerun()

    uploaded_file = st.file_uploader("Substituir base (CSV)", type=["csv"])
    if st.button(
        "📥 Processar arquivo enviado",
        width="stretch",
        disabled=uploaded_file is None,
    ):
        try:
            df_input = pd.read_csv(uploaded_file, sep=None, engine="python")
            process_dataframe(df_input)
            st.cache_data.clear()
            st.success("Nova base processada e aplicada com sucesso!")
            st.rerun()
        except ValueError as err:
            st.error(str(err))
        except Exception:
            st.error("Erro ao ler o arquivo CSV. Verifique o formato e tente novamente.")
    st.divider()

dashboard_page = st.Page("pages/dashboard.py", title="Dashboard", icon=":material/analytics:")
assistente_page = st.Page("pages/assistente.py", title="Assistente de Vendas", icon=":material/forum:")

pg = st.navigation([dashboard_page, assistente_page])
pg.run()
