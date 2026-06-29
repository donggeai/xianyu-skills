from __future__ import annotations

import base64
import json
import os
from typing import Any

import websockets.sync.client as ws_client

from .errors import BridgeError, ElementNotFoundError

BRIDGE_URL = "ws://localhost:9444"


class BridgePage:
    def __init__(self, bridge_url: str = BRIDGE_URL) -> None:
        self.bridge_url = bridge_url

    def _call(self, method: str, params: dict | None = None) -> Any:
        payload: dict[str, Any] = {"role": "cli", "method": method}
        if params:
            payload["params"] = params
        try:
            with ws_client.connect(self.bridge_url, max_size=80 * 1024 * 1024) as ws:
                ws.send(json.dumps(payload, ensure_ascii=False))
                raw = ws.recv(timeout=130)
        except OSError as exc:
            raise BridgeError(f"无法连接 Xianyu bridge server ({self.bridge_url}): {exc}") from exc
        resp = json.loads(raw)
        if resp.get("error"):
            raise BridgeError(str(resp["error"]))
        return resp.get("result")

    def is_server_running(self) -> bool:
        try:
            with ws_client.connect(self.bridge_url, max_size=1024 * 1024) as ws:
                ws.send(json.dumps({"role": "cli", "method": "__status__"}))
                ws.recv(timeout=5)
            return True
        except Exception:
            return False

    def is_extension_connected(self) -> bool:
        try:
            with ws_client.connect(self.bridge_url, max_size=1024 * 1024) as ws:
                ws.send(json.dumps({"role": "cli", "method": "__status__"}))
                raw = ws.recv(timeout=5)
            return bool(json.loads(raw).get("result", {}).get("extension_connected"))
        except Exception:
            return False

    def navigate(self, url: str) -> None:
        self._call("navigate", {"url": url})

    def wait_for_load(self, timeout: float = 60.0) -> None:
        self._call("wait_for_load", {"timeout": int(timeout * 1000)})

    def evaluate(self, expression: str) -> Any:
        return self._call("evaluate", {"expression": expression})

    def get_url(self) -> str:
        return str(self._call("get_url") or "")

    def get_title(self) -> str:
        return str(self._call("get_title") or "")

    def has_element(self, selector: str) -> bool:
        return bool(self._call("has_element", {"selector": selector}))

    def wait_for_element(self, selector: str, timeout: float = 30.0) -> None:
        ok = self._call("wait_for_selector", {"selector": selector, "timeout": int(timeout * 1000)})
        if not ok:
            raise ElementNotFoundError(selector)

    def click_element(self, selector: str) -> None:
        self._call("click_element", {"selector": selector})

    def click_text(self, text: str) -> None:
        self._call("click_text", {"text": text})

    def input_text(self, selector: str, text: str) -> None:
        self._call("input_text", {"selector": selector, "text": text})

    def input_content_editable(self, selector: str, text: str) -> None:
        self._call("input_content_editable", {"selector": selector, "text": text})

    def press_key(self, key: str) -> None:
        self._call("press_key", {"key": key})

    def type_text(self, text: str) -> None:
        self._call("type_text", {"text": text})

    def set_file_input(self, selector: str, files: list[str]) -> None:
        abs_files = [os.path.abspath(p) for p in files]
        self._call("set_file_input", {"selector": selector, "files": abs_files})

    def screenshot(self, path: str) -> str:
        data_url = str(self._call("screenshot"))
        prefix = "base64,"
        if prefix not in data_url:
            raise BridgeError("invalid screenshot payload")
        data = base64.b64decode(data_url.split(prefix, 1)[1])
        with open(path, "wb") as f:
            f.write(data)
        return path

    def get_cookies(self, domain: str = "goofish.com") -> list[dict]:
        return list(self._call("get_cookies", {"domain": domain}) or [])
