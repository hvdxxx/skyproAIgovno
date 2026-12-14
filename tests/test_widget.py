import pytest

from src.widget import get_date, mask_account_card

INVALID_ACCOUNT_INFO = ["", "   ", "Visa", "Счет"]

INVALID_NUMBER_CASES = [
    ("Visa 1234", "Visa Длина номера карты не совпадает"),
    ("Счет 1234", "Счет Длина номера аккаунта не совпадает"),
]

DATE_CASES = [
    ("2024-03-11T02:26:18.671407", "11.03.2024"),
    ("2026-08-25T02:26:18.671407", "25.08.2026"),
    ("2019-07-03T18:35:29.512364", "03.07.2019"),
    ("2024-03-11", "11.03.2024"),
]

INVALID_DATES = ["", "2024-03", "11.03.2024", "20240311"]


def test_mask_account_card(account_card_case: tuple[str, str]) -> None:
    account_info, expected = account_card_case
    assert mask_account_card(account_info) == expected


@pytest.mark.parametrize("account_info", INVALID_ACCOUNT_INFO)
def test_mask_account_card_raises_value_error(account_info: str) -> None:
    with pytest.raises(ValueError, match="Строка должна содержать название и номер"):
        mask_account_card(account_info)


@pytest.mark.parametrize(("account_info", "expected"), INVALID_NUMBER_CASES)
def test_mask_account_card_invalid_number(account_info: str, expected: str) -> None:
    assert mask_account_card(account_info) == expected


@pytest.mark.parametrize(("date_string", "expected"), DATE_CASES)
def test_get_date(date_string: str, expected: str) -> None:
    assert get_date(date_string) == expected


@pytest.mark.parametrize("date_string", INVALID_DATES)
def test_get_date_invalid(date_string: str) -> None:
    with pytest.raises(ValueError):
        get_date(date_string)
