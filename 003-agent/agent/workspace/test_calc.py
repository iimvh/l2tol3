from calc import apply_discount, order_total


def test_order_total_no_discount():
    assert order_total([10, 20]) == 30


def test_order_total_with_discount():
    assert order_total([100, 50], 10) == 135.0


def test_apply_discount_rounding():
    assert apply_discount(19.99, 15) == 16.99
