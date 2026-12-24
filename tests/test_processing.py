import pytest

from src.processing import filter_by_state, process_bank_operations, process_bank_search, sort_by_date


def test_filter_by_state_default(operations: list[dict]) -> None:
    expected = [operation for operation in operations if operation["state"] == "EXECUTED"]
    assert filter_by_state(operations) == expected


@pytest.mark.parametrize("state", ["EXECUTED", "CANCELED", "PENDING", "UNKNOWN", ""])
def test_filter_by_state(operations: list[dict], state: str) -> None:
    expected = [operation for operation in operations if operation.get("state") == state]
    assert filter_by_state(operations, state) == expected


def test_filter_by_state_empty_list() -> None:
    assert filter_by_state([]) == []


def test_filter_by_state_missing_key() -> None:
    operations = [
        {"id": 1, "date": "2020-01-01T00:00:00"},
        {"id": 2, "state": "EXECUTED", "date": "2021-01-01T00:00:00"},
    ]
    assert filter_by_state(operations) == [operations[1]]


@pytest.mark.parametrize("reverse", [True, False])
def test_sort_by_date(operations: list[dict], reverse: bool) -> None:
    expected = sorted(operations, key=lambda operation: operation["date"], reverse=reverse)
    assert sort_by_date(operations, reverse=reverse) == expected


def test_sort_by_date_default_desc(operations: list[dict]) -> None:
    dates = [operation["date"] for operation in sort_by_date(operations)]
    assert dates == sorted(dates, reverse=True)


def test_sort_by_date_same_dates(same_date_operations: list[dict]) -> None:
    assert sort_by_date(same_date_operations) == same_date_operations


def test_sort_by_date_empty_list() -> None:
    assert sort_by_date([]) == []


def test_sort_by_date_missing_key() -> None:
    with pytest.raises(KeyError):
        sort_by_date([{"id": 1}])


@pytest.fixture
def bank_operations() -> list[dict]:
    """Набор операций с описаниями для поиска и подсчёта категорий."""
    return [
        {"id": 1, "description": "Перевод организации"},
        {"id": 2, "description": "Открытие вклада"},
        {"id": 3, "description": "Перевод организации"},
        {"id": 4, "description": "Перевод с карты на карту"},
        {"id": 5},
        {"id": 6, "description": 123},
    ]


def test_process_bank_search_case_insensitive(bank_operations: list[dict]) -> None:
    """Находит операции по подстроке в описании без учёта регистра."""
    result = process_bank_search(bank_operations, "ПЕРЕВОД")
    assert result == [bank_operations[0], bank_operations[2], bank_operations[3]]


def test_process_bank_search_regex(bank_operations: list[dict]) -> None:
    """Использует регулярное выражение для поиска по описанию."""
    result = process_bank_search(bank_operations, r"^Открытие\s+вклада$")
    assert result == [bank_operations[1]]


def test_process_bank_search_no_matches(bank_operations: list[dict]) -> None:
    """Возвращает пустой список, если совпадений нет."""
    assert process_bank_search(bank_operations, "ипотека") == []


def test_process_bank_operations_counts_categories(bank_operations: list[dict]) -> None:
    """Подсчитывает операции по категориям и возвращает нули для отсутствующих."""
    categories = [
        "Перевод организации",
        "Открытие вклада",
        "Перевод с карты на карту",
        "Перевод со счета на счет",
    ]
    assert process_bank_operations(bank_operations, categories) == {
        "Перевод организации": 2,
        "Открытие вклада": 1,
        "Перевод с карты на карту": 1,
        "Перевод со счета на счет": 0,
    }


def test_process_bank_operations_empty_data() -> None:
    """Для пустого списка операций возвращает нулевые счётчики категорий."""
    assert process_bank_operations([], ["Открытие вклада", "Перевод организации"]) == {
        "Открытие вклада": 0,
        "Перевод организации": 0,
    }
