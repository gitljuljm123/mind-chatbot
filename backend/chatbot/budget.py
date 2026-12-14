"""In-process limits for the single-worker local app. No conversations stored."""
import secrets
from dataclasses import dataclass
from decimal import Decimal, ROUND_UP
from threading import Lock
from time import monotonic

from backend import config
from backend.schemas.chat import ChatUsage


def estimate(total: int, output: int | None) -> Decimal:
    if type(output) is not int or not 0 <= output <= total:
        return total * max(config.INPUT_RATE, config.OUTPUT_RATE) / 1_000_000
    return ((total - output) * config.INPUT_RATE + output * config.OUTPUT_RATE) / 1_000_000


def reservation_cost(amount: int) -> Decimal:
    return estimate(amount, min(amount, config.OUTPUT_LIMIT))


@dataclass
class Usage:
    expires: float
    requests: int = 0
    tokens: int = 0
    cost: Decimal = Decimal(0)
    busy: bool = False


class Budget:
    def __init__(self):
        self.sessions = {}
        self.requests = 0
        self.cost = Decimal(0)
        self.lock = Lock()

    def create(self):
        now = monotonic()
        with self.lock:
            self.sessions = {k: v for k, v in self.sessions.items() if v.expires > now or v.busy}
            if len(self.sessions) >= 256:
                return None
            token = secrets.token_hex(24)
            self.sessions[token] = Usage(now + 3600)
            return token

    def reserve(self, token, amount):
        with self.lock:
            usage = self.sessions.get(token)
            cost = reservation_cost(amount)
            if (not usage or usage.expires <= monotonic() or usage.busy
                    or amount <= 0 or self.cost + cost > config.PROCESS_USD
                    or self.requests >= config.PROCESS_LIMIT
                    or usage.requests >= config.REQUEST_LIMIT
                    or usage.tokens + amount > config.TOKEN_LIMIT):
                return False
            self.requests += 1
            self.cost += cost
            usage.requests += 1
            usage.tokens += amount
            usage.cost += cost
            usage.busy = True
            return True

    def finish(self, token, reserved, actual, output=None):
        with self.lock:
            usage = self.sessions[token]
            if type(actual) is int and actual > 0:
                usage.tokens += actual - reserved
                change = estimate(actual, output) - reservation_cost(reserved)
                usage.cost += change
                self.cost += change
            usage.busy = False

    def summary(self, token) -> ChatUsage | None:
        with self.lock:
            usage = self.sessions.get(token)
            if not usage or usage.expires <= monotonic():
                return None
            return ChatUsage(requests=usage.requests, tokens=usage.tokens,
                             estimated_usd=usage.cost.quantize(Decimal("0.000001"), rounding=ROUND_UP))


budget = Budget()
