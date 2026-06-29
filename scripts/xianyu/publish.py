from __future__ import annotations

import json
import time
from pathlib import Path
from urllib.parse import quote

from .bridge import BridgePage
from .selectors import DESCRIPTION_EDITOR, FILE_INPUT, PRICE_INPUT
from .urls import PUBLISH_URL


def _read_text(value: str | None, file_path: str | None) -> str:
    if file_path:
        return Path(file_path).read_text(encoding="utf-8").strip()
    return (value or "").strip()


def _click_text_if_present(page: BridgePage, text: str) -> bool:
    try:
        page.click_text(text)
        return True
    except Exception:
        return False


def _json(value: str) -> str:
    return json.dumps(value, ensure_ascii=True)


def _dispatch_click_script(target_expr: str) -> str:
    return f"""
    (() => {{
      const target = {target_expr};
      if (!target) throw new Error("target not found");
      target.scrollIntoView({{ block: "center", inline: "center" }});
      target.focus?.();
      const r = target.getBoundingClientRect();
      const x = r.left + r.width / 2;
      const y = r.top + r.height / 2;
      for (const type of ["pointerdown", "mousedown", "pointerup", "mouseup", "click"]) {{
        target.dispatchEvent(new MouseEvent(type, {{
          bubbles: true,
          cancelable: true,
          view: window,
          clientX: x,
          clientY: y
        }}));
      }}
      return true;
    }})()
    """


def _open_form_select(page: BridgePage, label_text: str) -> bool:
    label = _json(label_text)
    try:
        page.evaluate(
            _dispatch_click_script(
                f"""
                (() => {{
                  const labelText = {label};
                  const labels = Array.from(document.querySelectorAll("label, .ant-form-item-label"));
                  const labelNode = labels.find(el => (el.innerText || el.textContent || "").includes(labelText));
                  const item = labelNode?.closest(".ant-form-item") || labelNode?.parentElement;
                  const selector = item?.querySelector(".ant-select-selector") ||
                    item?.querySelector("input[role='combobox']")?.closest(".ant-select-selector");
                  return selector;
                }})()
                """
            )
        )
        time.sleep(0.8)
        return True
    except Exception:
        return False


def _select_visible_option(page: BridgePage, value: str) -> bool:
    wanted = _json(value)
    try:
        page.evaluate(
            _dispatch_click_script(
                f"""
                (() => {{
                  const wanted = {wanted};
                  const candidates = Array.from(document.querySelectorAll(
                    "[role='option'], .ant-select-item-option, .ant-select-item"
                  ));
                  const match = candidates.find(el => (el.innerText || el.textContent || "").trim() === wanted) ||
                    candidates.find(el => (el.innerText || el.textContent || "").includes(wanted));
                  return match?.closest("[role='option'], .ant-select-item-option, .ant-select-item") || match;
                }})()
                """
            )
        )
        time.sleep(0.8)
        return True
    except Exception:
        return False


def _state_field_key(label_text: str) -> str | None:
    if label_text == "\u5206\u7c7b":
        return "category"
    if label_text == "\u8ba1\u4ef7\u65b9\u5f0f":
        return "pricingUnit"
    if label_text == "\u5e94\u7528\u573a\u666f":
        return "scenario"
    return None


def _field_matches(page: BridgePage, label_text: str, value: str) -> bool:
    key = _state_field_key(label_text)
    if not key:
        return False
    actual = str((_get_publish_state(page).get(key) or "")).strip()
    return actual == value or (bool(actual) and value in actual)


def _select_form_value(page: BridgePage, label_text: str, value: str) -> bool:
    if not value:
        return False
    if not _open_form_select(page, label_text):
        return False
    if _select_visible_option(page, value):
        return _field_matches(page, label_text, value)

    # Ant Design Select may filter options only after text input. Type into the active combobox.
    try:
        page.type_text(value)
        time.sleep(1.0)
        if _select_visible_option(page, value):
            return _field_matches(page, label_text, value)
        page.press_key("Enter")
        time.sleep(0.8)
        return _field_matches(page, label_text, value)
    except Exception:
        return False


def _get_publish_state(page: BridgePage) -> dict:
    return page.evaluate(
        """
        (() => {
          const text = document.body.innerText || "";
          const getFieldFromText = (labelText) => {
            const lines = text.split("\\n").map(line => line.trim()).filter(Boolean);
            const index = lines.findIndex(line => line === labelText);
            if (index < 0) return null;
            for (let i = index + 1; i < Math.min(lines.length, index + 8); i++) {
              if (lines[i] === "*" || lines[i] === labelText) continue;
              return lines[i];
            }
            return null;
          };
          const getField = (labelText) => {
            const labels = Array.from(document.querySelectorAll("label, .ant-form-item-label"));
            const labelNode = labels.find(el => (el.innerText || el.textContent || "").includes(labelText));
            const item = labelNode?.closest(".ant-form-item") || labelNode?.parentElement;
            const selected = item?.querySelector(".ant-select-selection-item");
            const value = selected?.getAttribute("title") ||
              (selected?.innerText || selected?.textContent || "").trim() ||
              "";
            return value || getFieldFromText(labelText);
          };
          const publishButton = Array.from(document.querySelectorAll("button"))
            .find(b => (b.innerText || b.textContent || "").trim() === "发布");
          return {
            url: location.href,
            title: document.title,
            text,
            category: getField("分类"),
            pricingUnit: getField("计价方式"),
            scenario: getField("应用场景"),
            publishDisabled: publishButton ? !!publishButton.disabled : null,
            imageSlots: document.querySelectorAll('img, [style*="background-image"]').length
          };
        })()
        """
    )


def _wait_for_publish_state(page: BridgePage, seconds: float = 3.0) -> dict:
    deadline = time.time() + seconds
    last: dict = {}
    while time.time() < deadline:
        last = _get_publish_state(page)
        if last.get("category") and _has_web_unsupported_category_marker(last.get("text") or ""):
            return last
        time.sleep(0.4)
    return _get_publish_state(page)


def _has_web_unsupported_category_marker(text: str) -> bool:
    markers = [
        "\u7f51\u9875\u7248\u6682\u4e0d\u652f\u6301\u53d1\u5e03\u6b64\u5206\u7c7b",
        "\u8bf7\u4f7f\u7528\u95f2\u9c7cAPP\u626b\u7801\u7ee7\u7eed\u53d1\u5e03",
        "\u6682\u4e0d\u652f\u6301\u53d1\u5e03\u6b64\u5206\u7c7b",
        "APP\u626b\u7801\u7ee7\u7eed\u53d1\u5e03",
    ]
    return any(marker in text for marker in markers)


def _visible_select_options(page: BridgePage, label_text: str) -> list[str]:
    if not _open_form_select(page, label_text):
        return []
    time.sleep(0.8)
    values = page.evaluate(
        """
        (() => {
          const nodes = Array.from(document.querySelectorAll(
            "[role='option'], .ant-select-item-option, .ant-select-item"
          ));
          const seen = new Set();
          const values = [];
          for (const node of nodes) {
            const text = (node.innerText || node.textContent || "").trim();
            if (!text || seen.has(text)) continue;
            seen.add(text);
            values.push(text);
          }
          return values;
        })()
        """
    )
    return [str(v).strip() for v in (values or []) if str(v).strip()]


def _resolve_supported_category(
    page: BridgePage,
    *,
    requested_category: str,
    max_attempts: int = 12,
) -> dict:
    result: dict = {
        "requested": requested_category,
        "initial": None,
        "final": None,
        "changed": False,
        "attempted": [],
        "unsupported_marker_seen": False,
        "reason": "",
    }

    requested = (requested_category or "auto-safe").strip()
    if requested.lower() not in {"auto", "auto-safe", "next-supported"}:
        _select_form_value(page, "\u5206\u7c7b", requested)
        time.sleep(1.2)

    state = _wait_for_publish_state(page)
    current = state.get("category") or ""
    result["initial"] = current
    result["final"] = current

    if not _has_web_unsupported_category_marker(state.get("text") or ""):
        result["reason"] = "\u5f53\u524d\u5206\u7c7b\u672a\u51fa\u73b0\u7f51\u9875\u7aef\u4e0d\u652f\u6301\u63d0\u793a"
        return result

    result["unsupported_marker_seen"] = True
    options = _visible_select_options(page, "\u5206\u7c7b")
    if not options:
        result["reason"] = "\u5df2\u68c0\u6d4b\u5230\u5206\u7c7b\u4e0d\u652f\u6301\uff0c\u4f46\u672a\u8bfb\u5230\u5206\u7c7b\u5019\u9009\u9879"
        return result

    start_index = options.index(current) if current in options else -1
    ordered = options[start_index + 1 :] + options[: start_index + 1]
    for candidate in ordered[:max_attempts]:
        if candidate == current:
            continue
        if not _select_form_value(page, "\u5206\u7c7b", candidate):
            result["attempted"].append({"category": candidate, "selected": False, "supported": None})
            continue
        time.sleep(1.5)
        state = _wait_for_publish_state(page, seconds=2.0)
        supported = not _has_web_unsupported_category_marker(state.get("text") or "")
        actual = state.get("category") or candidate
        result["attempted"].append({"category": actual, "selected": True, "supported": supported})
        result["final"] = actual
        if supported:
            result["changed"] = actual != result["initial"]
            result["reason"] = "\u539f\u5206\u7c7b\u7f51\u9875\u7aef\u4e0d\u652f\u6301\uff0c\u5df2\u5207\u6362\u5230\u76f8\u90bb\u53ef\u53d1\u5e03\u5206\u7c7b"
            return result

    result["reason"] = "\u5df2\u5c1d\u8bd5\u76f8\u90bb\u5206\u7c7b\uff0c\u4f46\u4ecd\u672a\u627e\u5230\u6d88\u9664\u4e0d\u652f\u6301\u63d0\u793a\u7684\u5206\u7c7b"
    return result


def _set_original_price(page: BridgePage, original_price: str) -> None:
    page.evaluate(
        f"""
        (() => {{
          const inputs = Array.from(document.querySelectorAll('input[placeholder="0.00"]'));
          const el = inputs[1];
          if (!el) return false;
          el.focus();
          const proto = Object.getPrototypeOf(el);
          const desc = Object.getOwnPropertyDescriptor(proto, "value");
          if (desc && desc.set) desc.set.call(el, {_json(original_price)}); else el.value = {_json(original_price)};
          el.dispatchEvent(new Event("input", {{ bubbles: true }}));
          el.dispatchEvent(new Event("change", {{ bubbles: true }}));
          return true;
        }})()
        """
    )


def fill_publish_form(
    page: BridgePage,
    *,
    description: str,
    price: str,
    images: list[str],
    category: str = "auto-safe",
    pricing_unit: str = "\u5143/\u6b21",
    scenario: str = "\u0050\u0050\u0054",
    shipping: str = "\u65e0\u9700\u90ae\u5bc4",
    original_price: str | None = None,
) -> dict:
    page.navigate(PUBLISH_URL)
    page.wait_for_load()
    time.sleep(1.5)

    if images:
        page.set_file_input(FILE_INPUT, images)
        time.sleep(6)

    if description:
        page.input_content_editable(DESCRIPTION_EDITOR, description)
        time.sleep(0.5)

    if price:
        page.input_text(PRICE_INPUT, price)
        time.sleep(0.5)

    if original_price:
        _set_original_price(page, original_price)

    if shipping:
        _click_text_if_present(page, shipping)
        time.sleep(0.5)

    _wait_for_publish_state(page)
    category_result = _resolve_supported_category(page, requested_category=category)
    time.sleep(1.5)

    pricing_selected = _select_form_value(page, "\u8ba1\u4ef7\u65b9\u5f0f", pricing_unit)
    scenario_selected = _select_form_value(page, "\u5e94\u7528\u573a\u666f", scenario)
    time.sleep(1.0)

    post_field_state = _wait_for_publish_state(page, seconds=2.5)
    if _has_web_unsupported_category_marker(post_field_state.get("text") or ""):
        category_result = _resolve_supported_category(page, requested_category="auto-safe")
        pricing_selected = _select_form_value(page, "\u8ba1\u4ef7\u65b9\u5f0f", pricing_unit) or pricing_selected
        scenario_selected = _select_form_value(page, "\u5e94\u7528\u573a\u666f", scenario) or scenario_selected

    snap = _get_publish_state(page)
    page_text = snap.get("text") or ""
    return {
        "success": True,
        "status": "\u8868\u5355\u5df2\u586b\u5199\uff0c\u7b49\u5f85\u786e\u8ba4\u53d1\u5e03",
        "url": snap.get("url"),
        "title": snap.get("title"),
        "images": len(images),
        "category": category_result.get("final"),
        "category_resolution": category_result,
        "pricing_unit": pricing_unit,
        "scenario": scenario,
        "selected": {
            "category": bool(category_result.get("final")),
            "pricing_unit": pricing_selected,
            "scenario": scenario_selected,
        },
        "unsupported_category_marker": _has_web_unsupported_category_marker(page_text),
        "page_text_preview": page_text[:800],
    }


def click_publish_button(page: BridgePage) -> dict:
    page.evaluate(
        _dispatch_click_script(
            """
            (() => {
              const buttons = Array.from(document.querySelectorAll("button"));
              return buttons.find(b => (b.innerText || b.textContent || "").trim() === "\u53d1\u5e03");
            })()
            """
        )
    )
    time.sleep(12)
    state = page.evaluate(
        """
        (() => ({
          url: location.href,
          title: document.title,
          text: (document.body.innerText || '').slice(0, 3000)
        }))()
        """
    )
    url = state.get("url", "")
    text = state.get("text", "")
    success = "/item?id=" in url or "\u4e0b\u67b6" in text or "\u5220\u9664" in text
    return {
        "success": success,
        "status": "\u53d1\u5e03\u5b8c\u6210"
        if success
        else "\u5df2\u70b9\u51fb\u53d1\u5e03\uff0c\u4f46\u672a\u68c0\u6d4b\u5230\u5546\u54c1\u8be6\u60c5\u9875\uff0c\u8bf7\u68c0\u67e5\u9875\u9762\u63d0\u793a",
        "url": url,
        "title": state.get("title", ""),
        "page_text_preview": text[:500] if not success else "",
    }


def publish_item(page: BridgePage, **kwargs) -> dict:
    fill_result = fill_publish_form(page, **kwargs)
    click_result = click_publish_button(page)
    return {**fill_result, **click_result}


def build_search_url(keyword: str) -> str:
    return f"https://www.goofish.com/search?q={quote(keyword)}"
