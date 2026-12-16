from collections.abc import Iterator

import pytest

from src.generators import card_number_generator, filter_by_currency, transaction_descriptions


@pytest.fixture
def transactions() -> list[dict]:
    """Набор транзакций из примера к домашнему заданию."""
    return [
        {
            "id": 939719570,
            "state": "EXECUTED",
            "date": "2018-06-30T02:08:58.425572",
            "operationAmount": {"amount": "9824.07", "currency": {"name": "USD", "code": "USD"}},
            "description": "Перевод организации",
            "from": "Счет 75106830613657916952",
            "to": "Счет 11776614605963066702",
        },
        {
            "id": 142264268,
            "state": "EXECUTED",
            "date": "2019-04-04T23:20:05.206878",
            "operationAmount": {"amount": "79114.93", "currency": {"name": "USD", "code": "USD"}},
            "description": "Перевод со счета на счет",
            "from": "Счет 19708645243227258542",
            "to": "Счет 75651667383060284188",
        },
        {
            "id": 873106923,
            "state": "EXECUTED",
            "date": "2019-03-23T01:09:46.296404",
            "operationAmount": {"amount": "43318.34", "currency": {"name": "руб.", "code": "RUB"}},
            "description": "Перевод со счета на счет",
            "from": "Счет 44812258784861134719",
            "to": "Счет 74489636417521191160",
        },
        {
            "id": 895315941,
            "state": "EXECUTED",
            "date": "2018-08-19T04:27:37.904916",
            "operationAmount": {"amount": "56883.54", "currency": {"name": "USD", "code": "USD"}},
            "description": "Перевод с карты на карту",
            "from": "Visa Classic 6831982476737658",
            "to": "Visa Platinum 8990922113665229",
        },
        {
            "id": 594226727,
            "state": "CANCELED",
            "date": "2018-09-12T21:27:25.241689",
            "operationAmount": {"amount": "67314.70", "currency": {"name": "руб.", "code": "RUB"}},
            "description": "Перевод организации",
            "from": "Visa Platinum 1246377376343588",
            "to": "Счет 14211924144426031657",
        },
    ]


def test_filter_by_currency_returns_iterator(transactions: list[dict]) -> None:
    result = filter_by_currency(transactions, "USD")
    assert isinstance(result, Iterator)


@pytest.mark.parametrize(
    ("currency", "expected_ids"),
    [
        ("USD", [939719570, 142264268, 895315941]),
        ("RUB", [873106923, 594226727]),
        ("EUR", []),
    ],
)
def test_filter_by_currency(
    transactions: list[dict], currency: str, expected_ids: list[int]
) -> None:
    result = list(filter_by_currency(transactions, currency))
    assert [transaction["id"] for transaction in result] == expected_ids


def test_filter_by_currency_empty_list() -> None:
    assert list(filter_by_currency([], "USD")) == []


def test_filter_by_currency_next(transactions: list[dict]) -> None:
    usd_transactions = filter_by_currency(transactions, "USD")
    assert next(usd_transactions)["id"] == 939719570
    assert next(usd_transactions)["id"] == 142264268


def test_transaction_descriptions(transactions: list[dict]) -> None:
    descriptions = list(transaction_descriptions(transactions))
    assert descriptions == [
        "Перевод организации",
        "Перевод со счета на счет",
        "Перевод со счета на счет",
        "Перевод с карты на карту",
        "Перевод организации",
    ]


@pytest.mark.parametrize("count", [0, 1, 3, 5])
def test_transaction_descriptions_count(transactions: list[dict], count: int) -> None:
    descriptions = transaction_descriptions(transactions[:count])
    assert len(list(descriptions)) == count


@pytest.mark.parametrize(
    ("start", "stop", "expected"),
    [
        (1, 5, ["0000 0000 0000 0001", "0000 0000 0000 0002", "0000 0000 0000 0003",
                "0000 0000 0000 0004", "0000 0000 0000 0005"]),
        (9999_9999_9999_9994, 9999_9999_9999_9999,
         ["9999 9999 9999 9994", "9999 9999 9999 9995", "9999 9999 9999 9996",
          "9999 9999 9999 9997", "9999 9999 9999 9998", "9999 9999 9999 9999"]),
        (42, 42, ["0000 0000 0000 0042"]),
    ],
)
def test_card_number_generator(start: int, stop: int, expected: list[str]) -> None:
    assert list(card_number_generator(start, stop)) == expected


@pytest.mark.parametrize(("start", "stop"), [(0, 5), (5, 1), (1, 10_000_000_000_000_000)])
def test_card_number_generator_invalid_range(start: int, stop: int) -> None:
    with pytest.raises(ValueError):
        next(card_number_generator(start, stop))


def test_card_number_generator_returns_iterator() -> None:
    assert isinstance(card_number_generator(1, 5), Iterator)
