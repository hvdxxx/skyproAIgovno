import pytest

from src.masks import get_mask_account, get_mask_card_number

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
