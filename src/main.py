"""Основная логика программы работы с банковскими транзакциями."""

from pathlib import Path
from typing import Any

from src.processing import filter_by_state, process_bank_search, sort_by_date
from src.readers import read_transactions_csv, read_transactions_excel
from src.utils import load_transactions
from src.widget import get_date, mask_account_card

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
JSON_FILE = DATA_DIR / "operations.json"
CSV_FILE = DATA_DIR / "transactions.csv"
XLSX_FILE = DATA_DIR / "transactions_excel.xlsx"

FILE_FORMAT_NAMES = {
    "1": "JSON",
    "2": "CSV",
    "3": "XLSX",
}
VALID_STATUSES = ("EXECUTED", "CANCELED", "PENDING")


def load_transactions_for_format(choice: str) -> list[dict[str, Any]]:
    """Загружает транзакции из файла выбранного пользователем формата.

    Args:
        choice: Номер пункта меню: 1 для JSON, 2 для CSV, 3 для XLSX.

    Returns:
        Список словарей с данными о банковских операциях.
    """
    if choice == "1":
        return load_transactions(str(JSON_FILE))
    if choice == "2":
        return read_transactions_csv(str(CSV_FILE))
    return read_transactions_excel(str(XLSX_FILE))


def get_transaction_currency_code(transaction: dict[str, Any]) -> str:
    """Возвращает код валюты операции из JSON- или табличного формата."""
    operation_amount = transaction.get("operationAmount")
    if isinstance(operation_amount, dict):
        currency = operation_amount.get("currency")
        if isinstance(currency, dict):
            code = currency.get("code")
            if isinstance(code, str):
                return code

    currency_code = transaction.get("currency_code")
    return currency_code if isinstance(currency_code, str) else ""


def get_transaction_currency_name(transaction: dict[str, Any]) -> str:
    """Возвращает название валюты операции из JSON- или табличного формата."""
    operation_amount = transaction.get("operationAmount")
    if isinstance(operation_amount, dict):
        currency = operation_amount.get("currency")
        if isinstance(currency, dict):
            name = currency.get("name")
            if isinstance(name, str) and name:
                return name

    currency_name = transaction.get("currency_name")
    if isinstance(currency_name, str) and currency_name:
        return currency_name

    return get_transaction_currency_code(transaction)


def get_transaction_amount(transaction: dict[str, Any]) -> Any:
    """Возвращает сумму операции из JSON- или табличного формата."""
    operation_amount = transaction.get("operationAmount")
    if isinstance(operation_amount, dict):
        amount = operation_amount.get("amount")
        if amount is not None:
            return amount

    return transaction.get("amount")


def format_amount(raw_amount: Any) -> str:
    """Форматирует сумму операции для вывода в консоль."""
    if raw_amount is None:
        return ""

    try:
        numeric_amount = float(raw_amount)
    except (TypeError, ValueError):
        return str(raw_amount)

    if numeric_amount.is_integer():
        return str(int(numeric_amount))

    return f"{numeric_amount:.2f}".rstrip("0").rstrip(".")


def format_transaction(transaction: dict[str, Any]) -> str:
    """Форматирует одну банковскую операцию для вывода в консоль."""
    raw_date = transaction.get("date")
    date_text = get_date(raw_date) if isinstance(raw_date, str) and raw_date else ""

    raw_description = transaction.get("description")
    description = raw_description if isinstance(raw_description, str) else ""
    title = " ".join(part for part in (date_text, description) if part)

    parties: list[str] = []
    sender = transaction.get("from")
    recipient = transaction.get("to")
    if isinstance(sender, str) and sender:
        parties.append(mask_account_card(sender))
    if isinstance(recipient, str) and recipient:
        parties.append(mask_account_card(recipient))
    parties_text = " -> ".join(parties)

    amount_text = format_amount(get_transaction_amount(transaction))
    currency_name = get_transaction_currency_name(transaction)
    amount_line = f"Сумма: {amount_text} {currency_name}".strip()

    lines = [title] if title else []
    if parties_text:
        lines.append(parties_text)
    lines.append(amount_line)
    return "\n".join(lines)


def print_transactions(transactions: list[dict[str, Any]]) -> None:
    """Выводит итоговый список банковских операций в консоль."""
    print("Распечатываю итоговый список транзакций...")
    if not transactions:
        print("Не найдено ни одной транзакции, подходящей под ваши условия фильтрации")
        return

    print(f"Всего банковских операций в выборке: {len(transactions)}")
    for transaction in transactions:
        print()
        print(format_transaction(transaction))


def request_format_choice() -> str:
    """Показывает меню выбора файла и возвращает выбранный пункт."""
    while True:
        print("Выберите необходимый пункт меню:")
        print("1. Получить информацию о транзакциях из JSON-файла")
        print("2. Получить информацию о транзакциях из CSV-файла")
        print("3. Получить информацию о транзакциях из XLSX-файла")
        choice = input().strip()
        if choice in FILE_FORMAT_NAMES:
            return choice
        print("Некорректный пункт меню. Введите 1, 2 или 3.")


def request_status() -> str:
    """Запрашивает статус операций и возвращает его в верхнем регистре."""
    while True:
        print("Введите статус, по которому необходимо выполнить фильтрацию.")
        print(f"Доступные для фильтровки статусы: {', '.join(VALID_STATUSES)}")
        user_input = input().strip()
        normalized_status = user_input.upper()
        if normalized_status in VALID_STATUSES:
            return normalized_status
        print(f'Статус операции "{user_input}" недоступен.')


def request_yes_no(question: str) -> bool:
    """Задает вопрос с вариантами «да» или «нет» и возвращает ответ."""
    while True:
        print(f"{question} Да/Нет")
        answer = input().strip().lower()
        if answer == "да":
            return True
        if answer == "нет":
            return False
        print("Введите «да» или «нет».")


def request_sort_direction() -> bool:
    """Запрашивает направление сортировки и возвращает True для убывания."""
    while True:
        print("Отсортировать по возрастанию или по убыванию?")
        answer = input().strip().lower()
        if answer == "по возрастанию":
            return False
        if answer == "по убыванию":
            return True
        print("Введите «по возрастанию» или «по убыванию».")


def main() -> None:
    """Запускает основную логику программы работы с банковскими транзакциями."""
    print("Привет! Добро пожаловать в программу работы с банковскими транзакциями.")
    choice = request_format_choice()
    format_name = FILE_FORMAT_NAMES[choice]
    print(f"Для обработки выбран {format_name}-файл.")

    try:
        transactions = load_transactions_for_format(choice)
    except FileNotFoundError:
        print("Не удалось найти файл с транзакциями.")
        return

    status = request_status()
    transactions = filter_by_state(transactions, status)
    print(f'Операции отфильтрованы по статусу "{status}"')

    if request_yes_no("Отсортировать операции по дате?"):
        transactions = sort_by_date(transactions, reverse=request_sort_direction())

    if request_yes_no("Выводить только рублевые транзакции?"):
        transactions = [
            transaction
            for transaction in transactions
            if get_transaction_currency_code(transaction) == "RUB"
        ]

    if request_yes_no("Отфильтровать список транзакций по определенному слову в описании?"):
        print("Введите слово для поиска в описании операции:")
        search_word = input().strip()
        transactions = process_bank_search(transactions, search_word)

    print_transactions(transactions)


if __name__ == "__main__":  # pragma: no cover
    main()
