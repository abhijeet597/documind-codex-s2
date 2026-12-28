from orders import find_order


def test_known_order_is_found():
    assert find_order("ORD-1002")["customer"] == "Ben Lim"


def test_unknown_order_returns_none():
    assert find_order("ORD-9999") is None
