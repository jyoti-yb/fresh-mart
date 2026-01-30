from fastapi import APIRouter, Body
from typing import List
import logging

from app.core.database import get_database
from app.schemas.bundles import BundleResponse, ProductInBundle

router = APIRouter()

# =====================================================
# GET → Deals Page (ALL bundles, no personalization)
# =====================================================
@router.get("/bundles", response_model=List[BundleResponse])
async def get_all_bundles():
    try:
        db = get_database()
        bundles = await db.bundles.find().to_list(length=None)
        products = await db.productsnew.find().to_list(length=None)

        product_map = {p["product_id"]: p for p in products}
        response = []

        for bundle in bundles:
            product_details = []

            for pid in bundle.get("product_ids", "").split(","):
                if not pid.strip().isdigit():
                    continue
                pid = int(pid.strip())
                p = product_map.get(pid)

                product_details.append(
                    ProductInBundle(
                        product_id=pid,
                        name=p.get("product_name", f"Product {pid}") if p else f"Product {pid}",
                        image_url="https://images.unsplash.com/photo-1506617420156-8e4536971650?w=100&h=100"
                    )
                )

            response.append(
                BundleResponse(
                    id=str(bundle["_id"]),
                    bundle_id=bundle.get("bundle_id", 0),
                    bundle_rank=bundle.get("bundle_rank", 0),
                    products=product_details,
                    num_products=len(product_details),
                    support=float(bundle.get("support", 0)),
                    confidence=float(bundle.get("confidence", 0)),
                    lift=float(bundle.get("lift", 0)),
                )
            )

        return response

    except Exception:
        logging.exception("Failed to fetch bundles")
        return []


# =====================================================
# POST → Cart-aware Recommendations
# =====================================================
@router.post("/bundles/recommend", response_model=List[BundleResponse])
async def recommend_bundles(payload: dict = Body(...)):
    try:
        db = get_database()

        cart_product_ids = {
            int(pid) for pid in payload.get("cart_product_ids", [])
            if str(pid).isdigit()
        }

        print("🛒 Cart products:", cart_product_ids)

        bundles = await db.bundles.find().to_list(length=None)
        if not bundles:
            return []

        products = await db.productsnew.find().to_list(length=None)
        product_map = {p["product_id"]: p for p in products}

        scored = []

        for bundle in bundles:
            bundle_products = {
                int(pid.strip())
                for pid in bundle.get("product_ids", "").split(",")
                if pid.strip().isdigit()
            }

            overlap = cart_product_ids & bundle_products
            overlap_ratio = len(overlap) / len(bundle_products) if bundle_products else 0

            # 🚨 IMPORTANT: overlap, not equality
            score = (
                0.6 * float(bundle.get("confidence", 0)) +
                0.3 * float(bundle.get("lift", 0)) +
                0.1 * overlap_ratio
            )

            scored.append((score, bundle, bundle_products))

        scored.sort(key=lambda x: x[0], reverse=True)

        # ✅ NEVER EMPTY (fallback)
        if not scored:
            scored = [(1, b, set()) for b in bundles]

        response = []

        for _, bundle, product_ids in scored[:6]:
            product_details = []

            for pid in product_ids:
                p = product_map.get(pid)
                product_details.append(
                    ProductInBundle(
                        product_id=pid,
                        name=p.get("product_name", f"Product {pid}") if p else f"Product {pid}",
                        image_url="https://images.unsplash.com/photo-1506617420156-8e4536971650?w=100&h=100"
                    )
                )

            response.append(
                BundleResponse(
                    id=str(bundle["_id"]),
                    bundle_id=bundle.get("bundle_id", 0),
                    bundle_rank=bundle.get("bundle_rank", 0),
                    products=product_details,
                    num_products=len(product_details),
                    support=float(bundle.get("support", 0)),
                    confidence=float(bundle.get("confidence", 0)),
                    lift=float(bundle.get("lift", 0)),
                )
            )

        print("✅ Recommended bundles:", len(response))
        return response

    except Exception:
        logging.exception("Recommendation failed")
        return []
