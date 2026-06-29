from __future__ import annotations

import time
from urllib.parse import quote

from .bridge import BridgePage


def search_items(page: BridgePage, keyword: str, limit: int = 20) -> dict:
    page.navigate(f"https://www.goofish.com/search?q={quote(keyword)}")
    page.wait_for_load()
    time.sleep(3)
    items = page.evaluate(
        f"""
        (() => {{
          const links = Array.from(document.querySelectorAll('a[href*="/item?id="]'));
          const seen = new Set();
          return links.map(a => {{
            const href = a.href;
            const id = (href.match(/id=(\\d+)/) || [])[1];
            const text = (a.innerText || a.getAttribute('aria-label') || '').replace(/\\s+/g, ' ').trim();
            if (!id || seen.has(id) || !text) return null;
            seen.add(id);
            const pm = text.match(/¥\\s*(\\d+)(?:\\s*\\.\\s*(\\d+))?/);
            const price = pm ? (pm[2] ? (pm[1] + "." + pm[2]) : pm[1]) : null;
            const wanted = (text.match(/(\\d+)人想要/) || [])[1] || null;
            return {{ id, url: href, title: text.split('¥')[0].trim(), price, wanted, raw_text: text }};
          }}).filter(Boolean).slice(0, {int(limit)});
        }})()
        """
    )
    return {"keyword": keyword, "count": len(items or []), "items": items or []}
