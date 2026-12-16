from src.normalize import normalize
from src.hashtable import HashTable
from src.inverted_index import build_inverted_index, search_index


def test_normalize():
    assert normalize("  Logitech  MX-Master 3S!! ") == "logitech mx master 3s"


def test_alias_maps_to_same_product():
    t = HashTable()
    t.put(normalize("Logitech MX Master 3S"), 101)
    t.put(normalize("Logitech MX Master 3S Wireless Mouse"), 101)
    t.put(normalize("Logitech MX Master 3S Graphite"), 102)
    assert t.get("logitech mx master 3s") == 101
    assert t.get("logitech mx master 3s wireless mouse") == 101
    # biến thể màu khác không bị gộp nhầm
    assert t.get("logitech mx master 3s graphite") == 102


def test_collision_is_handled():
    t = HashTable(size=1)  # size = 1 nên mọi khóa đều va chạm
    for i in range(20):
        t.put(f"key{i}", i)
    assert all(t.get(f"key{i}") == i for i in range(20))
    assert t.collisions > 0


def test_inverted_index():
    idx = build_inverted_index([(101, "logitech mouse"),
                                (105, "logitech keyboard"),
                                (210, "keyboard")])
    assert search_index(idx, "logitech") == [101, 105]
    assert search_index(idx, "logitech keyboard") == [105]
