"""Чтение финансовых транзакций из CSV- и Excel-файлов."""

from typing import Any

import pandas as pd


def _dataframe_to_transactions(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    """Преобразует DataFrame в список словарей с транзакциями.

    Полностью пустые строки пропускаются, отсутствующие значения заменяются
    на None, чтобы результат был пригоден для дальнейшей сериализации.

    Args:
        dataframe: Таблица с финансовыми операциями.

    Returns:
        Список словарей с данными о транзакциях.
    """
    cleaned_dataframe = dataframe.dropna(how="all").astype(object)
    cleaned_dataframe = cleaned_dataframe.where(pd.notna(cleaned_dataframe), None)
    records = cleaned_dataframe.to_dict(orient="records")
    return [{str(column): value for column, value in record.items()} for record in records]


def read_transactions_csv(file_path: str) -> list[dict[str, Any]]:
    """Считывает финансовые операции из CSV-файла.

    Args:
        file_path: Путь до CSV-файла с транзакциями. В файле ожидается
            разделитель «;».

    Returns:
        Список словарей с данными о финансовых операциях.
    """
    dataframe = pd.read_csv(file_path, delimiter=";")
    return _dataframe_to_transactions(dataframe)


def read_transactions_excel(file_path: str) -> list[dict[str, Any]]:
    """Считывает финансовые операции из Excel-файла.

    Args:
        file_path: Путь до XLSX-файла с транзакциями.

    Returns:
        Список словарей с данными о финансовых операциях.
    """
    dataframe = pd.read_excel(file_path)
    return _dataframe_to_transactions(dataframe)
