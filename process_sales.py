import pandas as pd

REQUIRED_COLUMNS = {
    "pedido_id",
    "data",
    "produto",
    "categoria",
    "cliente_id",
    "cidade",
    "canal",
    "quantidade",
    "preco_unitario",
    "status",
}


def process_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Valida as colunas obrigatórias, processa a base e salva em sales_clean.csv."""
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(
            f"A base enviada não possui as colunas necessárias: {', '.join(sorted(missing))}"
        )

    df = df.copy()

    # Converter a coluna 'data' para datetime com errors='coerce' e renomear para 'dt_ymd'
    df["dt_ymd"] = pd.to_datetime(df["data"], errors="coerce")
    df = df.drop(columns=["data"])

    # Extrair o mês da data
    df["mes"] = df["dt_ymd"].dt.month

    # Padronizar a coluna 'status'
    df["status"] = df["status"].astype(str).str.strip().str.lower()

    # Remover duplicatas
    df = df.drop_duplicates()

    # Calcular a coluna 'receita'
    df["receita"] = df["quantidade"] * df["preco_unitario"]

    # Salvar em CSV com separador ';' e separador decimal ','
    df.to_csv("sales_clean.csv", sep=";", decimal=",", index=False)
    return df


def main(input_path: str = "sales.csv"):
    df = pd.read_csv(input_path)
    df_clean = process_dataframe(df)
    print(f"Processamento concluído! Total de registros salvos: {len(df_clean)}")
    print(df_clean.head())


if __name__ == "__main__":
    main()
