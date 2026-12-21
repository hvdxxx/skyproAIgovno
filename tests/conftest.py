import pytest


@pytest.fixture
def operations() -> list[dict]:
    """Набор операций для тестов фильтрации и сортировки."""
    return [
        {"id": 41428829, "state": "EXECUTED", "date": "2019-07-03T18:35:29.512364"},
        {"id": 939719570, "state": "EXECUTED", "date": "2018-06-30T02:08:58.425572"},
        {"id": 594226727, "state": "CANCELED", "date": "2018-09-12T21:27:25.241689"},
        {"id": 615064591, "state": "CANCELED", "date": "2018-10-14T08:21:33.419441"},
        {"id": 615064592, "state": "PENDING", "date": "2018-10-14T08:21:33.419441"},
    ]


@pytest.fixture
def same_date_operations() -> list[dict]:
    """Операции с одинаковой датой для проверки стабильной сортировки."""
    return [
        {"id": 1, "state": "EXECUTED", "date": "2020-01-01T00:00:00.000000"},
        {"id": 2, "state": "CANCELED", "date": "2020-01-01T00:00:00.000000"},
        {"id": 3, "state": "EXECUTED", "date": "2020-01-01T00:00:00.000000"},
    ]


@pytest.fixture(
    params=[
        ("Visa Platinum 7000792289606361", "Visa Platinum 7000 79** **** 6361"),
        ("Visa Classic 6831982476737658", "Visa Classic 6831 98** **** 7658"),
        ("MasterCard 1596837868705199", "MasterCard 1596 83** **** 5199"),
        ("Счет 73654108430135874305", "Счет **4305"),
        ("счет 73654108430135874305", "счет **4305"),
    ]
)
def account_card_case(request: pytest.FixtureRequest) -> tuple[str, str]:
    """Параметризованная фикстура: строка с номером и ожидаемый результат."""
    case: tuple[str, str] = request.param
    return case
