"""Утилиты для работы с данными о финансовых транзакциях."""

import json
import logging
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

file_handler = logging.FileHandler(LOG_DIR / "utils.log", mode="w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)


def load_transactions(file_path: str) -> list[dict]:
    """Загружает список транзакций из JSON-файла.

    Args:
        file_path: Путь до JSON-файла с данными о финансовых транзакциях.

    Returns:
        Список словарей с данными о транзакциях. Если файл не найден,
        пустой, содержит некорректный JSON, не список или список не из
        словарей, возвращается пустой список.
    """
    try:
        with open(file_path, encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        logger.error("Файл с транзакциями не найден: %s", file_path)
        return []
    except json.JSONDecodeError:
        logger.error("Не удалось прочитать JSON из файла: %s", file_path)
        return []

    if isinstance(data, list) and all(isinstance(item, dict) for item in data):
        logger.info("Загружено транзакций: %d из файла %s", len(data), file_path)
        return data
    logger.error("Файл %s не содержит список словарей с транзакциями", file_path)
    return []
