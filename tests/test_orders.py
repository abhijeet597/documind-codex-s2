from orders import find_order, list_orders_by_status


def test_known_order_is_found():
    assert find_order("ORD-1002")["customer"] == "Ben Lim"


def test_unknown_order_returns_none():
    assert find_order("ORD-9999") is None


def test_orders_by_status_returns_matching_active_orders():
    orders = list_orders_by_status("shipped")
    assert orders
    assert all(order["status"] == "shipped" and order["archived"] == 0 for order in orders)


def test_orders_by_unknown_status_returns_empty_list():
    assert list_orders_by_status("unknown-status") == []
