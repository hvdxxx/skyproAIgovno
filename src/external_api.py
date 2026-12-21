"""Конвертация сумм транзакций в рубли через Exchange Rates Data API."""

import os
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv()

EXCHANGE_RATES_URL = "https://api.apilayer.com/exchangerates_data/convert"
SUPPORTED_CURRENCIES = ("USD", "EUR")
RUB_CODE = "RUB"
REQUEST_TIMEOUT = 10


def convert_to_rubles(transaction: dict[str, Any]) -> float:
    """Возвращает сумму транзакции в рублях.

    Суммы в RUB возвращаются без обращения к внешнему API. Для USD и EUR
    выполняется запрос к Exchange Rates Data API с ключом из переменной
    окружения API_KEY.

    Args:
        transaction: Словарь с данными о транзакции.

    Returns:
        Сумма транзакции в рублях.

    Raises:
        ValueError: Если валюта транзакции не поддерживается.
        RuntimeError: Если не задан API_KEY или API вернул ошибку.
        requests.RequestException: При сетевой ошибке или ошибочном статусе ответа.
    """
    operation_amount = transaction["operationAmount"]
    raw_amount = operation_amount["amount"]
    amount = float(raw_amount)
    currency_code = operation_amount["currency"]["code"]

    if currency_code == RUB_CODE:
        return amount

    if currency_code not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Неподдерживаемая валюта: {currency_code}")

    api_key = os.getenv("API_KEY")
    if not api_key:
        raise RuntimeError("Не задана переменная окружения API_KEY")

    params = {"from": currency_code, "to": RUB_CODE, "amount": raw_amount}
    response = requests.get(
        EXCHANGE_RATES_URL,
        headers={"apikey": api_key},
        params=params,
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    data: dict[str, Any] = response.json()

    if not data.get("success"):
        raise RuntimeError(f"Exchange Rates Data API вернул ошибку: {data.get('error')}")

    return round(float(data["result"]), 2)
