"""Dashboard data and Streamlit rendering for active orders."""
import csv
import io
from datetime import date

from orders import list_orders_by_status

STATUSES = ("shipped", "processing", "delivered")
FILTER_OPTIONS = ("All", "Shipped", "Processing", "Delivered")
TABLE_COLUMNS = ("order_id", "product", "status", "placed")


def get_dashboard_data() -> dict:
    """Return deduplicated active orders, status counts, and oldest undelivered order."""
    active_orders = {}
    for status in STATUSES:
        for order in list_orders_by_status(status):
            if order.get("archived", 0) == 0:
                active_orders[order["order_id"]] = order

    orders = list(active_orders.values())
    status_counts = [
        {"status": status, "order_count": sum(order["status"] == status for order in orders)}
        for status in STATUSES
    ]
    undelivered = [order for order in orders if order["status"] != "delivered"]
    oldest_undelivered = min(
        undelivered,
        key=lambda order: date.fromisoformat(order["placed"]),
        default=None,
    )
    return {
        "orders": orders,
        "status_counts": status_counts,
        "oldest_undelivered": oldest_undelivered,
    }


def filter_orders(orders: list[dict], status: str) -> list[dict]:
    """Return rows matching a dashboard status filter, preserving input order."""
    if status == "All":
        return list(orders)
    return [order for order in orders if order["status"].casefold() == status.casefold()]


def orders_to_csv(orders: list[dict]) -> str:
    """Serialize only the dashboard's public order columns to CSV."""
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=TABLE_COLUMNS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(orders)
    return output.getvalue()


def render_dashboard() -> None:
    """Render the order dashboard with global metrics and filtered order rows."""
    import streamlit as st

    data = get_dashboard_data()
    orders = data["orders"]
    counts = {item["status"]: item["order_count"] for item in data["status_counts"]}

    metric_columns = st.columns(4)
    metric_values = (
        ("Total Active", len(orders)),
        ("Shipped", counts["shipped"]),
        ("Processing", counts["processing"]),
        ("Delivered", counts["delivered"]),
    )
    for column, (label, value) in zip(metric_columns, metric_values):
        column.metric(label, value)

    st.subheader("Orders by status")
    st.bar_chart(
        data["status_counts"],
        x="status",
        y="order_count",
        horizontal=True,
        alt="Active order counts by shipped, processing, and delivered status",
    )

    oldest = data["oldest_undelivered"]
    if oldest is None:
        st.info("No undelivered orders.")
    else:
        st.write(
            f"**Oldest undelivered order:** {oldest['order_id']} — "
            f"{oldest['product']} ({oldest['placed']})"
        )

    selected_status = st.selectbox("Filter orders by status", FILTER_OPTIONS, key="order_status_filter")
    filtered_orders = filter_orders(orders, selected_status)
    table_rows = [
        {
            "Order ID": order["order_id"],
            "Product": order["product"],
            "Status": order["status"],
            "Order date": order["placed"],
        }
        for order in filtered_orders
    ]
    if table_rows:
        st.dataframe(table_rows, hide_index=True, alt="Orders matching the selected status filter")
    else:
        st.info("No orders match this status filter.")
    st.download_button(
        "Download CSV",
        data=orders_to_csv(filtered_orders),
        file_name="orders.csv",
        mime="text/csv",
        key="download_filtered_orders",
    )
