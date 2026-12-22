from limiter import RateLimiter


def test_limit_for_one_user():
    limiter = RateLimiter(2, 10)
    assert [limiter.allow("a", t) for t in (0, 1, 2)] == [True, True, False]


def test_users_are_independent():
    limiter = RateLimiter(1, 10)
    assert limiter.allow("a", 0)
    assert limiter.allow("b", 0)
