from datetime import date
from src.pricing import final_price

store = {"base_shipping_fee": 80, "free_shipping_threshold": 1000}
coupon = {"discount_type": "percent", "discount_value": 10,
          "min_order_value": 1000, "max_discount": 100,
          "start_date": "2026-01-01", "end_date": "2027-12-31"}


def test_free_ship_and_capped_coupon():
    # 1200 + 0 ship - min(120, 100) = 1100
    assert final_price(1200, store, coupon, date(2026, 12, 15)) == 1100


def test_below_min_order_no_coupon():
    # 900 + 80 ship, không đủ điều kiện giảm giá
    assert final_price(900, store, coupon, date(2026, 12, 15)) == 980
