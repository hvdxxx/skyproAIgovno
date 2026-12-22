import logging
import re
from pathlib import Path
from unittest.mock import patch

import pytest

from src.masks import file_formatter, file_handler, get_mask_account, get_mask_card_number, logger

CARD_CASES = [
    ("7000792289606361", "7000 79** **** 6361"),
    ("7000 7922 8960 6361", "7000 79** **** 6361"),
    ("1596837868705199", "1596 83** **** 5199"),
    ("1596 8378 6870 5199", "1596 83** **** 5199"),
]

INVALID_CARD_NUMBERS = [
    "",
    "1234",
    "700079228960636",  # 15 цифр
    "70007922896063611",  # 17 цифр
    "70007922896063ab",  # содержит буквы
]

ACCOUNT_CASES = [
    ("73654108430135874305", "**4305"),
    ("7365 4108 4301 3587 4305", "**4305"),
    ("12345678901234567890", "**7890"),
]

INVALID_ACCOUNT_NUMBERS = [
    "",
    "1234",
    "7365410843013587430",  # 19 цифр
    "736541084301358743051",  # 21 цифра
    "7365410843013587430a",  # содержит букву
]


@pytest.mark.parametrize(("card_number", "expected"), CARD_CASES)
def test_get_mask_card_number(card_number: str, expected: str) -> None:
    assert get_mask_card_number(card_number) == expected


@pytest.mark.parametrize("card_number", INVALID_CARD_NUMBERS)
def test_get_mask_card_number_invalid(card_number: str) -> None:
    assert get_mask_card_number(card_number) == "Длина номера карты не совпадает"


@pytest.mark.parametrize(("account_number", "expected"), ACCOUNT_CASES)
def test_get_mask_account(account_number: str, expected: str) -> None:
    assert get_mask_account(account_number) == expected


@pytest.mark.parametrize("account_number", INVALID_ACCOUNT_NUMBERS)
def test_get_mask_account_invalid(account_number: str) -> None:
    assert get_mask_account(account_number) == "Длина номера аккаунта не совпадает"


def test_masks_logger_configured() -> None:
    """Логер модуля настроен на запись в logs/masks.log с перезаписью файла."""
    assert isinstance(logger, logging.Logger)
    assert logger.name == "src.masks"
    assert logger.level == logging.DEBUG
    assert isinstance(file_handler, logging.FileHandler)
    assert file_handler in logger.handlers
    assert file_handler.mode == "w"
    assert file_handler.formatter is file_formatter
    log_path = Path(file_handler.baseFilename)
    assert log_path.parent.name == "logs"
    assert log_path.name == "masks.log"
    assert file_formatter._fmt == "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


def test_get_mask_card_number_logs_success() -> None:
    """Успешное маскирование карты записывается в лог с уровнем INFO."""
    with patch.object(logger, "info") as mock_info, patch.object(logger, "error") as mock_error:
        assert get_mask_card_number("7000792289606361") == "7000 79** **** 6361"

    mock_info.assert_called_once_with("Номер карты успешно замаскирован: %s", "7000 79** **** 6361")
    mock_error.assert_not_called()


def test_get_mask_card_number_logs_error() -> None:
    """Ошибка маскирования карты записывается в лог с уровнем ERROR."""
    with patch.object(logger, "error") as mock_error, patch.object(logger, "info") as mock_info:
        assert get_mask_card_number("1234") == "Длина номера карты не совпадает"

    mock_error.assert_called_once_with("Некорректный номер карты: ожидается 16 цифр")
    mock_info.assert_not_called()


def test_get_mask_account_logs_success() -> None:
    """Успешное маскирование счета записывается в лог с уровнем INFO."""
    with patch.object(logger, "info") as mock_info, patch.object(logger, "error") as mock_error:
        assert get_mask_account("73654108430135874305") == "**4305"

    mock_info.assert_called_once_with("Номер счета успешно замаскирован: %s", "**4305")
    mock_error.assert_not_called()


def test_get_mask_account_logs_error() -> None:
    """Ошибка маскирования счета записывается в лог с уровнем ERROR."""
    with patch.object(logger, "error") as mock_error, patch.object(logger, "info") as mock_info:
        assert get_mask_account("1234") == "Длина номера аккаунта не совпадает"

    mock_error.assert_called_once_with("Некорректный номер счета: ожидается 20 цифр")
    mock_info.assert_not_called()


def test_masks_logger_writes_to_file() -> None:
    """Записи лога содержат время, модуль, уровень и сообщение."""
    get_mask_card_number("1111222233334444")
    get_mask_card_number("0000")
    file_handler.flush()

    log_content = Path(file_handler.baseFilename).read_text(encoding="utf-8")
    success_pattern = (
        r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3} - src\.masks - INFO - "
        r"Номер карты успешно замаскирован: 1111 22\*\* \*\*\*\* 4444"
    )
    error_pattern = (
        r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3} - src\.masks - ERROR - Некорректный номер карты"
    )
    assert re.search(success_pattern, log_content)
    assert re.search(error_pattern, log_content)
