from __future__ import annotations

import time

from .bridge import BridgePage
from .urls import PERSONAL_URL


def get_personal_profile(page: BridgePage) -> dict:
    page.navigate(PERSONAL_URL)
    page.wait_for_load()
    time.sleep(3)
    return page.evaluate(
        """
        (() => {
          const text = document.body.innerText || '';
          const items = Array.from(document.querySelectorAll('a[href*="/item?id="]')).map(a => ({
            url: a.href,
            text: (a.innerText || '').replace(/\\s+/g, ' ').trim()
          })).filter(x => x.text);
          return { url: location.href, title: document.title, text: text.slice(0, 5000), items };
        })()
        """
    )


def list_my_items(page: BridgePage) -> dict:
    profile = get_personal_profile(page)
    return {"count": len(profile.get("items", [])), "items": profile.get("items", []), "profile": profile}
