from __future__ import annotations

import re
import time

from .bridge import BridgePage
from .urls import ITEM_URL


def get_item_detail(page: BridgePage, item_id: str | None = None, url: str | None = None) -> dict:
    target = url or ITEM_URL.format(item_id=item_id)
    page.navigate(target)
    page.wait_for_load()
    time.sleep(3)
    data = page.evaluate(
        """
        (() => {
          const text = (document.body.innerText || '').replace(/\\n+/g, '\\n').trim();
          const mainText = text.split('\\n为你推荐\\n')[0] || text;
          const seller = Array.from(document.querySelectorAll('a[href*="/personal"]'))
            .map(a => (a.innerText || '').trim()).filter(Boolean)[0] || null;
          const pm = mainText.match(/¥\\s*\\n?\\s*(\\d+)(?:\\s*\\n?\\.\\s*\\n?\\s*(\\d+))?/);
          const price = pm ? (pm[2] ? `${pm[1]}.${pm[2]}` : pm[1]) : null;
          const wanted = (mainText.match(/([\\d.万]+)人想要/) || [])[1] || null;
          const views = (mainText.match(/([\\d.万]+)浏览/) || [])[1] || null;
          return { url: location.href, title: document.title, text, seller, price, wanted, views };
        })()
        """
    )
    current_url = data.get("url") or target
    found_id = re.search(r"id=(\d+)", current_url)
    data["item_id"] = item_id or (found_id.group(1) if found_id else None)
    return data
