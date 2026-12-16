"""Генераторы для обработки данных о транзакциях."""

from collections.abc import Iterator


def filter_by_currency(transactions: list[dict], currency: str) -> Iterator[dict]:
    """Возвращает итератор транзакций с указанным кодом валюты."""
    for transaction in transactions:
        operation_amount = transaction.get("operationAmount") or {}
        currency_info = operation_amount.get("currency") or {}
        if currency_info.get("code") == currency:
            yield transaction


def transaction_descriptions(transactions: list[dict]) -> Iterator[str]:
    """Поочередно возвращает описания транзакций."""
    for transaction in transactions:
        description: str = transaction.get("description", "")
        yield description


def card_number_generator(start: int, stop: int) -> Iterator[str]:
    """Генерирует номера карт в заданном диапазоне в формате XXXX XXXX XXXX XXXX."""
    if start < 1 or stop > 9999_9999_9999_9999 or start > stop:
        raise ValueError("Диапазон номеров карт должен быть от 1 до 9999 9999 9999 9999")

    for number in range(start, stop + 1):
        card_number = f"{number:016d}"
        yield f"{card_number[:4]} {card_number[4:8]} {card_number[8:12]} {card_number[12:]}"
