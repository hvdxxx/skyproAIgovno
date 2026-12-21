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

## Тестирование:

Тесты написаны с использованием `pytest`, фикстур и параметризации. Тесты находятся в каталоге `tests/`.

Запуск тестов:
```
poetry run pytest
```

Запуск тестов с отчетом о покрытии:
```
poetry run pytest --cov=src --cov-report=html:coverage_report --cov-report=term-missing
```

HTML-отчет о покрытии сохраняется в каталоге `coverage_report/` — откройте файл `coverage_report/index.html`.
