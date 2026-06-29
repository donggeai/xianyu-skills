from __future__ import annotations

import re

from .bridge import BridgePage
from .urls import HOME_URL


def check_login(page: BridgePage) -> dict:
    page.navigate(HOME_URL)
    page.wait_for_load()
    data = page.evaluate(
        """
        (() => {
          const text = document.body.innerText || "";
          const personal = Array.from(document.querySelectorAll('a[href*="/personal"]'))
            .map(a => (a.innerText || "").trim())
            .filter(Boolean);
          return { text, personal, url: location.href, title: document.title };
        })()
        """
    )
    text = data.get("text", "") if isinstance(data, dict) else ""
    names = data.get("personal", []) if isinstance(data, dict) else []
    logged_in = "登录" not in text[:500] and bool(names)
    nickname = names[0] if names else None
    if nickname and nickname == "闲鱼号" and len(names) > 1:
        nickname = names[1]
    return {
        "logged_in": logged_in,
        "nickname": nickname,
        "url": data.get("url") if isinstance(data, dict) else HOME_URL,
        "title": data.get("title") if isinstance(data, dict) else "",
    }


def extract_user_id_from_personal_url(url: str) -> str | None:
    match = re.search(r"userId=(\d+)", url or "")
    return match.group(1) if match else None
