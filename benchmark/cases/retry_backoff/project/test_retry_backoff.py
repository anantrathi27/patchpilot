import pytest

from retry import retry


def test_last_error_is_raised():
    def fail():
        raise ConnectionError("down")

    with pytest.raises(ConnectionError):
        retry(fail, attempts=2, sleep=lambda seconds: None)
