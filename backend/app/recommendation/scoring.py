import math
from datetime import datetime, timedelta

def compute_bundle_quality(bundle):
    return (
        0.5 * bundle.get("lift", 0)
        + 0.3 * bundle.get("confidence", 0)
        + 0.2 * bundle.get("support", 0)
    )

def compute_user_affinity(bundle_products, user_product_history):
    if not user_product_history:
        return 0.0

    overlap = set(bundle_products) & user_product_history
    return len(overlap) / len(bundle_products)

def compute_session_affinity(bundle_products, session_cart_products):
    if not session_cart_products:
        return 0.0

    return 1.0 if set(bundle_products) & session_cart_products else 0.0

def compute_recency_boost(last_interaction_time):
    if not last_interaction_time:
        return 0.0

    days = (datetime.utcnow() - last_interaction_time).days
    return math.exp(-0.1 * days)

def score_bundle(bundle, user_history, session_cart, last_interaction_time):
    bundle_products = bundle["product_ids"]

    return (
        0.35 * compute_bundle_quality(bundle)
        + 0.30 * compute_user_affinity(bundle_products, user_history)
        + 0.25 * compute_session_affinity(bundle_products, session_cart)
        + 0.10 * compute_recency_boost(last_interaction_time)
    )
