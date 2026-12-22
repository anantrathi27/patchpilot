from cache import LRUCache


def test_overwriting_keeps_an_entry():
    cache = LRUCache(2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    cache.put("c", 3)
    assert cache.get("a") == 10
    assert cache.get("b") is None


def test_missing_and_none_values():
    cache = LRUCache(1)
    assert cache.get("x", "default") == "default"
    cache.put("x", None)
    assert cache.get("x", "default") is None
    assert len(cache) == 1
