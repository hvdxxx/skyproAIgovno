import pytest

from src.processing import filter_by_state, sort_by_date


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
