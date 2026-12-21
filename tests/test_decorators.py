from pathlib import Path

import pytest

from src.decorators import log


def test_log_to_console(capsys: pytest.CaptureFixture[str]) -> None:
    @log()
    def add(x: int, y: int) -> int:
        return x + y

    assert add(1, 2) == 3
    assert capsys.readouterr().out == "add ok\n"


def test_log_without_parentheses(capsys: pytest.CaptureFixture[str]) -> None:
    @log
    def add(x: int, y: int) -> int:
        return x + y

    assert add(2, 3) == 5
    assert capsys.readouterr().out == "add ok\n"


def test_log_to_file(tmp_path: Path) -> None:
    log_file = tmp_path / "mylog.txt"

    @log(filename=str(log_file))
    def multiply(x: int, y: int) -> int:
        return x * y

    assert multiply(3, 4) == 12
    assert log_file.read_text(encoding="utf-8") == "multiply ok\n"


def test_log_to_file_appends(tmp_path: Path) -> None:
    log_file = tmp_path / "mylog.txt"

    @log(filename=str(log_file))
    def add(x: int, y: int) -> int:
        return x + y

    add(1, 2)
    add(3, 4)
    assert log_file.read_text(encoding="utf-8").splitlines() == ["add ok", "add ok"]


def test_log_error_to_console(capsys: pytest.CaptureFixture[str]) -> None:
    @log()
    def divide(a: int, b: int) -> float:
        return a / b

    with pytest.raises(ZeroDivisionError):
        divide(1, 0)

    assert "divide error: division by zero. Inputs: (1, 0), {}" in capsys.readouterr().out


def test_log_error_to_file(tmp_path: Path) -> None:
    log_file = tmp_path / "errors.txt"

    @log(filename=str(log_file))
    def fail(message: str) -> None:
        raise ValueError(message)

    with pytest.raises(ValueError):
        fail("boom")

    content = log_file.read_text(encoding="utf-8")
    assert content == "fail error: boom. Inputs: ('boom',), {}\n"


@pytest.mark.parametrize(
    ("args", "kwargs", "expected_inputs"),
    [
        ((), {}, "(), {}"),
        ((1,), {}, "(1,), {}"),
        ((1, 2), {"scale": 3}, "(1, 2), {'scale': 3}"),
    ],
)
def test_log_error_inputs(
    capsys: pytest.CaptureFixture[str],
    args: tuple,
    kwargs: dict,
    expected_inputs: str,
) -> None:
    @log()
    def fail(*fn_args: object, **fn_kwargs: object) -> None:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        fail(*args, **kwargs)

    assert f"Inputs: {expected_inputs}" in capsys.readouterr().out


def test_log_preserves_function_metadata() -> None:
    @log()
    def documented(value: int) -> int:
        """Возвращает переданное значение."""
        return value

    assert documented.__name__ == "documented"
    assert documented.__doc__ == "Возвращает переданное значение."
