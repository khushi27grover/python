# In-Memory Cache with TTL Lite

A simplified, Redis-inspired in-memory key-value cache written in Python, built as my project for the
**AICTE – EduSkills Virtual Internship** (Python Full Stack Development, 8 weeks, Nov–Dec 2026).

## Features
- `SET` / `GET` key-value storage backed by a Python dictionary
- **TTL**: entries expire after a set number of seconds (lazy expiry, no background thread)
- **Hit / miss tracking** via the `STATS` command
- `DELETE` to remove entries on demand
- `REPORT` to list the live keys and how many there are

## Command format
One command per line. Time is passed in explicitly, which keeps the cache deterministic and easy to test.

| Command | Meaning |
|---|---|
| `SET <key> <value>` | store with no expiry |
| `SET <now> <key> <value> <ttl>` | store; expires at `now + ttl` |
| `GET <key>` / `GET <now> <key>` | read a value (`null` if missing or expired) |
| `DELETE <key>` / `DELETE <now> <key>` | remove a key |
| `STATS` | `{"hits": n, "misses": n}` |
| `REPORT [<now>]` | `{"keys": n, "items": [...]}` after dropping expired keys |

## Usage
```bash
python cache.py < sample_commands.txt
```
Output for the included sample:
```json
[{"status":"ok"},{"status":"ok"},{"value":"v1"},{"value":null},{"value":null},{"hits":1,"misses":2},{"keys":1,"items":["k2"]}]
```

Or use it as a library:
```python
from cache import TTLCache

c = TTLCache()
c.set("session", "abc123", now=0, ttl=30)
c.get("session", now=10)   # "abc123"
c.get("session", now=30)   # None (expired)
c.stats()                  # {"hits": 1, "misses": 1}
```

## Tests
```bash
pip install pytest
pytest
```

## Project report
The full internship report is in `python-project-report.pdf`.

## Future scope
- LRU / LFU eviction policies
- Persistence to disk
- Network access, like Redis
- Thread safety with `threading.Lock`


