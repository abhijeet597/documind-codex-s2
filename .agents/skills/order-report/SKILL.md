---
name: order-report
description: Generate a weekly order report grouped by order status.
---

1. Call list_orders() in orders.py for shipped, processing and delivered statuses.
2. Do not query the database directly or modify any file.
3. Display a table with status, number of orders and order IDs.
4. Display the total and the oldest undelivered order.