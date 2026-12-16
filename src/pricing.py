from datetime import date


def shipping_fee(subtotal, base_fee, free_threshold):
    if free_threshold is not None and subtotal >= free_threshold:
        return 0
    return base_fee


def coupon_discount(subtotal, coupon, today=None):
    if coupon is None:
        return 0
    today = (today or date.today()).isoformat()
    if not (coupon["start_date"] <= today <= coupon["end_date"]):
        return 0
    if subtotal < coupon["min_order_value"]:
        return 0
    if coupon["discount_type"] == "percent":
        d = subtotal * coupon["discount_value"] / 100
    else:
        d = coupon["discount_value"]
    if coupon.get("max_discount") is not None:
        d = min(d, coupon["max_discount"])
    return min(d, subtotal)


def final_price(subtotal, store, coupon=None, today=None):
    ship = shipping_fee(subtotal, store["base_shipping_fee"],
                        store["free_shipping_threshold"])
    disc = coupon_discount(subtotal, coupon, today)
    return max(0, subtotal + ship - disc)
