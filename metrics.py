import pandas as pd


def completed_orders(df: pd.DataFrame) -> int:
    """Retorna a quantidade de pedidos com status 'concluido'."""
    return int((df["status"] == "concluido").sum())


def total_revenue(df: pd.DataFrame) -> float:
    """Retorna a receita total dos pedidos concluídos."""
    return float(df.loc[df["status"] == "concluido", "receita"].sum())


def total_orders(df: pd.DataFrame) -> int:
    """Retorna o total de pedidos únicos."""
    return int(df["pedido_id"].nunique())


def Products_sold(df: pd.DataFrame) -> int:
    """Retorna a quantidade total de produtos vendidos (pedidos concluídos)."""
    return int(df.loc[df["status"] == "concluido", "quantidade"].sum())


def unique_clients(df: pd.DataFrame) -> int:
    """Retorna a quantidade de clientes únicos."""
    return int(df["cliente_id"].nunique())


def average_ticket_value(df: pd.DataFrame) -> float:
    """Retorna o ticket médio dos pedidos concluídos."""
    completed = completed_orders(df)
    if completed == 0:
        return 0.0
    return total_revenue(df) / completed


def average_revenue_per_client(df: pd.DataFrame) -> float:
    """Retorna a receita média por cliente único (pedidos concluídos)."""
    clients = unique_clients(df)
    if clients == 0:
        return 0.0
    return total_revenue(df) / clients


def cancellation_fee(df: pd.DataFrame) -> float:
    """Retorna a taxa de cancelamento em percentual (%)."""
    total = total_orders(df)
    if total == 0:
        return 0.0
    cancelled = int((df["status"] == "cancelado").sum())
    return (cancelled / total) * 100


def Monthly_revenue(df: pd.DataFrame) -> pd.Series:
    """Retorna a receita mensal (pedidos concluídos) agrupada pela coluna 'mes'."""
    return (
        df.loc[df["status"] == "concluido"]
        .groupby("mes")["receita"]
        .sum()
        .sort_index()
    )


if __name__ == "__main__":
    df = pd.read_csv("sales_clean.csv", sep=";", decimal=",")

    print(f"completed_orders: {completed_orders(df)}")
    print(f"total_revenue: {total_revenue(df):.2f}")
    print(f"total_orders: {total_orders(df)}")
    print(f"Products_sold: {Products_sold(df)}")
    print(f"unique_clients: {unique_clients(df)}")
    print(f"average_ticket_value: {average_ticket_value(df):.2f}")
    print(f"cancellation_fee: {cancellation_fee(df):.2f}%")
    print("\nMonthly_revenue:")
    print(Monthly_revenue(df))
