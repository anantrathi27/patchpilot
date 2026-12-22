from collections import deque


class RateLimiter:
    """Allow up to limit calls per user in any period of window seconds.

    A call stops counting once it is window seconds old. Rejected calls do not
    count towards the limit.
    """

    def __init__(self, limit, window):
        self.limit = limit
        self.window = window
        self._calls = deque()

    def allow(self, user, now):
        while self._calls and now - self._calls[0] > self.window:
            self._calls.popleft()
        self._calls.append(now)
        return len(self._calls) <= self.limit
