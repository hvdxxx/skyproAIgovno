"""Утилиты для работы с данными о финансовых транзакциях."""

import json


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
    except (FileNotFoundError, json.JSONDecodeError):
        return []

    if isinstance(data, list) and all(isinstance(item, dict) for item in data):
        return data
    return []
