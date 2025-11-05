import random
from typing import Dict
from time import time, sleep
from collections import deque


class SlidingWindowRateLimiter:
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        self.user_messages: Dict[str, deque] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        if user_id not in self.user_messages:
            return

        window = self.user_messages[user_id]

        # delete all time stamps older than window_size seconds
        while window and current_time - window[0] > self.window_size:
            window.popleft()

        # if queue is empty, delete user record
        if not window:
            del self.user_messages[user_id]

    def can_send_message(self, user_id: str) -> bool:
        current_time = time()
        self._cleanup_window(user_id, current_time)

        # if no prior messages from the user or less than limit, allow sending
        if user_id not in self.user_messages or len(self.user_messages[user_id]) < self.max_requests:
            return True

        return False

    def record_message(self, user_id: str) -> bool:
        current_time = time()
        allowed = self.can_send_message(user_id)

        if allowed:
            if user_id not in self.user_messages:
                self.user_messages[user_id] = deque()
            self.user_messages[user_id].append(current_time)
            return True
        return False

    def time_until_next_allowed(self, user_id: str) -> float:
        current_time = time()
        self._cleanup_window(user_id, current_time)

        if user_id not in self.user_messages:
            return 0.0

        # if user already sent some messages, calculate time to next allowed
        window = self.user_messages[user_id]
        if len(window) < self.max_requests:
            return 0.0

        oldest_time = window[0]
        wait_time = self.window_size - (current_time - oldest_time)
        return max(wait_time, 0.0)


# Demo

def test_rate_limiter():
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    print("\n=== Message stream simulation ===")
    for message_id in range(1, 11):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Message {message_id:2d} | User {user_id} | "
              f"{'✓' if result else f'x (Wait Time {wait_time:.1f}s)'}")

        sleep(random.uniform(0.1, 1.0))

    print("\n wait 4 seconds...")
    sleep(4)

    print("\n=== New batch of messages after delay ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Message {message_id:2d} | User {user_id} | "
              f"{'✓' if result else f'x (Wait Time {wait_time:.1f}с)'}")
        sleep(random.uniform(0.1, 1.0))


if __name__ == "__main__":
    test_rate_limiter()
