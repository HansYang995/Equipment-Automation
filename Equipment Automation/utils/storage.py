from __future__ import annotations

from threading import RLock
from typing import Any


class DeviceStore:
    """Thread-safe shared storage for latest device payloads."""

    def __init__(self) -> None:
        self._data: dict[str, dict[str, Any]] = {}
        self._lock = RLock()

    def update(self, imei: str, payload: dict[str, Any]) -> None:
        with self._lock:
            self._data[imei] = payload

    def get(self, imei: str) -> dict[str, Any] | None:
        with self._lock:
            return self._data.get(imei)

    def contains(self, imei: str) -> bool:
        with self._lock:
            return imei in self._data

    def snapshot(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._data.values())


device_data = DeviceStore()
