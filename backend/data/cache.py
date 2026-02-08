"""
Simple in-memory cache with TTL
"""
from typing import Any, Optional
from datetime import datetime, timedelta
import json


class SimpleCache:
    def __init__(self):
        self._cache = {}

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired"""
        if key in self._cache:
            value, expiry = self._cache[key]
            if datetime.now() < expiry:
                return value
            else:
                # Remove expired entry
                del self._cache[key]
        return None

    def set(self, key: str, value: Any, ttl_seconds: int):
        """Set value in cache with TTL"""
        expiry = datetime.now() + timedelta(seconds=ttl_seconds)
        self._cache[key] = (value, expiry)

    def delete(self, key: str):
        """Delete key from cache"""
        if key in self._cache:
            del self._cache[key]

    def clear(self):
        """Clear all cache"""
        self._cache.clear()

    def keys(self):
        """Get all cache keys"""
        return list(self._cache.keys())

    def stats(self):
        """Get cache statistics"""
        now = datetime.now()
        total = len(self._cache)
        expired = sum(1 for _, (_, expiry) in self._cache.items() if expiry <= now)

        return {
            "total_keys": total,
            "active_keys": total - expired,
            "expired_keys": expired
        }


# Create singleton instance
cache = SimpleCache()
