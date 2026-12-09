from cache import TTLCache, process_commands


def test_set_and_get():
    assert process_commands(["SET user_1 bob", "GET user_1"]) == [
        {"status": "ok"},
        {"value": "bob"},
    ]


def test_missing_key_returns_none():
    assert process_commands(["GET nope"]) == [{"value": None}]


def test_ttl_expiry():
    out = process_commands(["SET 100 k1 v1 10", "GET 105 k1", "GET 110 k1"])
    assert out == [{"status": "ok"}, {"value": "v1"}, {"value": None}]


def test_delete():
    out = process_commands(["SET 100 k1 v1 10", "DELETE k1", "GET 106 k1"])
    assert out == [{"status": "ok"}, {"status": "deleted"}, {"value": None}]


def test_hits_and_misses():
    out = process_commands(["SET a 10", "GET a", "GET missing", "STATS"])
    assert out[-1] == {"hits": 1, "misses": 1}


def test_report_drops_expired_keys():
    out = process_commands(
        ["SET 0 a 1 5", "SET 0 b 2 50", "SET c 3", "REPORT 10"]
    )
    assert out[-1] == {"keys": 2, "items": ["b", "c"]}


def test_invalid_commands_do_not_crash():
    out = process_commands(["FOO bar", "SET a", "GET x y z", "SET abc k v 5"])
    assert all("error" in r for r in out)


def test_class_directly():
    c = TTLCache()
    c.set("x", 1, now=0, ttl=3)
    assert c.get("x", now=2) == 1
    assert c.get("x", now=3) is None
    assert c.stats() == {"hits": 1, "misses": 1}
