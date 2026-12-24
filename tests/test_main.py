from typing import Any
from unittest.mock import MagicMock, patch

import pytest

import src.main as main_module

JSON_TRANSACTIONS: list[dict[str, Any]] = [
    {
        "id": 1,
        "state": "EXECUTED",
        "date": "2019-08-26T10:50:58.294041",
        "operationAmount": {"amount": "31957.58", "currency": {"name": "руб.", "code": "RUB"}},
        "description": "Перевод организации",
        "from": "Maestro 1596837868705199",
        "to": "Счет 64686473678894779589",
    },
    {
        "id": 2,
        "state": "EXECUTED",
        "date": "2019-07-03T18:35:29.512364",
        "operationAmount": {"amount": "8221.37", "currency": {"name": "USD", "code": "USD"}},
        "description": "Перевод с карты на карту",
        "from": "MasterCard 7158300734726758",
        "to": "Счет 35383033474447895560",
    },
    {
        "id": 3,
        "state": "CANCELED",
        "date": "2018-06-30T02:08:58.425572",
        "operationAmount": {"amount": "9824.07", "currency": {"name": "руб.", "code": "RUB"}},
        "description": "Открытие вклада",
        "to": "Счет 75106830613657916952",
    },
]

CSV_TRANSACTIONS: list[dict[str, Any]] = [
    {
        "id": 650703.0,
        "state": "EXECUTED",
        "date": "2023-09-05T11:30:32Z",
        "amount": 16210.0,
        "currency_name": "Ruble",
        "currency_code": "RUB",
        "from": None,
        "to": "Счет 58803664561298323391",
        "description": "Открытие вклада",
    },
    {
        "id": 3598919.0,
        "state": "EXECUTED",
        "date": "2020-12-06T23:00:58Z",
        "amount": 29740.0,
        "currency_name": "Dollar",
        "currency_code": "USD",
        "from": "Discover 3172601889670065",
        "to": "Discover 0720428384694643",
        "description": "Перевод с карты на карту",
    },
    {
        "id": 5380041.0,
        "state": "CANCELED",
        "date": "2021-02-01T11:54:58Z",
        "amount": 23789.0,
        "currency_name": "Euro",
        "currency_code": "EUR",
        "from": "Visa 7000792289606361",
        "to": "Счет 23294994494356835683",
        "description": "Открытие вклада",
    },
]


@pytest.mark.parametrize(
    ("raw_amount", "expected"),
    [
        (None, ""),
        ("31957.58", "31957.58"),
        (16210.0, "16210"),
        ("130.00", "130"),
        ("0.50", "0.5"),
        ("not-a-number", "not-a-number"),
    ],
)
def test_format_amount(raw_amount: Any, expected: str) -> None:
    """Форматирует целые и дробные суммы и корректно обрабатывает пустые значения."""
    assert main_module.format_amount(raw_amount) == expected


def test_get_transaction_currency_code_from_json() -> None:
    """Извлекает код валюты из вложенной структуры operationAmount."""
    assert main_module.get_transaction_currency_code(JSON_TRANSACTIONS[0]) == "RUB"


def test_get_transaction_currency_code_from_csv() -> None:
    """Извлекает код валюты из плоской структуры табличных данных."""
    assert main_module.get_transaction_currency_code(CSV_TRANSACTIONS[0]) == "RUB"


@pytest.mark.parametrize(
    ("transaction", "expected"),
    [
        ({"operationAmount": {"currency": {"code": 123}}, "currency_code": "USD"}, "USD"),
        ({"operationAmount": {"currency": {"code": 123}}}, ""),
        ({"operationAmount": "bad", "currency_code": "EUR"}, "EUR"),
        ({"currency_code": 123}, ""),
    ],
)
def test_get_transaction_currency_code_edge_cases(transaction: dict[str, Any], expected: str) -> None:
    """Возвращает пустую строку или плоский код при некорректной вложенной валюте."""
    assert main_module.get_transaction_currency_code(transaction) == expected


def test_get_transaction_currency_name_from_json() -> None:
    """Извлекает название валюты из вложенной структуры operationAmount."""
    assert main_module.get_transaction_currency_name(JSON_TRANSACTIONS[0]) == "руб."


def test_get_transaction_currency_name_from_csv() -> None:
    """Извлекает название валюты из плоской структуры табличных данных."""
    assert main_module.get_transaction_currency_name(CSV_TRANSACTIONS[1]) == "Dollar"


@pytest.mark.parametrize(
    ("transaction", "expected"),
    [
        ({"operationAmount": {"currency": {"name": "Euro", "code": "EUR"}}}, "Euro"),
        ({"currency_name": "Euro", "currency_code": "EUR"}, "Euro"),
        ({"currency_code": "EUR"}, "EUR"),
        ({}, ""),
    ],
)
def test_get_transaction_currency_name_edge_cases(transaction: dict[str, Any], expected: str) -> None:
    """Поддерживает названия валют из разных форматов и запасной код валюты."""
    assert main_module.get_transaction_currency_name(transaction) == expected


def test_get_transaction_amount_from_json() -> None:
    """Возвращает сумму из вложенной структуры operationAmount."""
    assert main_module.get_transaction_amount(JSON_TRANSACTIONS[0]) == "31957.58"


def test_get_transaction_amount_from_csv() -> None:
    """Возвращает сумму из плоской структуры табличных данных."""
    assert main_module.get_transaction_amount(CSV_TRANSACTIONS[0]) == 16210.0


@pytest.mark.parametrize(
    ("transaction", "expected"),
    [
        ({"operationAmount": {"amount": None}, "amount": 10.0}, 10.0),
        ({}, None),
    ],
)
def test_get_transaction_amount_edge_cases(transaction: dict[str, Any], expected: Any) -> None:
    """При отсутствии вложенной суммы берёт плоское значение или None."""
    assert main_module.get_transaction_amount(transaction) == expected


def test_format_transaction_json() -> None:
    """Форматирует JSON-операцию с отправителем и получателем."""
    assert main_module.format_transaction(JSON_TRANSACTIONS[0]) == (
        "26.08.2019 Перевод организации\n"
        "Maestro 1596 83** **** 5199 -> Счет **9589\n"
        "Сумма: 31957.58 руб."
    )


def test_format_transaction_only_recipient() -> None:
    """Форматирует операцию без отправителя, например открытие вклада."""
    assert main_module.format_transaction(CSV_TRANSACTIONS[0]) == (
        "05.09.2023 Открытие вклада\nСчет **3391\nСумма: 16210 Ruble"
    )


def test_format_transaction_only_sender() -> None:
    """Форматирует операцию только с отправителем."""
    transaction = {
        "date": "2023-01-02T00:00:00Z",
        "description": "Списание",
        "from": "Visa 7000792289606361",
        "to": None,
        "amount": 100.0,
        "currency_name": "Ruble",
        "currency_code": "RUB",
    }
    assert main_module.format_transaction(transaction) == (
        "02.01.2023 Списание\nVisa 7000 79** **** 6361\nСумма: 100 Ruble"
    )


def test_format_transaction_without_parties_and_date() -> None:
    """Форматирует неполную операцию без реквизитов и даты."""
    assert main_module.format_transaction({}) == "Сумма:"


def test_print_transactions_empty(capsys: pytest.CaptureFixture[str]) -> None:
    """Для пустой выборки выводит сообщение об отсутствии операций."""
    main_module.print_transactions([])

    captured = capsys.readouterr()
    assert "Распечатываю итоговый список транзакций..." in captured.out
    assert "Не найдено ни одной транзакции, подходящей под ваши условия фильтрации" in captured.out


def test_print_transactions_non_empty(capsys: pytest.CaptureFixture[str]) -> None:
    """Выводит количество операций и каждую операцию в отформатированном виде."""
    main_module.print_transactions([JSON_TRANSACTIONS[0]])

    captured = capsys.readouterr()
    assert "Распечатываю итоговый список транзакций..." in captured.out
    assert "Всего банковских операций в выборке: 1" in captured.out
    assert "26.08.2019 Перевод организации" in captured.out
    assert "Сумма: 31957.58 руб." in captured.out


@patch("builtins.input", side_effect=["maybe", "да", "нет"])
def test_request_yes_no(mock_input: MagicMock, capsys: pytest.CaptureFixture[str]) -> None:
    """Переспрашивает при некорректном ответе и понимает да и нет."""
    assert main_module.request_yes_no("Вопрос") is True
    assert main_module.request_yes_no("Вопрос") is False

    assert mock_input.call_count == 3
    assert "Введите «да» или «нет»." in capsys.readouterr().out


@pytest.mark.parametrize(
    ("answer", "expected"),
    [("по возрастанию", False), ("по убыванию", True)],
)
@patch("builtins.input")
def test_request_sort_direction(mock_input: MagicMock, answer: str, expected: bool) -> None:
    """Возвращает направление сортировки по ответу пользователя."""
    mock_input.return_value = answer

    assert main_module.request_sort_direction() is expected


@patch("builtins.input", side_effect=["вверх", "по возрастанию"])
def test_request_sort_direction_invalid_then_valid(
    mock_input: MagicMock, capsys: pytest.CaptureFixture[str]
) -> None:
    """Переспрашивает направление сортировки при неверном вводе."""
    assert main_module.request_sort_direction() is False

    assert mock_input.call_count == 2
    assert "Введите «по возрастанию» или «по убыванию»." in capsys.readouterr().out


@patch("builtins.input", side_effect=["test", "canceled"])
def test_request_status_normalizes_case(mock_input: MagicMock, capsys: pytest.CaptureFixture[str]) -> None:
    """Переспрашивает неверный статус и приводит корректный к верхнему регистру."""
    assert main_module.request_status() == "CANCELED"

    captured = capsys.readouterr()
    assert 'Статус операции "test" недоступен.' in captured.out
    assert "Доступные для фильтровки статусы: EXECUTED, CANCELED, PENDING" in captured.out
    assert mock_input.call_count == 2


@patch("builtins.input", side_effect=["4", "2"])
def test_request_format_choice(mock_input: MagicMock, capsys: pytest.CaptureFixture[str]) -> None:
    """Показывает меню, переспрашивает при ошибке и возвращает корректный пункт."""
    assert main_module.request_format_choice() == "2"

    captured = capsys.readouterr()
    assert "1. Получить информацию о транзакциях из JSON-файла" in captured.out
    assert "Некорректный пункт меню. Введите 1, 2 или 3." in captured.out
    assert mock_input.call_count == 2


@patch("src.main.load_transactions")
def test_load_transactions_for_format_json(mock_loader: MagicMock) -> None:
    """Для пункта 1 читает JSON-файл через load_transactions."""
    mock_loader.return_value = JSON_TRANSACTIONS

    assert main_module.load_transactions_for_format("1") == JSON_TRANSACTIONS
    mock_loader.assert_called_once_with(str(main_module.JSON_FILE))


@patch("src.main.read_transactions_csv")
def test_load_transactions_for_format_csv(mock_loader: MagicMock) -> None:
    """Для пункта 2 читает CSV-файл через read_transactions_csv."""
    mock_loader.return_value = CSV_TRANSACTIONS

    assert main_module.load_transactions_for_format("2") == CSV_TRANSACTIONS
    mock_loader.assert_called_once_with(str(main_module.CSV_FILE))


@patch("src.main.read_transactions_excel")
def test_load_transactions_for_format_xlsx(mock_loader: MagicMock) -> None:
    """Для пункта 3 читает XLSX-файл через read_transactions_excel."""
    mock_loader.return_value = CSV_TRANSACTIONS

    assert main_module.load_transactions_for_format("3") == CSV_TRANSACTIONS
    mock_loader.assert_called_once_with(str(main_module.XLSX_FILE))


@patch("builtins.input")
@patch("src.main.load_transactions")
def test_main_json_full_flow(
    mock_loader: MagicMock,
    mock_input: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проходит полный сценарий для JSON: статус, сортировка, рубли и поиск."""
    mock_loader.return_value = JSON_TRANSACTIONS
    mock_input.side_effect = ["1", "test", "executed", "да", "по убыванию", "да", "да", "организации"]

    main_module.main()

    captured = capsys.readouterr().out
    assert "Привет! Добро пожаловать в программу работы с банковскими транзакциями." in captured
    assert "Для обработки выбран JSON-файл." in captured
    assert 'Статус операции "test" недоступен.' in captured
    assert 'Операции отфильтрованы по статусу "EXECUTED"' in captured
    assert "Всего банковских операций в выборке: 1" in captured
    assert "26.08.2019 Перевод организации" in captured
    assert "Maestro 1596 83** **** 5199 -> Счет **9589" in captured
    assert "Сумма: 31957.58 руб." in captured
    assert "Перевод с карты на карту" not in captured
    mock_loader.assert_called_once_with(str(main_module.JSON_FILE))


@patch("builtins.input")
@patch("src.main.read_transactions_csv")
def test_main_csv_sort_ascending_without_filters(
    mock_loader: MagicMock,
    mock_input: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Для CSV сортирует по возрастанию и выводит все статусные операции без рублёвого фильтра."""
    mock_loader.return_value = CSV_TRANSACTIONS
    mock_input.side_effect = ["2", "EXECUTED", "да", "по возрастанию", "нет", "нет"]

    main_module.main()

    captured = capsys.readouterr().out
    assert "Для обработки выбран CSV-файл." in captured
    assert "Всего банковских операций в выборке: 2" in captured
    assert captured.index("06.12.2020 Перевод с карты на карту") < captured.index("05.09.2023 Открытие вклада")
    assert "Discover 3172 60** **** 0065 -> Discover 0720 42** **** 4643" in captured
    assert "Сумма: 29740 Dollar" in captured
    assert "Сумма: 16210 Ruble" in captured
    mock_loader.assert_called_once_with(str(main_module.CSV_FILE))


@patch("builtins.input")
@patch("src.main.read_transactions_excel")
def test_main_xlsx_empty_search_result(
    mock_loader: MagicMock,
    mock_input: MagicMock,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Для XLSX без сортировки и рублей выводит сообщение при пустом результате поиска."""
    mock_loader.return_value = CSV_TRANSACTIONS
    mock_input.side_effect = ["3", "canceled", "нет", "нет", "да", "ипотека"]

    main_module.main()

    captured = capsys.readouterr().out
    assert "Для обработки выбран XLSX-файл." in captured
    assert 'Операции отфильтрованы по статусу "CANCELED"' in captured
    assert "Не найдено ни одной транзакции, подходящей под ваши условия фильтрации" in captured
    mock_loader.assert_called_once_with(str(main_module.XLSX_FILE))


@patch("builtins.input", return_value="1")
@patch("src.main.load_transactions_for_format", side_effect=FileNotFoundError)
def test_main_missing_file(mock_loader: MagicMock, mock_input: MagicMock, capsys: pytest.CaptureFixture[str]) -> None:
    """Сообщает о проблеме и завершается, если файл с транзакциями не найден."""
    main_module.main()

    captured = capsys.readouterr().out
    assert "Для обработки выбран JSON-файл." in captured
    assert "Не удалось найти файл с транзакциями." in captured
    assert "Всего банковских операций в выборке" not in captured
    mock_loader.assert_called_once_with("1")
