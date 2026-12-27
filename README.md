# Домашние работы по Git

## Описание:

В этом домашнем задании пишется бэкенд банковской системы

## Установка:

1. Клонируйте репозиторий:
```
https://github.com/hvdxxx/skyproAIgovno
```

2. Установите зависимости:
```
poetry install --with test,lint
```

## Модуль generators

Модуль `src/generators.py` содержит генераторы для работы с транзакциями.

### Фильтрация транзакций по валюте

`filter_by_currency(transactions, currency)` возвращает итератор транзакций с указанным кодом валюты:

```python
from src.generators import filter_by_currency

usd_transactions = filter_by_currency(transactions, "USD")
for _ in range(2):
    print(next(usd_transactions))
```

### Описания транзакций

`transaction_descriptions(transactions)` поочередно возвращает описания операций:

```python
from src.generators import transaction_descriptions

descriptions = transaction_descriptions(transactions)
for _ in range(5):
    print(next(descriptions))
```

### Генерация номеров карт

`card_number_generator(start, stop)` выдает номера карт в формате `XXXX XXXX XXXX XXXX` в заданном диапазоне:

```python
from src.generators import card_number_generator

for card_number in card_number_generator(1, 5):
    print(card_number)
```

## Модуль decorators

Модуль `src/decorators.py` содержит декоратор `log`, который логирует вызовы функций.

### Логирование в консоль

Без аргумента `filename` сообщения выводятся в консоль:

```python
from src.decorators import log

@log
def add(x, y):
    return x + y

add(1, 2)  # в консоль: add ok
```

### Логирование в файл

Если передать `filename`, записи добавляются в указанный файл:

```python
@log(filename="mylog.txt")
def my_function(x, y):
    return x + y

my_function(1, 2)  # в файл: my_function ok
```

При успешном выполнении пишется `имя_функции ok`, при ошибке - `имя_функции error: текст ошибки. Inputs: аргументы, именованные аргументы`, после чего исключение пробрасывается дальше.

## Модуль utils

Модуль `src/utils.py` содержит функцию `load_transactions(file_path)`, которая читает JSON-файл с транзакциями и возвращает список словарей. Если файл не найден, пустой, содержит некорректный JSON или данные не являются списком словарей, возвращается пустой список.

```python
from src.utils import load_transactions

transactions = load_transactions("data/operations.json")
```

## Логирование

Модули `src/masks.py` и `src/utils.py` используют отдельные логеры `logging` с уровнем `DEBUG`. Логи пишутся в файлы `logs/masks.log` и `logs/utils.log` (папка `logs` создаётся автоматически в корне проекта). Формат записи: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`. Файлы логов перезаписываются при каждом запуске приложения. Успешные операции логируются с уровнем `INFO`, ошибки — с уровнем `ERROR`. Файлы `*.log` добавлены в `.gitignore`.

## Модуль readers

Модуль `src/readers.py` содержит функции для считывания финансовых операций из CSV- и Excel-файлов. Обе функции возвращают список словарей с транзакциями, пропускают полностью пустые строки и заменяют отсутствующие значения на `None`.

`read_transactions_csv(file_path)` читает CSV-файл с разделителем `;`:

```python
from src.readers import read_transactions_csv

transactions = read_transactions_csv("data/transactions.csv")
```

`read_transactions_excel(file_path)` читает XLSX-файл:

```python
from src.readers import read_transactions_excel

transactions = read_transactions_excel("data/transactions_excel.xlsx")
```

Для работы используются библиотеки `pandas` и `openpyxl`, они добавлены в зависимости проекта.

## Модуль processing

Модуль `src/processing.py` содержит функции фильтрации, сортировки, поиска и подсчёта банковских операций.

`process_bank_search(data, search)` ищет операции, в описании которых встречается заданная строка или регулярное выражение, с помощью библиотеки `re` без учёта регистра:

```python
from src.processing import process_bank_search

transactions = process_bank_search(operations, "перевод")
```

`process_bank_operations(data, categories)` подсчитывает количество операций по каждой категории из поля `description` с использованием `Counter` из библиотеки `collections`:

```python
from src.processing import process_bank_operations

counts = process_bank_operations(operations, ["Открытие вклада", "Перевод организации"])
```

## Модуль main

Модуль `src/main.py` содержит функцию `main()`, которая запускает диалог с пользователем и связывает чтение файлов, фильтрацию и вывод операций.

Запуск:

```
poetry run python -m src.main
```

Программа предлагает выбрать источник данных (JSON, CSV или XLSX), запрашивает статус операции, при необходимости сортирует операции по дате, оставляет только рублёвые операции и фильтрует их по слову в описании. Результат выводится с замаскированными реквизитами и суммой в валюте операции.

## Модули product, category и catalog

Модуль `src/product.py` содержит класс `Product` с атрибутами `name`, `description`, `price` и `quantity`.

Модуль `src/category.py` содержит класс `Category` с атрибутами `name`, `description` и `products`. Класс ведет общие счетчики `category_count` и `product_count`: при создании категории первый увеличивается на 1, а второй на количество товаров в ее списке.

```python
from src.category import Category
from src.product import Product

phone = Product("Iphone 15", "512GB, Gray space", 210000.0, 8)
smartphones = Category("Смартфоны", "Мобильные телефоны", [phone])

print(Category.category_count)  # 1
print(Category.product_count)  # 1
```

Модуль `src/catalog.py` содержит функцию `load_categories_from_json(file_path)`, которая читает JSON с категориями и товарами из `data/products.json` и создает объекты `Category` и `Product`. Если файл не найден, содержит некорректный JSON или данные не являются списком, функция возвращает пустой список.

Демонстрационный сценарий из задания находится в файле `14.1_main.py`. Запуск:

```
poetry run python 14.1_main.py
```

## Модуль external_api

Модуль `src/external_api.py` содержит функцию `convert_to_rubles(transaction)`, которая возвращает сумму транзакции в рублях (`float`). Для транзакций в RUB сумма возвращается как есть, для USD и EUR выполняется запрос к Exchange Rates Data API.

### Переменные окружения

Скопируйте `.env.example` в `.env` и укажите ключ Exchange Rates Data API (https://apilayer.com/marketplace/exchangerates_data-api):

```
API_KEY=ваш_ключ
```

Файл `.env` добавлен в `.gitignore` и не попадает в репозиторий.

```python
from src.external_api import convert_to_rubles

transaction = {
    "operationAmount": {"amount": "100.00", "currency": {"name": "USD", "code": "USD"}}
}
print(convert_to_rubles(transaction))
```

## Данные

Файл с банковскими операциями в формате JSON находится в `data/operations.json`. Примеры данных для CSV- и XLSX-форматов находятся в `data/transactions.csv` и `data/transactions_excel.xlsx`. Категории и товары учебного интернет-магазина находятся в `data/products.json`.

## Тестирование:

Тесты написаны с использованием `pytest`, фикстур, параметризации, `Mock` и `patch`. Тесты находятся в каталоге `tests/`.

Запуск тестов:
```
poetry run pytest
```

Запуск тестов с отчетом о покрытии:
```
poetry run pytest --cov=src --cov-report=html:coverage_report --cov-report=term-missing
```

HTML-отчет о покрытии сохраняется в каталоге `coverage_report/` — откройте файл `coverage_report/index.html`.

Проверка кода линтерами и типами:
```
poetry run flake8 src tests
poetry run isort --check-only src tests
poetry run mypy src tests
```
