import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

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
    return f"R$ {value:,.0f}".replace(",", "X").replace(".", ",").replace("X", ".")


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

# --- Título ---
st.title(":material/analytics: Dashboard")

if df_filtered.empty:
    st.warning("Nenhum registro encontrado para os filtros selecionados.")
    st.stop()

# --- KPIs principais ---
st.subheader("Indicadores Principais")

receita_mensal = Monthly_revenue(df_filtered)
if not receita_mensal.empty:
    melhor_mes = int(receita_mensal.idxmax())
    melhor_valor = float(receita_mensal.max())
    pior_mes = int(receita_mensal.idxmin())
    pior_valor = float(receita_mensal.min())

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Receita Total", format_brl(total_revenue(df_filtered)))
col2.metric("Ticket Médio", format_brl(average_ticket_value(df_filtered)))
col3.metric("Receita Média / Cliente", format_brl(average_revenue_per_client(df_filtered)))
col4.metric("Melhor Mês", f"Mês {melhor_mes}", delta=format_brl(melhor_valor))
col5.metric("Pior Mês", f"Mês {pior_mes}", delta=format_brl(pior_valor), delta_color="red")

col6, col7, col8, col9, col10 = st.columns(5)
col6.metric("Produtos Vendidos", f"{Products_sold(df_filtered):,}".replace(",", "."))
col7.metric("Clientes Únicos", f"{unique_clients(df_filtered):,}".replace(",", "."))
col8.metric("Taxa de Cancelamento", f"{cancellation_fee(df_filtered):.2f}%".replace(".", ","))
col9.metric("Pedidos Concluídos", f"{completed_orders(df_filtered):,}".replace(",", "."))
col10.metric("Total de Pedidos", f"{total_orders(df_filtered):,}".replace(",", "."))


st.divider()

# --- Receita Mensal e Receita Média por Cliente ---
st.subheader("Receita Mensal vs. Receita Média por Cliente (Pedidos Concluídos)")
df_concluidos = df_filtered[df_filtered["status"] == "concluido"]

receita_mensal_df = receita_mensal.reset_index()
receita_mensal_df.columns = ["mes", "receita"]

clientes_por_mes = (
    df_concluidos.groupby("mes")["cliente_id"]
    .nunique()
    .reset_index(name="clientes_unicos")
)
mensal_completo = receita_mensal_df.merge(clientes_por_mes, on="mes", how="left")
mensal_completo["receita_media_cliente"] = (
    mensal_completo["receita"] / mensal_completo["clientes_unicos"].replace(0, pd.NA)
).fillna(0.0)

NAVY_BLUE = "#1B3B6F"
GOLD = "#D4AF37"

fig_mensal = make_subplots(specs=[[{"secondary_y": True}]])
fig_mensal.add_trace(
    go.Bar(
        x=mensal_completo["mes"],
        y=mensal_completo["receita"],
        name="Receita Mensal (R$)",
        marker_color=NAVY_BLUE,
        marker_line_color=GOLD,
        marker_line_width=1,
        text=mensal_completo["receita"].map(lambda v: f"R$ {v/1000:,.1f}k"),
        textposition="outside",
    ),
    secondary_y=False,
)
fig_mensal.add_trace(
    go.Scatter(
        x=mensal_completo["mes"],
        y=mensal_completo["receita_media_cliente"],
        name="Receita Média / Cliente (R$)",
        mode="lines+markers",
        line=dict(color=GOLD, width=3),
        marker=dict(color=GOLD, size=8),
    ),
    secondary_y=True,
)
fig_mensal.update_layout(
    xaxis=dict(title="Mês", dtick=1),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
)
fig_mensal.update_yaxes(title_text="Receita Mensal (R$)", secondary_y=False)
fig_mensal.update_yaxes(title_text="Receita Média / Cliente (R$)", secondary_y=True)
st.plotly_chart(fig_mensal, width="stretch")

# --- Detalhamento por Categoria e Canal ---
col_cat, col_canal = st.columns(2)

with col_cat:
    st.subheader("Receita por Categoria")
    rev_cat = (
        df_concluidos.groupby("categoria", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=True)
    )
    media_cat = float(rev_cat["receita"].mean()) if not rev_cat.empty else 0.0
    fig_cat = px.bar(
        rev_cat,
        x="receita",
        y="categoria",
        orientation="h",
        text_auto=".2s",
        color_discrete_sequence=[NAVY_BLUE],
        labels={"receita": "Receita (R$)", "categoria": "Categoria"},
    )
    fig_cat.update_traces(marker_line_color=GOLD, marker_line_width=1)
    fig_cat.add_vline(
        x=media_cat,
        line_dash="dash",
        line_color=GOLD,
        line_width=2,
        annotation_text=f"Média: {format_brl(media_cat)}",
        annotation_position="top right",
        annotation_font_color=GOLD,
    )
    fig_cat.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_cat, width="stretch")

with col_canal:
    st.subheader("Receita por Canal")
    rev_canal = (
        df_concluidos.groupby("canal", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=True)
    )
    media_canal = float(rev_canal["receita"].mean()) if not rev_canal.empty else 0.0
    fig_canal = px.bar(
        rev_canal,
        x="receita",
        y="canal",
        orientation="h",
        text_auto=".2s",
        color_discrete_sequence=[NAVY_BLUE],
        labels={"receita": "Receita (R$)", "canal": "Canal"},
    )
    fig_canal.update_traces(marker_line_color=GOLD, marker_line_width=1)
    fig_canal.add_vline(
        x=media_canal,
        line_dash="dash",
        line_color=GOLD,
        line_width=2,
        annotation_text=f"Média: {format_brl(media_canal)}",
        annotation_position="top right",
        annotation_font_color=GOLD,
    )
    fig_canal.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_canal, width="stretch")

