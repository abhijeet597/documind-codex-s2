from order_assistant import ORDER_NOT_FOUND_MESSAGE, answer_order_question


def test_general_question_returns_none():
    assert answer_order_question("Where can I find setup instructions?") is None


def test_order_id_detection_is_case_insensitive_and_returns_card():
    result = answer_order_question("Can you check ord-1002 for me?")

    assert result == {
        "type": "order_card",
        "order_id": "ORD-1002",
        "product": "Desk lamp",
        "status": "processing",
        "placed": "2026-12-03",
        "policies": result["policies"],
    }
    assert result["policies"]
    assert all({"title", "text"} <= policy.keys() for policy in result["policies"])


def test_where_is_my_order_includes_tracking_policy_without_filename():
    result = answer_order_question("Where is my order ORD-1002?")

    assert any(policy["title"] == "Order tracking" for policy in result["policies"])
    tracking = next(policy for policy in result["policies"] if policy["title"] == "Order tracking")
    assert "Track a parcel" in tracking["text"]
    assert "source" not in tracking


def test_unknown_and_archived_orders_share_friendly_message():
    unknown = answer_order_question("Status for ORD-9999?")
    archived = answer_order_question("Status for ord-1004?")

    assert unknown == ORDER_NOT_FOUND_MESSAGE
    assert archived == ORDER_NOT_FOUND_MESSAGE
