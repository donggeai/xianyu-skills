from __future__ import annotations

import time
from urllib.parse import urlencode

from .bridge import BridgePage
from .urls import MESSAGES_URL


def list_messages(page: BridgePage) -> dict:
    page.navigate(MESSAGES_URL)
    page.wait_for_load()
    time.sleep(4)
    data = page.evaluate(
        """
        (() => {
          const text = document.body.innerText || '';
          const lines = text.split('\\n').map(x => x.trim()).filter(Boolean);
          return { url: location.href, title: document.title, lines: lines.slice(0, 120), text: text.slice(0, 6000) };
        })()
        """
    )
    return data


def open_chat(page: BridgePage, item_id: str, peer_user_id: str) -> dict:
    page.navigate(f"{MESSAGES_URL}?{urlencode({'itemId': item_id, 'peerUserId': peer_user_id})}")
    page.wait_for_load()
    time.sleep(3)
    return {"url": page.get_url(), "title": page.get_title()}


def send_message(page: BridgePage, content: str) -> dict:
    # Best-effort: click the visible editor, type, then send. User confirmation is handled by skill docs.
    page.evaluate(
        """
        (() => {
          const editable = document.querySelector('[contenteditable="true"], textarea, input');
          if (!editable) throw new Error('message editor not found');
          editable.scrollIntoView({block:'center'});
          editable.focus();
        })()
        """
    )
    page.type_text(content)
    time.sleep(0.5)
    if not _try_click_send(page):
        page.press_key("Enter")
    time.sleep(1)
    return {"success": True, "status": "消息已发送", "url": page.get_url()}


def _try_click_send(page: BridgePage) -> bool:
    for text in ("发送", "Send"):
        try:
            page.click_text(text)
            return True
        except Exception:
            pass
    return False
