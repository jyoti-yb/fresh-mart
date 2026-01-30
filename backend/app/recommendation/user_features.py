from app.core.database import get_database

async def get_user_product_history(user_id):
    if not user_id:
        return set(), None

    db = get_database()

    cart_events = await db.cart_events.find(
        {"user_id": user_id}
    ).to_list(length=200)

    orders = await db.orders.find(
        {"user_email": user_id}
    ).to_list(length=50)

    products = set()
    last_time = None

    for e in cart_events:
        products.add(int(e["product_id"]))
        if not last_time or e["timestamp"] > last_time:
            last_time = e["timestamp"]

    for order in orders:
        for item in order["items"]:
            products.add(int(item["product_id"]))
        if order["created_at"] > (last_time or order["created_at"]):
            last_time = order["created_at"]

    return products, last_time
