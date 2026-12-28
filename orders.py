"""Looks up orders in support.db."""
import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("support.db")


def find_order(order_id: str) -> dict | None:
    """Return one active order, or None if it is unknown or archived."""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    row = con.execute(
        "SELECT * FROM orders WHERE order_id = ? AND archived = 0",
        (order_id.strip(),),
    ).fetchone()
    con.close()
    return dict(row) if row else None
