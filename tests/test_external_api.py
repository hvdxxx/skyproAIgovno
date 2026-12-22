from typing import Any
from unittest.mock import Mock, patch

import pytest
import requests

from src.external_api import EXCHANGE_RATES_URL, REQUEST_TIMEOUT, convert_to_rubles

RUB_TRANSACTION: dict[str, Any] = {
    "operationAmount": {"amount": "31957.58", "currency": {"name": "руб.", "code": "RUB"}}
}
USD_TRANSACTION: dict[str, Any] = {"operationAmount": {"amount": "100.00", "currency": {"name": "USD", "code": "USD"}}}
EUR_TRANSACTION: dict[str, Any] = {"operationAmount": {"amount": "50.00", "currency": {"name": "EUR", "code": "EUR"}}}


@pytest.fixture
def api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Устанавливает тестовый API_KEY для запросов к внешнему API."""
    monkeypatch.setenv("API_KEY", "test-api-key")


def make_api_response(payload: dict[str, Any]) -> Mock:
    """Создаёт мок ответа requests с заданным JSON-телом."""
    response = Mock()
    response.json.return_value = payload
    return response


def test_convert_to_rubles_returns_amount_for_rub_transaction() -> None:
    """Для RUB возвращает сумму транзакции без обращения к API."""
    with patch("src.external_api.requests.get") as mock_get:
        result = convert_to_rubles(RUB_TRANSACTION)

    assert result == 31957.58
    assert isinstance(result, float)
    mock_get.assert_not_called()


@pytest.mark.usefixtures("api_key")
@pytest.mark.parametrize(
    ("transaction", "currency", "amount", "api_result", "expected"),
    [
        (USD_TRANSACTION, "USD", "100.00", 8070.8, 8070.8),
        (EUR_TRANSACTION, "EUR", "50.00", 4321.123, 4321.12),
    ],
)
def test_convert_to_rubles_calls_api_for_foreign_currency(
    transaction: dict[str, Any],
    currency: str,
    amount: str,
    api_result: float,
    expected: float,
) -> None:
    """Для USD и EUR запрашивает конвертацию в API и возвращает результат в рублях."""
    response = make_api_response({"success": True, "result": api_result})

    with patch("src.external_api.requests.get", return_value=response) as mock_get:
        result = convert_to_rubles(transaction)

    assert result == expected
    assert isinstance(result, float)
    mock_get.assert_called_once_with(
        EXCHANGE_RATES_URL,
        headers={"apikey": "test-api-key"},
        params={"from": currency, "to": "RUB", "amount": amount},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status.assert_called_once_with()


def test_convert_to_rubles_without_api_key_raises_error(monkeypatch: pytest.MonkeyPatch) -> None:
    """Без переменной окружения API_KEY выбрасывает RuntimeError и не вызывает API."""
    monkeypatch.delenv("API_KEY", raising=False)

    with patch("src.external_api.requests.get") as mock_get:
        with pytest.raises(RuntimeError, match="API_KEY"):
            convert_to_rubles(USD_TRANSACTION)

    mock_get.assert_not_called()


def test_convert_to_rubles_unsupported_currency_raises_error() -> None:
    """Для валюты, отличной от RUB, USD и EUR, выбрасывает ValueError."""
    transaction = {"operationAmount": {"amount": "10.00", "currency": {"name": "GBP", "code": "GBP"}}}

    with patch("src.external_api.requests.get") as mock_get:
        with pytest.raises(ValueError, match="Неподдерживаемая валюта"):
            convert_to_rubles(transaction)

    mock_get.assert_not_called()


@pytest.mark.usefixtures("api_key")
def test_convert_to_rubles_http_error() -> None:
    """При ошибочном HTTP-статусе пробрасывает исключение requests."""
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("403 Client Error")

    with patch("src.external_api.requests.get", return_value=response):
        with pytest.raises(requests.HTTPError):
            convert_to_rubles(USD_TRANSACTION)


@pytest.mark.usefixtures("api_key")
def test_convert_to_rubles_api_error_response() -> None:
    """При success=False в ответе API выбрасывает RuntimeError."""
    response = make_api_response({"success": False, "error": {"code": 104, "info": "Invalid API key"}})

    with patch("src.external_api.requests.get", return_value=response):
        with pytest.raises(RuntimeError, match="Exchange Rates Data API"):
            convert_to_rubles(USD_TRANSACTION)
