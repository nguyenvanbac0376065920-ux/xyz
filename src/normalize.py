import re


def normalize(name):
    """Chuẩn hóa tên: chữ thường, bỏ ký tự đặc biệt, gọn khoảng trắng."""
    name = name.lower()
    name = re.sub(r"[^\w\s]", " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name
