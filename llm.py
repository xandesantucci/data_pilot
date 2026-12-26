import json
import os
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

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

ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH, override=True)

API_URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_TOOL_ROUNDS = 3

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "sales_summary",
            "description": "Retorna os principais indicadores consolidados das vendas.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "monthly_revenue",
            "description": "Retorna a receita de pedidos concluídos agrupada por mês.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancellation_rate",
            "description": "Retorna a taxa de cancelamento dos pedidos, em percentual.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def _build_tool_handlers(df: pd.DataFrame) -> dict:
    """Mapeia os nomes das ferramentas para as funções de métricas sobre o DataFrame."""
    return {
        "sales_summary": lambda: {
            "completed_orders": completed_orders(df),
            "total_revenue": round(total_revenue(df), 2),
            "total_orders": total_orders(df),
            "Products_sold": Products_sold(df),
            "unique_clients": unique_clients(df),
            "average_ticket_value": round(average_ticket_value(df), 2),
            "average_revenue_per_client": round(average_revenue_per_client(df), 2),
        },
        "monthly_revenue": lambda: {
            int(mes): round(float(valor), 2)
            for mes, valor in Monthly_revenue(df).items()
        },
        "cancellation_rate": lambda: {
            "cancellation_rate_percent": round(cancellation_fee(df), 2)
        },
    }


def ask_llm(
    prompt: str,
    model: str = "openrouter/free",
    api_key: str | None = None,
    site_url: str = "",
    site_name: str = "",
    df: pd.DataFrame | None = None,
) -> str:
    """Envia uma pergunta para a API do OpenRouter, com suporte a tool calling, e retorna a resposta."""
    load_dotenv(dotenv_path=ENV_PATH, override=True)
    key = api_key or os.getenv("OPENROUTER_API_KEY")
    if not key:
        raise ValueError(
            "Defina a variável de ambiente OPENROUTER_API_KEY ou passe api_key."
        )

    headers = {
        "Authorization": f"Bearer {key}",
        "HTTP-Referer": site_url or os.getenv("OPENROUTER_SITE_URL", ""),
        "X-Title": site_name or os.getenv("OPENROUTER_SITE_NAME", ""),
        "Content-Type": "application/json",
    }

    messages: list[dict] = [{"role": "user", "content": prompt}]
    handlers = _build_tool_handlers(df) if df is not None else {}

    for _ in range(MAX_TOOL_ROUNDS):
        payload: dict = {"model": model, "messages": messages}
        if handlers:
            payload["tools"] = TOOLS

        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        if response.status_code in (400, 404) and handlers:
            # Fallback caso o modelo gratuito roteado não suporte tool calling
            handlers = {}
            payload.pop("tools", None)
            response = requests.post(API_URL, headers=headers, json=payload, timeout=60)

        response.raise_for_status()
        data = response.json()
        message = data["choices"][0]["message"]
        tool_calls = message.get("tool_calls") or []

        if not tool_calls or not handlers:
            return message.get("content") or ""

        messages.append(message)
        for tool_call in tool_calls:
            fn_name = tool_call["function"]["name"]
            handler = handlers.get(fn_name)
            result = (
                handler()
                if handler
                else {"error": f"Ferramenta '{fn_name}' não encontrada."}
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": json.dumps(result, ensure_ascii=False),
                }
            )

    # Caso atinja MAX_TOOL_ROUNDS, faz uma chamada final sem tools para consolidar a resposta
    response = requests.post(
        API_URL,
        headers=headers,
        json={"model": model, "messages": messages},
        timeout=60,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"].get("content") or ""


if __name__ == "__main__":
    pergunta = input("Digite sua pergunta: ")
    resposta = ask_llm(pergunta)
    print("\nResposta:")
    print(resposta)
