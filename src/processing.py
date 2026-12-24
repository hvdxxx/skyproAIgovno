import re
from collections import Counter
from typing import Any


def filter_by_state(operations: list[dict], state: str = "EXECUTED") -> list[dict]:
    """Фильтрует список словарей операций по значению ключа state"""
    return [operation for operation in operations if operation.get("state") == state]


def sort_by_date(operations: list[dict], reverse: bool = True) -> list[dict]:
    """Сортирует список словарей операций по дате"""
    return sorted(operations, key=lambda operation: operation["date"], reverse=reverse)


def process_bank_search(data: list[dict[str, Any]], search: str) -> list[dict[str, Any]]:
    """Ищет операции, в описании которых встречается заданная строка.

    Поиск выполняется с помощью регулярных выражений без учета регистра.

    Args:
        data: Список словарей с данными о банковских операциях.
        search: Строка или регулярное выражение для поиска в поле description.

    Returns:
        Список операций, у которых в описании найдена заданная строка.
    """
    pattern = re.compile(search, re.IGNORECASE)
    matches: list[dict[str, Any]] = []
    for operation in data:
        description = operation.get("description")
        if isinstance(description, str) and pattern.search(description):
            matches.append(operation)
    return matches


def process_bank_operations(data: list[dict[str, Any]], categories: list[str]) -> dict[str, int]:
    """Подсчитывает количество операций по каждой категории.

    Категория операции определяется значением поля description.

    Args:
        data: Список словарей с данными о банковских операциях.
        categories: Список названий категорий операций.

    Returns:
        Словарь, в котором ключи — названия категорий, а значения — количество
        операций соответствующей категории.
    """
    description_counts: Counter[str] = Counter()
    for operation in data:
        description = operation.get("description")
        if isinstance(description, str) and description in categories:
            description_counts[description] += 1
    return {category: description_counts[category] for category in categories}
