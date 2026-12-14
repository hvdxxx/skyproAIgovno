def filter_by_state(operations: list[dict], state: str = "EXECUTED") -> list[dict]:
    """Фильтрует список словарей операций по значению ключа state"""
    return [operation for operation in operations if operation.get("state") == state]


def sort_by_date(operations: list[dict], reverse: bool = True) -> list[dict]:
    """Сортирует список словарей операций по дате"""
    return sorted(operations, key=lambda operation: operation["date"], reverse=reverse)
