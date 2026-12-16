from src.normalize import normalize


def build_inverted_index(products):
    """products: danh sách (product_id, tên). Trả về dict: từ khóa -> [product_id]."""
    index = {}
    for pid, name in products:
        for word in set(normalize(name).split()):
            index.setdefault(word, []).append(pid)
    return index


def search_index(index, query):
    """Tìm các sản phẩm chứa tất cả từ trong query."""
    words = normalize(query).split()
    if not words:
        return []
    result = set(index.get(words[0], []))
    for w in words[1:]:
        result &= set(index.get(w, []))
    return sorted(result)
