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
