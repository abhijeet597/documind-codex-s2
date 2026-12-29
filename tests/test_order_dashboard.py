import sys
from types import SimpleNamespace

import order_dashboard
from order_dashboard import filter_orders, get_dashboard_data, orders_to_csv


def test_get_dashboard_data_deduplicates_and_finds_oldest_undelivered(monkeypatch):
    orders_by_status = {
        "shipped": [
            {"order_id": "ORD-1", "product": "Lamp", "status": "shipped", "placed": "2026-02-10", "archived": 0},
        ],
        "processing": [
            {"order_id": "ORD-2", "product": "Bag", "status": "processing", "placed": "2026-02-01", "archived": 0},
            {"order_id": "ORD-3", "product": "Case", "status": "processing", "placed": "2026-02-02", "archived": 1},
        ],
        "delivered": [
            {"order_id": "ORD-4", "product": "Watch", "status": "delivered", "placed": "2026-01-01", "archived": 0},
        ],
    }
    monkeypatch.setattr(order_dashboard, "list_orders_by_status", orders_by_status.get)

    data = get_dashboard_data()

    assert [order["order_id"] for order in data["orders"]] == ["ORD-1", "ORD-2", "ORD-4"]
    assert data["oldest_undelivered"]["order_id"] == "ORD-2"
    assert data["status_counts"] == [
        {"status": "shipped", "order_count": 1},
        {"status": "processing", "order_count": 1},
        {"status": "delivered", "order_count": 1},
    ]


def test_get_dashboard_data_handles_empty_and_all_delivered(monkeypatch):
    monkeypatch.setattr(order_dashboard, "list_orders_by_status", lambda _status: [])
    empty = get_dashboard_data()
    assert empty["orders"] == []
    assert empty["oldest_undelivered"] is None
    assert all(item["order_count"] == 0 for item in empty["status_counts"])

    delivered_order = {
        "order_id": "ORD-8",
        "product": "Mug",
        "status": "delivered",
        "placed": "2026-01-03",
        "archived": 0,
    }
    monkeypatch.setattr(
        order_dashboard,
        "list_orders_by_status",
        lambda status: [delivered_order] if status == "delivered" else [],
    )
    delivered = get_dashboard_data()
    assert delivered["orders"] == [delivered_order]
    assert delivered["oldest_undelivered"] is None


def test_filter_orders_returns_only_selected_status():
    orders = [
        {"order_id": "ORD-1", "status": "shipped"},
        {"order_id": "ORD-2", "status": "processing"},
    ]

    assert filter_orders(orders, "Processing") == [orders[1]]
    assert filter_orders(orders, "All") == orders


def test_orders_to_csv_exports_only_order_columns_and_given_rows():
    csv_text = orders_to_csv(
        [
            {
                "order_id": "ORD-1",
                "product": "Lamp",
                "status": "shipped",
                "placed": "2026-02-10",
                "customer": "Sensitive name",
            }
        ]
    )

    assert csv_text.splitlines() == [
        "order_id,product,status,placed",
        "ORD-1,Lamp,shipped,2026-02-10",
    ]
    assert "Sensitive name" not in csv_text


def test_render_dashboard_keeps_global_metrics_and_chart_when_filtering(monkeypatch):
    all_orders = [
        {"order_id": "ORD-1", "product": "Lamp", "status": "shipped", "placed": "2026-02-10"},
        {"order_id": "ORD-2", "product": "Bag", "status": "processing", "placed": "2026-02-01"},
    ]
    dashboard_data = {
        "orders": all_orders,
        "status_counts": [
            {"status": "shipped", "order_count": 1},
            {"status": "processing", "order_count": 1},
            {"status": "delivered", "order_count": 0},
        ],
        "oldest_undelivered": all_orders[1],
    }
    calls = {"metrics": [], "charts": [], "tables": [], "downloads": []}
    fake_streamlit = SimpleNamespace(
        columns=lambda _count: [
            SimpleNamespace(metric=lambda label, value: calls["metrics"].append((label, value)))
            for _ in range(4)
        ],
        subheader=lambda _text: None,
        bar_chart=lambda data, **_kwargs: calls["charts"].append(data),
        write=lambda _text: None,
        selectbox=lambda *_args, **_kwargs: "Shipped",
        dataframe=lambda rows, **_kwargs: calls["tables"].append(rows),
        info=lambda _text: None,
        download_button=lambda label, **kwargs: calls["downloads"].append((label, kwargs)),
    )
    monkeypatch.setitem(sys.modules, "streamlit", fake_streamlit)
    monkeypatch.setattr(order_dashboard, "get_dashboard_data", lambda: dashboard_data)

    order_dashboard.render_dashboard()

    assert calls["metrics"] == [
        ("Total Active", 2),
        ("Shipped", 1),
        ("Processing", 1),
        ("Delivered", 0),
    ]
    assert calls["charts"] == [dashboard_data["status_counts"]]
    assert calls["tables"] == [[
        {"Order ID": "ORD-1", "Product": "Lamp", "Status": "shipped", "Order date": "2026-02-10"}
    ]]
    assert "ORD-1" in calls["downloads"][0][1]["data"]
    assert "ORD-2" not in calls["downloads"][0][1]["data"]
