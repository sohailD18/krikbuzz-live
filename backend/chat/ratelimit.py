import threading
import time
from collections import defaultdict, deque

LIMIT, WINDOW = 5, 10.0
_hits = defaultdict(deque)
_lock = threading.Lock()


def allow(user_id, now=None):
    now = time.monotonic() if now is None else now
    with _lock:
        q = _hits[user_id]
        while q and now - q[0] >= WINDOW:
            q.popleft()
        if len(q) >= LIMIT:
            return False
        q.append(now)
        return True