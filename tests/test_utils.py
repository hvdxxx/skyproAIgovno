import json
import logging
import re
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, mock_open, patch

import pytest

from src.utils import file_formatter, file_handler, load_transactions, logger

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


def test_utils_logger_configured() -> None:
    """Логер модуля настроен на запись в logs/utils.log с перезаписью файла."""
    assert isinstance(logger, logging.Logger)
    assert logger.name == "src.utils"
    assert logger.level == logging.DEBUG
    assert isinstance(file_handler, logging.FileHandler)
    assert file_handler in logger.handlers
    assert file_handler.mode == "w"
    assert file_handler.formatter is file_formatter
    log_path = Path(file_handler.baseFilename)
    assert log_path.parent.name == "logs"
    assert log_path.name == "utils.log"
    assert file_formatter._fmt == "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


@patch("builtins.open", new_callable=mock_open, read_data=json.dumps(TRANSACTIONS))
def test_load_transactions_logs_success(mock_file: MagicMock) -> None:
    """Успешная загрузка транзакций записывается в лог с уровнем INFO."""
    with patch.object(logger, "info") as mock_info, patch.object(logger, "error") as mock_error:
        assert load_transactions("transactions.json") == TRANSACTIONS

    mock_info.assert_called_once_with("Загружено транзакций: %d из файла %s", 2, "transactions.json")
    mock_error.assert_not_called()


@patch("builtins.open", side_effect=FileNotFoundError)
def test_load_transactions_logs_missing_file(mock_file: MagicMock) -> None:
    """Отсутствие файла записывается в лог с уровнем ERROR."""
    with patch.object(logger, "error") as mock_error:
        assert load_transactions("missing.json") == []

    mock_error.assert_called_once_with("Файл с транзакциями не найден: %s", "missing.json")


@patch("builtins.open", new_callable=mock_open, read_data="{not valid json")
def test_load_transactions_logs_invalid_json(mock_file: MagicMock) -> None:
    """Некорректный JSON записывается в лог с уровнем ERROR."""
    with patch.object(logger, "error") as mock_error:
        assert load_transactions("broken.json") == []

    mock_error.assert_called_once_with("Не удалось прочитать JSON из файла: %s", "broken.json")


@patch("builtins.open", new_callable=mock_open, read_data='{"id": 1}')
def test_load_transactions_logs_invalid_structure(mock_file: MagicMock) -> None:
    """Данные не в виде списка словарей записываются в лог с уровнем ERROR."""
    with patch.object(logger, "error") as mock_error:
        assert load_transactions("invalid.json") == []

    mock_error.assert_called_once_with("Файл %s не содержит список словарей с транзакциями", "invalid.json")


def test_utils_logger_writes_to_file() -> None:
    """Записи лога содержат время, модуль, уровень и сообщение."""
    with patch("builtins.open", new_callable=mock_open, read_data=json.dumps([{"id": 987654321}])):
        load_transactions("logging_check.json")
    with patch("builtins.open", side_effect=FileNotFoundError):
        load_transactions("logging_missing.json")
    file_handler.flush()

    log_content = Path(file_handler.baseFilename).read_text(encoding="utf-8")
    success_pattern = (
        r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3} - src\.utils - INFO - "
        r"Загружено транзакций: 1 из файла logging_check\.json"
    )
    error_pattern = (
        r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3} - src\.utils - ERROR - "
        r"Файл с транзакциями не найден: logging_missing\.json"
    )
    assert re.search(success_pattern, log_content)
    assert re.search(error_pattern, log_content)
