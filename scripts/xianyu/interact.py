from __future__ import annotations

import time

from .bridge import BridgePage
from .item_detail import get_item_detail


def favorite_item(page: BridgePage, item_id: str | None = None, url: str | None = None) -> dict:
    detail = get_item_detail(page, item_id=item_id, url=url)
    page.click_text("收藏")
    time.sleep(1)
    return {"success": True, "action": "favorite", "item": detail.get("item_id"), "url": page.get_url()}


def want_item(page: BridgePage, item_id: str | None = None, url: str | None = None) -> dict:
    detail = get_item_detail(page, item_id=item_id, url=url)
    page.click_text("我想要")
    time.sleep(1)
    return {"success": True, "action": "want", "item": detail.get("item_id"), "url": page.get_url()}
