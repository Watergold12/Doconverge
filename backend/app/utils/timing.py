"""
Timing utilities.

Decorators and helpers for measuring execution time.
"""

import functools
import logging
import time
from typing import Callable, Any

logger = logging.getLogger(__name__)


def timed(func: Callable) -> Callable:
    """
    Decorator that logs the execution time of a function.

    Works with both sync and async functions. Logs at INFO level with
    the function name and duration in milliseconds.

    Usage::

        @timed
        async def my_slow_function():
            ...

        @timed
        def my_sync_function():
            ...
    """
    import asyncio

    if asyncio.iscoroutinefunction(func):
        @functools.wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.perf_counter()
            try:
                result = await func(*args, **kwargs)
                return result
            finally:
                duration_ms = (time.perf_counter() - start) * 1000
                logger.info(
                    f"{func.__qualname__} completed",
                    extra={"duration_ms": round(duration_ms, 2)},
                )
        return async_wrapper
    else:
        @functools.wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                duration_ms = (time.perf_counter() - start) * 1000
                logger.info(
                    f"{func.__qualname__} completed",
                    extra={"duration_ms": round(duration_ms, 2)},
                )
        return sync_wrapper


class Timer:
    """
    Context manager for timing code blocks.

    Usage::

        with Timer("my_operation") as t:
            do_work()
        print(f"Took {t.duration_ms:.2f} ms")
    """

    def __init__(self, name: str = "operation") -> None:
        self.name = name
        self.start_time: float = 0.0
        self.end_time: float = 0.0
        self.duration_ms: float = 0.0

    def __enter__(self) -> "Timer":
        self.start_time = time.perf_counter()
        return self

    def __exit__(self, *args: Any) -> None:
        self.end_time = time.perf_counter()
        self.duration_ms = (self.end_time - self.start_time) * 1000
        logger.info(
            f"Timer '{self.name}' completed",
            extra={"duration_ms": round(self.duration_ms, 2)},
        )
