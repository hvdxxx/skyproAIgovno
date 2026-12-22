import json
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, mock_open, patch

import pytest

from src.utils import load_transactions

TRANSACTIONS: list[dict[str, Any]] = [
    {
        "id": 441945886,
        "state": "EXECUTED",
        "operationAmount": {"amount": "31957.58", "currency": {"name": "руб.", "code": "RUB"}},
    },
    {
        "id": 41428829,
        "state": "EXECUTED",
        "operationAmount": {"amount": "8221.37", "currency": {"name": "USD", "code": "USD"}},
    },
]


@patch("builtins.open", new_callable=mock_open, read_data=json.dumps(TRANSACTIONS))
def test_load_transactions_reads_list_of_dicts(mock_file: MagicMock) -> None:
    """Возвращает список словарей из JSON-файла (open заменён моком)."""
    assert load_transactions("transactions.json") == TRANSACTIONS
    mock_file.assert_called_once_with("transactions.json", encoding="utf-8")


@patch("builtins.open", new_callable=mock_open, read_data="")
def test_load_transactions_empty_file_returns_empty_list(mock_file: MagicMock) -> None:
    """Для пустого файла возвращает пустой список."""
    assert load_transactions("empty.json") == []


@pytest.mark.parametrize(
    "content",
    ['{"id": 1}', '"string"', "123", "null", "[1, 2, 3]", '[{"id": 1}, "bad"]', "{not valid json"],
)
def test_load_transactions_invalid_content_returns_empty_list(content: str) -> None:
    """Для не-списка, списка не из словарей и битого JSON возвращает пустой список."""
    with patch("builtins.open", mock_open(read_data=content)):
        assert load_transactions("invalid.json") == []


def test_load_transactions_missing_file_returns_empty_list() -> None:
    """Для отсутствующего файла возвращает пустой список."""
    with patch("builtins.open", side_effect=FileNotFoundError):
        assert load_transactions("missing.json") == []


def test_load_transactions_from_real_file(tmp_path: Path) -> None:
    """Читает реальный JSON-файл, созданный во временной директории."""
    file_path = tmp_path / "operations.json"
    file_path.write_text(json.dumps(TRANSACTIONS, ensure_ascii=False), encoding="utf-8")

    assert load_transactions(str(file_path)) == TRANSACTIONS


def test_load_transactions_from_project_data_file() -> None:
    """Читает файл data/operations.json из корня проекта."""
    file_path = Path(__file__).resolve().parent.parent / "data" / "operations.json"

    transactions = load_transactions(str(file_path))

    assert isinstance(transactions, list)
    assert len(transactions) > 0
    assert all(isinstance(transaction, dict) for transaction in transactions)
