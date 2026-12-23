from typing import Any
from unittest.mock import MagicMock, patch

import pandas as pd

from src.readers import read_transactions_csv, read_transactions_excel

TRANSACTIONS: list[dict[str, Any]] = [
    {
        "id": 650703.0,
        "state": "EXECUTED",
        "date": "2023-09-05T11:30:32Z",
        "amount": 16210.0,
        "currency_name": "Sol",
        "currency_code": "PEN",
        "from": "Счет 58803664561298323391",
        "to": "Счет 39745660563456619397",
        "description": "Перевод организации",
    },
    {
        "id": 3598919.0,
        "state": "EXECUTED",
        "date": "2020-12-06T23:00:58Z",
        "amount": 29740.0,
        "currency_name": "Peso",
        "currency_code": "COP",
        "from": None,
        "to": "Discover 0720428384694643",
        "description": "Перевод с карты на карту",
    },
]


def make_dataframe() -> pd.DataFrame:
    """Создаёт таблицу с транзакциями и полностью пустой строкой."""
    return pd.DataFrame([*TRANSACTIONS, {}])


@patch("src.readers.pd.read_csv")
def test_read_transactions_csv(mock_read_csv: MagicMock) -> None:
    """Читает CSV с разделителем «;» и возвращает список словарей."""
    mock_read_csv.return_value = make_dataframe()

    result = read_transactions_csv("data/transactions.csv")

    assert result == TRANSACTIONS
    mock_read_csv.assert_called_once_with("data/transactions.csv", delimiter=";")


@patch("src.readers.pd.read_excel")
def test_read_transactions_excel(mock_read_excel: MagicMock) -> None:
    """Читает Excel-файл и возвращает список словарей без пустых строк."""
    mock_read_excel.return_value = make_dataframe()

    result = read_transactions_excel("data/transactions_excel.xlsx")

    assert result == TRANSACTIONS
    mock_read_excel.assert_called_once_with("data/transactions_excel.xlsx")


@patch("src.readers.pd.read_csv")
def test_read_transactions_csv_empty_file(mock_read_csv: MagicMock) -> None:
    """Для пустой таблицы возвращает пустой список."""
    mock_read_csv.return_value = pd.DataFrame()

    assert read_transactions_csv("empty.csv") == []


@patch("src.readers.pd.read_excel")
def test_read_transactions_excel_empty_file(mock_read_excel: MagicMock) -> None:
    """Для пустой таблицы Excel возвращает пустой список."""
    mock_read_excel.return_value = pd.DataFrame()

    assert read_transactions_excel("empty.xlsx") == []
