"""Декораторы для проекта."""

from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar, overload

P = ParamSpec("P")
R = TypeVar("R")


def _write_log(message: str, filename: str | None) -> None:
    """Записывает сообщение в файл или выводит его в консоль."""
    if filename is None:
        print(message)
        return

    with open(filename, "a", encoding="utf-8") as log_file:
        log_file.write(f"{message}\n")


@overload
def log(func: Callable[P, R], *, filename: str | None = None) -> Callable[P, R]:
    ...


@overload
def log(
    func: None = None, *, filename: str | None = None
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    ...


def log(
    func: Callable[P, R] | None = None,
    *,
    filename: str | None = None,
) -> Callable[P, R] | Callable[[Callable[P, R]], Callable[P, R]]:
    """Логирует результат работы функции или ошибку с входными параметрами."""

    def decorator(function: Callable[P, R]) -> Callable[P, R]:
        @wraps(function)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            try:
                result = function(*args, **kwargs)
            except Exception as error:
                message = f"{function.__name__} error: {error}. Inputs: {args}, {kwargs}"
                _write_log(message, filename)
                raise

            _write_log(f"{function.__name__} ok", filename)
            return result

        return wrapper

    if func is None:
        return decorator
    return decorator(func)
