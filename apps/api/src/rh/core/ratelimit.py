"""Request rate limiting (brute-force and abuse protection, PLAN.md §8/§9).

Routes call :func:`enforce` with a limiter from :func:`get_rate_limiter`::

    from rh.core.ratelimit import RateLimiterDep, client_ip, enforce

    @router.post("/login")
    async def login(request: Request, limiter: RateLimiterDep, settings: SettingsDep):
        await enforce(limiter, "login:ip", client_ip(request), settings.rate_limit_login_ip)

A limit is a ``"<count>/<seconds>"`` string from settings (``RATE_LIMIT_*``). Over the
limit, :func:`enforce` raises ``429 RATE_LIMITED`` with a ``Retry-After`` header.

Backends implement the :class:`RateLimiter` protocol. Only :class:`InMemoryRateLimiter`
exists today: a sliding-window log kept **per process**. With several workers or
replicas each one counts separately, so the effective limit is multiplied by the number
of processes, and counters reset on restart. A Redis backend (sorted set per key:
``ZREMRANGEBYSCORE`` + ``ZCARD`` + ``ZADD`` + ``EXPIRE`` in one ``MULTI``) can implement
the same three methods; select it with ``RATE_LIMIT_BACKEND`` once added.

The limiter instance lives on ``app.state.rate_limiter`` (created by ``create_app``), so
every app - and every test - gets its own counters.

Client IP: ``request.client.host``. Behind a reverse proxy run uvicorn with
``--proxy-headers --forwarded-allow-ips=<proxy address>`` so this is the real client
address, and never trust ``X-Forwarded-For`` from anyone else.
"""

from __future__ import annotations

import math
import time
from collections import OrderedDict, deque
from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Protocol

from fastapi import Depends, Request

from rh.core.config import Settings, get_settings
from rh.core.errors import TooManyRequestsError


@dataclass(frozen=True)
class Rate:
    """``limit`` events per ``window_seconds`` (sliding window)."""

    limit: int
    window_seconds: int

    @classmethod
    def parse(cls, value: str) -> Rate:
        try:
            count, seconds = (int(part) for part in value.split("/", 1))
        except ValueError as exc:
            raise ValueError(f"Invalid rate {value!r}; expected '<count>/<seconds>'.") from exc
        if count < 1 or seconds < 1:
            raise ValueError(f"Invalid rate {value!r}; count and seconds must be >= 1.")
        return cls(limit=count, window_seconds=seconds)


class RateLimiter(Protocol):
    async def hit(self, key: str, rate: Rate) -> float | None:
        """Record one event for ``key``. Returns ``None`` when allowed, otherwise the
        seconds until the next event would be allowed (the event is then not recorded)."""
        ...

    async def peek(self, key: str, rate: Rate) -> float | None:
        """Like :meth:`hit` but records nothing."""
        ...

    async def reset(self, key: str) -> None:
        """Forget every event of ``key``."""
        ...


class InMemoryRateLimiter:
    """Sliding-window log in process memory. See the module docstring for its limits.

    Memory is bounded: at most ``limit`` timestamps per key and at most ``max_keys``
    keys (expired keys are purged first, then the least recently used ones).
    Methods contain no ``await``, so they are atomic within one event loop.
    """

    def __init__(
        self, *, max_keys: int = 100_000, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._events: OrderedDict[str, deque[float]] = OrderedDict()
        self._max_keys = max_keys
        self._clock = clock

    def __len__(self) -> int:
        return len(self._events)

    def _window(self, key: str, rate: Rate, now: float) -> deque[float]:
        events = self._events.get(key)
        if events is None:
            events = deque()
        cutoff = now - rate.window_seconds
        while events and events[0] <= cutoff:
            events.popleft()
        return events

    def _retry_after(self, events: deque[float], rate: Rate, now: float) -> float | None:
        if len(events) < rate.limit:
            return None
        return max(events[-rate.limit] + rate.window_seconds - now, 0.001)

    def _store(self, key: str, events: deque[float], now: float) -> None:
        self._events[key] = events
        self._events.move_to_end(key)
        if len(self._events) > self._max_keys:
            self._purge(now)

    def _purge(self, now: float) -> None:
        # Drop keys whose newest event is older than an hour (longer than any sane
        # window), then the least recently used keys until we are under the cap.
        for stale in [k for k, ev in self._events.items() if not ev or ev[-1] < now - 3600]:
            del self._events[stale]
        while len(self._events) > self._max_keys:
            self._events.popitem(last=False)

    async def hit(self, key: str, rate: Rate) -> float | None:
        now = self._clock()
        events = self._window(key, rate, now)
        retry = self._retry_after(events, rate, now)
        if retry is None:
            events.append(now)
            # Never keep more timestamps than the limit needs.
            while len(events) > rate.limit:
                events.popleft()
        self._store(key, events, now)
        return retry

    async def peek(self, key: str, rate: Rate) -> float | None:
        now = self._clock()
        if key not in self._events:
            return None
        events = self._window(key, rate, now)
        return self._retry_after(events, rate, now)

    async def reset(self, key: str) -> None:
        self._events.pop(key, None)


class _DisabledRateLimiter:
    async def hit(self, key: str, rate: Rate) -> float | None:
        return None

    async def peek(self, key: str, rate: Rate) -> float | None:
        return None

    async def reset(self, key: str) -> None:
        return None


def build_rate_limiter(settings: Settings) -> RateLimiter:
    """The backend selected by ``RATE_LIMIT_BACKEND`` (only ``memory`` today)."""
    return InMemoryRateLimiter()


def get_rate_limiter(
    request: Request, settings: Annotated[Settings, Depends(get_settings)]
) -> RateLimiter:
    """FastAPI dependency: the app's limiter, or a no-op when ``RATE_LIMIT_ENABLED=false``."""
    if not settings.rate_limit_enabled:
        return _DisabledRateLimiter()
    limiter = getattr(request.app.state, "rate_limiter", None)
    if limiter is None:
        limiter = request.app.state.rate_limiter = build_rate_limiter(settings)
    return limiter


RateLimiterDep = Annotated[RateLimiter, Depends(get_rate_limiter)]


def client_ip(request: Request) -> str:
    """The client address used as rate-limit key (see the module docstring)."""
    return request.client.host if request.client else "unknown"


def _too_many(retry_after: float) -> TooManyRequestsError:
    return TooManyRequestsError(
        "Too many requests. Try again later.",
        code="RATE_LIMITED",
        retry_after=math.ceil(retry_after),
    )


async def enforce(
    limiter: RateLimiter, scope: str, identity: str, rate: str | Rate, *, consume: bool = True
) -> None:
    """Count one event of ``identity`` in ``scope``; 429 ``RATE_LIMITED`` over ``rate``.

    With ``consume=False`` only checks (use with :func:`record` to count failures only).
    """
    parsed = Rate.parse(rate) if isinstance(rate, str) else rate
    key = f"{scope}:{identity}"
    retry = await (limiter.hit(key, parsed) if consume else limiter.peek(key, parsed))
    if retry is not None:
        raise _too_many(retry)


async def record(limiter: RateLimiter, scope: str, identity: str, rate: str | Rate) -> None:
    """Count one event without raising (e.g. a failed login, checked by ``enforce``)."""
    parsed = Rate.parse(rate) if isinstance(rate, str) else rate
    await limiter.hit(f"{scope}:{identity}", parsed)
