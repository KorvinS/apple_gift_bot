ORDER_STATUS_EMOJIS = {
    "pending": "⏳",
    "waiting_payment": "💳",
    "paid": "✅",
    "completed": "🎁",
    "cancelled": "❌",
}


def get_order_status_emoji(status: str) -> str:
    return ORDER_STATUS_EMOJIS.get(status, "❓")
