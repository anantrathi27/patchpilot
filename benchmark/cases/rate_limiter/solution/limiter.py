from collections import defaultdict, deque


class RateLimiter:
    """Allow up to limit calls per user in any period of window seconds.

    A call stops counting once it is window seconds old. Rejected calls do not
    count towards the limit.
    """

    def __init__(self, limit, window):
        self.limit = limit
        self.window = window
        self._calls = defaultdict(deque)

    def allow(self, user, now):
        calls = self._calls[user]
        while calls and now - calls[0] >= self.window:
            calls.popleft()
        if len(calls) >= self.limit:
            return False
        calls.append(now)
        return True
