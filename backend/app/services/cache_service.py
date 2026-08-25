import time
import threading
from typing import Any, Optional, Dict, Tuple
from app.core.logging import logger

class CacheService:
    _instance: Optional["CacheService"] = None
    _lock = threading.Lock()

    def __init__(self):
        self._cache: Dict[str, Tuple[Any, float]] = {}
        self._lock = threading.Lock()

    @classmethod
    def get_instance(cls) -> "CacheService":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = CacheService()
        return cls._instance

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            if key not in self._cache:
                return None
            val, expiry = self._cache[key]
            if time.time() > expiry:
                del self._cache[key]
                return None
            return val

    def set(self, key: str, value: Any, ttl_seconds: int = 60) -> None:
        with self._lock:
            expiry = time.time() + ttl_seconds
            self._cache[key] = (value, expiry)

    def delete(self, key: str) -> None:
        with self._lock:
            if key in self._cache:
                del self._cache[key]

    def clear(self) -> None:
        with self._lock:
            self._cache.clear()

cache_service = CacheService.get_instance()
