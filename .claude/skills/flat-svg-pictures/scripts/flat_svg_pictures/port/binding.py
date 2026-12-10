"""The slot through which the composition root (cli/wiring.py) hands each port its adapter."""
from __future__ import annotations

from contextlib import contextmanager
from typing import Callable, Generic, Iterator, Optional, TypeVar

T = TypeVar('T')


class Slot(Generic[T]):
    """One adapter for one port. cli/wiring.py binds a factory (usually the adapter class); the first use() builds the
    adapter, so a command builds only the adapters it needs. Use cases call use() at call time, never at import time,
    so a test double installed with bound() is what runs."""

    def __init__(self, port: str) -> None:
        self._port = port
        self._factory: Optional[Callable[[], T]] = None
        self._adapter: Optional[T] = None

    def bind(self, factory: Callable[[], T]) -> None:
        self._factory, self._adapter = factory, None

    def __call__(self) -> T:
        if self._adapter is None:
            if self._factory is None:
                raise RuntimeError('no adapter is bound to the {} port; importing the cli package wires them'.format(
                    self._port))
            self._adapter = self._factory()
        return self._adapter

    @contextmanager
    def bound(self, adapter: T) -> Iterator[T]:
        """Inside the with block, use() returns `adapter` (a test double) instead of the bound one."""
        previous = self._adapter
        self._adapter = adapter
        try:
            yield adapter
        finally:
            self._adapter = previous
