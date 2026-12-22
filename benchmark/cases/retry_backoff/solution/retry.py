import time


def retry(action, attempts=3, delay=1, sleep=time.sleep):
    """Call action until it succeeds, at most attempts times in total.

    Waits delay seconds after the first failure and doubles the wait each time.
    Does not wait after the last failure, and raises that failure's exception.
    """
    for attempt in range(attempts):
        try:
            return action()
        except Exception:
            if attempt == attempts - 1:
                raise
            sleep(delay * 2**attempt)
