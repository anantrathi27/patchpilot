from limiter import RateLimiter


def test_call_expires_exactly_at_window():
    limiter = RateLimiter(1, 10)
    assert limiter.allow("a", 0)
    assert not limiter.allow("a", 9)
    assert limiter.allow("a", 10)


def test_rejected_calls_do_not_count():
    limiter = RateLimiter(1, 10)
    assert limiter.allow("a", 0)
    assert not limiter.allow("a", 5)
    assert limiter.allow("a", 11)
