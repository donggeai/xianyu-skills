from __future__ import annotations

from statistics import median

from .bridge import BridgePage
from .item_detail import get_item_detail
from .search import search_items


def analyze_competitors(page: BridgePage, keyword: str, limit: int = 10) -> dict:
    search = search_items(page, keyword, limit=limit)
    prices = []
    for item in search.get("items", []):
        try:
            if item.get("price"):
                prices.append(float(item["price"]))
        except ValueError:
            pass
    return {
        "keyword": keyword,
        "items": search.get("items", []),
        "count": search.get("count", 0),
        "price_min": min(prices) if prices else None,
        "price_max": max(prices) if prices else None,
        "price_median": median(prices) if prices else None,
    }


def get_item_stats(page: BridgePage, item_id: str) -> dict:
    detail = get_item_detail(page, item_id=item_id)
    return {
        "item_id": item_id,
        "title": detail.get("title"),
        "price": detail.get("price"),
        "wanted": detail.get("wanted"),
        "views": detail.get("views"),
        "url": detail.get("url"),
    }
