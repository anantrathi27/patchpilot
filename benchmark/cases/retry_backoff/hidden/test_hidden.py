import pytest

from retry import retry


def test_waits_double_and_skip_the_last():
    waits, calls = [], []

    def fail():
        calls.append(1)
        raise ValueError(len(calls))

    with pytest.raises(ValueError, match="4"):
        retry(fail, attempts=4, delay=2, sleep=waits.append)
    assert waits == [2, 4, 8]
    assert len(calls) == 4


def test_success_returns_falsy_value():
    assert retry(lambda: 0, sleep=lambda seconds: None) == 0
