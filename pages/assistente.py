import pandas as pd
import streamlit as st

from llm import ask_llm
from metrics import (
    Monthly_revenue,
    Products_sold,
    average_revenue_per_client,
    average_ticket_value,
    cancellation_fee,
    completed_orders,
    total_orders,
    total_revenue,
    unique_clients,
)


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv("sales_clean.csv", sep=";", decimal=",")
    df["dt_ymd"] = pd.to_datetime(df["dt_ymd"], errors="coerce")
    return df


def format_brl(value: float) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


df = load_data()

# --- Barra lateral de filtros ---
st.sidebar.header("Filtros")

meses_disponiveis = sorted(df["mes"].dropna().unique().astype(int).tolist())
meses_selecionados = st.sidebar.multiselect(
    "Mês", options=meses_disponiveis, default=meses_disponiveis
)

categorias = sorted(df["categoria"].dropna().unique().tolist())
categorias_selecionadas = st.sidebar.multiselect(
    "Categoria", options=categorias, default=categorias
)

canais = sorted(df["canal"].dropna().unique().tolist())
canais_selecionados = st.sidebar.multiselect(
    "Canal", options=canais, default=canais
)

cidades = sorted(df["cidade"].dropna().unique().tolist())
cidades_selecionadas = st.sidebar.multiselect(
    "Cidade", options=cidades, default=cidades
)

df_filtered = df[
    df["mes"].isin(meses_selecionados)
    & df["categoria"].isin(categorias_selecionadas)
    & df["canal"].isin(canais_selecionados)
    & df["cidade"].isin(cidades_selecionadas)
]

st.title("🤖 Assistente de Vendas")
st.caption("Faça perguntas em linguagem natural com base nas métricas e nos dados filtrados.")

if df_filtered.empty:
    st.warning("Nenhum registro encontrado para os filtros selecionados.")
    st.stop()

data_context = f"""
Resumo das métricas (base filtrada):
- completed_orders: {completed_orders(df_filtered)}
- total_revenue: {format_brl(total_revenue(df_filtered))}
- total_orders: {total_orders(df_filtered)}
- Products_sold: {Products_sold(df_filtered)}
- unique_clients: {unique_clients(df_filtered)}
- average_ticket_value: {format_brl(average_ticket_value(df_filtered))}
- average_revenue_per_client: {format_brl(average_revenue_per_client(df_filtered))}
- cancellation_fee: {cancellation_fee(df_filtered):.2f}%

Receita mensal (pedidos concluídos):
{Monthly_revenue(df_filtered).to_string()}

Amostra do DataFrame analisado (total de linhas: {len(df_filtered)}):
{df_filtered.head(20).to_csv(index=False)}
"""

prompt_sistema = (
    "você é um assistente de vendas, responda em pt-br, sem inventar dados, "
    "use somente as métricas já passadas, se não souber responder diga que não "
    "tem informação suficiente\n\n"
    f"data_context:\n{data_context}"
)

pergunta = st.text_input("Digite sua pergunta para o LLM:")

if pergunta:
    with st.spinner("Consultando o assistente..."):
        try:
            prompt_completo = f"{prompt_sistema}\n\nPergunta: {pergunta}"
            resposta = ask_llm(prompt_completo, df=df_filtered)
            st.write(resposta)
        except Exception as e:
            st.error(f"Erro ao consultar a API: {e}")
