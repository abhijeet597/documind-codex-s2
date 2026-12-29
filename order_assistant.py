"""Answer customer questions that include an order ID."""
import re

from orders import find_order
from retriever import search

ORDER_ID_PATTERN = re.compile(r"\bORD-\d+\b", re.IGNORECASE)
ORDER_NOT_FOUND_MESSAGE = "I couldn't find an active order with that ID."


def answer_order_question(question: str) -> dict | str | None:
    """Return a friendly error or an active order card with matching policy sources.

    Questions without an order ID are left for the general support assistant.
    """
    match = ORDER_ID_PATTERN.search(question)
    if match is None:
        return None

    order = find_order(match.group(0).upper())
    if order is None:
        return ORDER_NOT_FOUND_MESSAGE

    policy_query = question
    lowered_question = question.lower()
    if "where is my order" in lowered_question:
        policy_query += " tracking delivery"
    elif not any(
        term in lowered_question
        for term in ("track", "deliver", "return", "refund", "damage", "broken")
    ):
        policy_query += " tracking delivery"

    policies = search(policy_query, top_k=7)
    return {
        "type": "order_card",
        "order_id": order["order_id"],
        "product": order["product"],
        "status": order["status"],
        "placed": order["placed"],
        "policies": [
            {"title": policy["title"], "text": policy["text"]}
            for policy in policies
        ],
    }
