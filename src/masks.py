"""Маскирование номеров банковских карт и счетов."""

import logging
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

file_handler = logging.FileHandler(LOG_DIR / "masks.log", mode="w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def get_mask_card_number(card_number: str) -> str:
    """Функция, маскирующая номер карты"""
    card_number = card_number.replace(" ", "")
    if len(card_number) == 16 and card_number.isdigit():
        first_block = card_number[:4]
        second_block = card_number[4:6] + "**"
        third_block = "****"
        fourth_block = card_number[-4:]
        masked_number = f"{first_block} {second_block} {third_block} {fourth_block}"
        logger.info("Номер карты успешно замаскирован: %s", masked_number)
        return masked_number
    logger.error("Некорректный номер карты: ожидается 16 цифр")
    return "Длина номера карты не совпадает"


def get_mask_account(account_id: str) -> str:
    """Функция, маскирует счет"""
    account_number = account_id.replace(" ", "")
    if len(account_number) == 20 and account_number.isdigit():
        mask_number = "**" + account_number[-4:]
        logger.info("Номер счета успешно замаскирован: %s", mask_number)
        return mask_number
    logger.error("Некорректный номер счета: ожидается 20 цифр")
    return "Длина номера аккаунта не совпадает"
