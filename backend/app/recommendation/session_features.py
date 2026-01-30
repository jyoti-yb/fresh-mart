async def get_session_cart_products(session_id):
    if not session_id:
        return set()

    from app.core.database import get_database
    db = get_database()

    events = await db.cart_events.find(
        {"session_id": session_id}
    ).to_list(length=50)

    return {int(e["product_id"]) for e in events}
