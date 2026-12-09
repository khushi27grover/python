"""In-Memory Cache with TTL Lite.

A small, Redis-inspired key-value store that supports:
  * SET / GET            - basic key-value storage
  * TTL                  - entries expire after a set number of seconds
  * hit / miss tracking  - STATS command
  * DELETE               - explicit removal
  * REPORT               - number of live keys and a sorted list of them

Time is passed in explicitly (as a number in the command) instead of read
from the system clock, which makes the cache fully deterministic and easy
to test. Expiry is lazy: an entry is removed when it is accessed or when
REPORT runs, so no background thread is needed.

Command format (one command per line):
    SET <key> <value>                   store with no expiry
    SET <now> <key> <value> <ttl>       store, expires at now + ttl
    GET <key>                           uses the last known time
    GET <now> <key>
    DELETE <key>
    DELETE <now> <key>
    STATS                               {"hits": n, "misses": n}
    REPORT [<now>]                      {"keys": n, "items": [...]}

Run:  python cache.py < commands.txt
"""

import json
import sys


class TTLCache:
    """Key-value store with optional per-key expiry and hit/miss counters."""

    def __init__(self):
        # key -> (value, expires_at or None)
        self._store = {}
        self.hits = 0
        self.misses = 0

    def set(self, key, value, now=0.0, ttl=None):
        expires_at = None if ttl is None else now + ttl
        self._store[key] = (value, expires_at)

    def get(self, key, now=0.0):
        entry = self._store.get(key)
        if entry is not None:
            value, expires_at = entry
            if expires_at is None or now < expires_at:
                self.hits += 1
                return value
            del self._store[key]  # lazy expiry
        self.misses += 1
        return None

    def delete(self, key):
        self._store.pop(key, None)

    def purge_expired(self, now):
        expired = [
            k for k, (_, exp) in self._store.items()
            if exp is not None and now >= exp
        ]
        for k in expired:
            del self._store[k]

    def report(self, now):
        self.purge_expired(now)
        return {"keys": len(self._store), "items": sorted(self._store)}

    def stats(self):
        return {"hits": self.hits, "misses": self.misses}


def process_commands(commands):
    """Run a list of command strings and return a list of result dicts."""
    cache = TTLCache()
    results = []
    current_time = 0.0

    for line in commands:
        parts = line.split()
        if not parts:
            continue
        cmd = parts[0].upper()

        try:
            if cmd == "SET" and len(parts) == 3:
                cache.set(parts[1], parts[2], now=current_time)
                results.append({"status": "ok"})

            elif cmd == "SET" and len(parts) == 5:
                current_time = float(parts[1])
                cache.set(parts[2], parts[3], now=current_time, ttl=float(parts[4]))
                results.append({"status": "ok"})

            elif cmd == "GET" and len(parts) == 2:
                results.append({"value": cache.get(parts[1], now=current_time)})

            elif cmd == "GET" and len(parts) == 3:
                current_time = float(parts[1])
                results.append({"value": cache.get(parts[2], now=current_time)})

            elif cmd == "DELETE" and len(parts) == 2:
                cache.delete(parts[1])
                results.append({"status": "deleted"})

            elif cmd == "DELETE" and len(parts) == 3:
                current_time = float(parts[1])
                cache.delete(parts[2])
                results.append({"status": "deleted"})

            elif cmd == "STATS" and len(parts) == 1:
                results.append(cache.stats())

            elif cmd == "REPORT" and len(parts) in (1, 2):
                if len(parts) == 2:
                    current_time = float(parts[1])
                results.append(cache.report(current_time))

            else:
                results.append({"error": f"Invalid command: {line.strip()}"})
        except ValueError:
            results.append({"error": f"Invalid number in command: {line.strip()}"})

    return results


def main():
    commands = sys.stdin.read().splitlines()
    print(json.dumps(process_commands(commands), separators=(",", ":")))


if __name__ == "__main__":
    main()
