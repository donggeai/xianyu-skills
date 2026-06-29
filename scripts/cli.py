"""Unified CLI entry for xianyu-skills."""

from __future__ import annotations

import argparse
import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("xianyu-cli")


def _output(data: dict, exit_code: int = 0) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))
    sys.exit(exit_code)


def _open_chrome() -> None:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    for path in candidates:
        if os.path.exists(path):
            subprocess.Popen([path])
            return
    logger.warning("\u627e\u4e0d\u5230 Chrome\uff0c\u8bf7\u624b\u52a8\u6253\u5f00\u6d4f\u89c8\u5668\u5e76\u542f\u7528 Xianyu Bridge \u6269\u5c55")


def _ensure_bridge_ready(bridge_url: str) -> None:
    from xianyu.bridge import BridgePage

    page = BridgePage(bridge_url)
    if not page.is_server_running():
        scripts_dir = Path(__file__).parent
        kwargs: dict = {}
        if sys.platform == "win32":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        subprocess.Popen([sys.executable, str(scripts_dir / "bridge_server.py")], **kwargs)
        for _ in range(12):
            time.sleep(1)
            if page.is_server_running():
                break
        else:
            raise RuntimeError("Bridge server \u542f\u52a8\u8d85\u65f6\uff0c\u8bf7\u624b\u52a8\u8fd0\u884c scripts/bridge_server.py")

    if page.is_extension_connected():
        return

    _open_chrome()
    for _ in range(20):
        time.sleep(1)
        if page.is_extension_connected():
            return
    raise RuntimeError("\u7b49\u5f85 Xianyu Bridge \u6269\u5c55\u8fde\u63a5\u8d85\u65f6\uff0c\u8bf7\u786e\u8ba4\u6269\u5c55\u5df2\u5b89\u88c5\u5e76\u542f\u7528")


def _connect(args: argparse.Namespace):
    from xianyu.bridge import BridgePage

    bridge_url = getattr(args, "bridge_url", "ws://localhost:9444")
    _ensure_bridge_ready(bridge_url)
    return BridgePage(bridge_url)


def _read_text_arg(value: str | None, file_path: str | None) -> str:
    if file_path:
        return Path(file_path).read_text(encoding="utf-8").strip()
    return (value or "").strip()


def cmd_check_login(args: argparse.Namespace) -> None:
    from xianyu.login import check_login

    result = check_login(_connect(args))
    _output(result, 0 if result.get("logged_in") else 1)


def cmd_login(args: argparse.Namespace) -> None:
    from xianyu.login import check_login

    page = _connect(args)
    page.navigate("https://www.goofish.com/")
    result = check_login(page)
    if result.get("logged_in"):
        _output({"logged_in": True, "message": "\u5df2\u767b\u5f55", **result})
    _output(
        {
            "logged_in": False,
            "message": "\u8bf7\u5728 Chrome \u4e2d\u6253\u5f00\u95f2\u9c7c\u5e76\u626b\u7801/\u624b\u673a\u53f7\u5b8c\u6210\u767b\u5f55\uff0c\u7136\u540e\u91cd\u65b0\u8fd0\u884c check-login",
        },
        1,
    )


def cmd_fill_publish(args: argparse.Namespace) -> None:
    from xianyu.publish import fill_publish_form

    result = fill_publish_form(
        _connect(args),
        description=_read_text_arg(args.description, args.description_file),
        price=args.price,
        images=args.images or [],
        category=args.category,
        pricing_unit=args.pricing_unit,
        scenario=args.scenario,
        shipping=args.shipping,
        original_price=args.original_price,
    )
    _output(result)


def cmd_click_publish(args: argparse.Namespace) -> None:
    from xianyu.publish import click_publish_button

    _output(click_publish_button(_connect(args)))


def cmd_publish(args: argparse.Namespace) -> None:
    from xianyu.publish import publish_item

    result = publish_item(
        _connect(args),
        description=_read_text_arg(args.description, args.description_file),
        price=args.price,
        images=args.images or [],
        category=args.category,
        pricing_unit=args.pricing_unit,
        scenario=args.scenario,
        shipping=args.shipping,
        original_price=args.original_price,
    )
    _output(result)


def cmd_search_items(args: argparse.Namespace) -> None:
    from xianyu.search import search_items

    _output(search_items(_connect(args), args.keyword, limit=args.limit))


def cmd_get_item_detail(args: argparse.Namespace) -> None:
    from xianyu.item_detail import get_item_detail

    _output(get_item_detail(_connect(args), item_id=args.item_id, url=args.url))


def cmd_user_profile(args: argparse.Namespace) -> None:
    from xianyu.profile import get_personal_profile

    _output(get_personal_profile(_connect(args)))


def cmd_list_my_items(args: argparse.Namespace) -> None:
    from xianyu.profile import list_my_items

    _output(list_my_items(_connect(args)))


def cmd_list_messages(args: argparse.Namespace) -> None:
    from xianyu.messages import list_messages

    _output(list_messages(_connect(args)))


def cmd_open_chat(args: argparse.Namespace) -> None:
    from xianyu.messages import open_chat

    _output(open_chat(_connect(args), args.item_id, args.peer_user_id))


def cmd_send_message(args: argparse.Namespace) -> None:
    from xianyu.messages import send_message

    _output(send_message(_connect(args), _read_text_arg(args.content, args.content_file)))


def cmd_favorite_item(args: argparse.Namespace) -> None:
    from xianyu.interact import favorite_item

    _output(favorite_item(_connect(args), item_id=args.item_id, url=args.url))


def cmd_want_item(args: argparse.Namespace) -> None:
    from xianyu.interact import want_item

    _output(want_item(_connect(args), item_id=args.item_id, url=args.url))


def cmd_analyze_competitors(args: argparse.Namespace) -> None:
    from xianyu.product_ops import analyze_competitors

    _output(analyze_competitors(_connect(args), args.keyword, limit=args.limit))


def cmd_get_item_stats(args: argparse.Namespace) -> None:
    from xianyu.product_ops import get_item_stats

    _output(get_item_stats(_connect(args), args.item_id))


def cmd_screenshot(args: argparse.Namespace) -> None:
    page = _connect(args)
    path = args.output or "xianyu-screenshot.png"
    _output({"success": True, "path": page.screenshot(path)})


def _add_publish_args(sub: argparse.ArgumentParser) -> None:
    sub.add_argument("--description")
    sub.add_argument("--description-file")
    sub.add_argument("--price", default="29.9")
    sub.add_argument("--original-price")
    sub.add_argument("--images", nargs="*")
    sub.add_argument(
        "--category",
        default="auto-safe",
        help="\u5206\u7c7b\u540d\uff0c\u6216 auto-safe/auto/next-supported\uff1b\u9ed8\u8ba4\u4f7f\u7528\u9875\u9762\u53cd\u9988\u9a71\u52a8\u7684\u76f8\u90bb\u53ef\u53d1\u5e03\u5206\u7c7b\u7b56\u7565",
    )
    sub.add_argument("--pricing-unit", default="\u5143/\u6b21")
    sub.add_argument("--scenario", default="PPT")
    sub.add_argument("--shipping", default="\u65e0\u9700\u90ae\u5bc4")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="xianyu-skills")
    parser.add_argument("--bridge-url", default="ws://localhost:9444")
    subparsers = parser.add_subparsers(dest="command", required=True)

    sub = subparsers.add_parser("check-login", help="\u68c0\u67e5\u767b\u5f55\u72b6\u6001")
    sub.set_defaults(func=cmd_check_login)

    sub = subparsers.add_parser("login", help="\u6253\u5f00\u95f2\u9c7c\u767b\u5f55\u9875")
    sub.set_defaults(func=cmd_login)

    sub = subparsers.add_parser("fill-publish", help="\u586b\u5199\u5546\u54c1\u53d1\u5e03\u8868\u5355\uff08\u4e0d\u53d1\u5e03\uff09")
    _add_publish_args(sub)
    sub.set_defaults(func=cmd_fill_publish)

    sub = subparsers.add_parser("click-publish", help="\u70b9\u51fb\u53d1\u5e03\u6309\u94ae")
    sub.set_defaults(func=cmd_click_publish)

    sub = subparsers.add_parser("publish", help="\u4e00\u6b65\u53d1\u5e03\u5546\u54c1")
    _add_publish_args(sub)
    sub.set_defaults(func=cmd_publish)

    sub = subparsers.add_parser("search-items", help="\u641c\u7d22\u5546\u54c1")
    sub.add_argument("--keyword", required=True)
    sub.add_argument("--limit", type=int, default=20)
    sub.set_defaults(func=cmd_search_items)

    sub = subparsers.add_parser("get-item-detail", help="\u83b7\u53d6\u5546\u54c1\u8be6\u60c5")
    sub.add_argument("--item-id")
    sub.add_argument("--url")
    sub.set_defaults(func=cmd_get_item_detail)

    sub = subparsers.add_parser("user-profile", help="\u83b7\u53d6\u5f53\u524d\u7528\u6237\u4e3b\u9875")
    sub.set_defaults(func=cmd_user_profile)

    sub = subparsers.add_parser("list-my-items", help="\u5217\u51fa\u6211\u7684\u5546\u54c1")
    sub.set_defaults(func=cmd_list_my_items)

    sub = subparsers.add_parser("list-messages", help="\u8bfb\u53d6\u6d88\u606f\u5217\u8868")
    sub.set_defaults(func=cmd_list_messages)

    sub = subparsers.add_parser("open-chat", help="\u6253\u5f00\u6307\u5b9a\u5546\u54c1\u804a\u5929")
    sub.add_argument("--item-id", required=True)
    sub.add_argument("--peer-user-id", required=True)
    sub.set_defaults(func=cmd_open_chat)

    sub = subparsers.add_parser("send-message", help="\u53d1\u9001\u5f53\u524d\u804a\u5929\u6d88\u606f")
    sub.add_argument("--content")
    sub.add_argument("--content-file")
    sub.set_defaults(func=cmd_send_message)

    sub = subparsers.add_parser("favorite-item", help="\u6536\u85cf\u5546\u54c1")
    sub.add_argument("--item-id")
    sub.add_argument("--url")
    sub.set_defaults(func=cmd_favorite_item)

    sub = subparsers.add_parser("want-item", help="\u70b9\u51fb\u6211\u60f3\u8981")
    sub.add_argument("--item-id")
    sub.add_argument("--url")
    sub.set_defaults(func=cmd_want_item)

    sub = subparsers.add_parser("analyze-competitors", help="\u7ade\u54c1\u5546\u54c1\u5206\u6790")
    sub.add_argument("--keyword", required=True)
    sub.add_argument("--limit", type=int, default=10)
    sub.set_defaults(func=cmd_analyze_competitors)

    sub = subparsers.add_parser("get-item-stats", help="\u8bfb\u53d6\u5546\u54c1\u6d4f\u89c8/\u60f3\u8981\u7b49\u72b6\u6001")
    sub.add_argument("--item-id", required=True)
    sub.set_defaults(func=cmd_get_item_stats)

    sub = subparsers.add_parser("screenshot", help="\u622a\u53d6\u5f53\u524d\u95f2\u9c7c\u9875\u9762")
    sub.add_argument("--output")
    sub.set_defaults(func=cmd_screenshot)

    return parser


def main() -> None:
    from run_lock import RunLock

    parser = build_parser()
    args = parser.parse_args()
    try:
        with RunLock():
            args.func(args)
    except Exception as exc:
        _output({"success": False, "error": str(exc)}, 2)


if __name__ == "__main__":
    main()
