"""Local WebSocket bridge for Xianyu Bridge extension."""

from __future__ import annotations

import asyncio
import json
import logging
import uuid
from typing import Any

import websockets

HOST = "localhost"
PORT = 9444

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("xianyu-bridge")

extension_ws: websockets.WebSocketServerProtocol | None = None
pending: dict[str, asyncio.Future] = {}


async def handle_extension(ws: websockets.WebSocketServerProtocol) -> None:
    global extension_ws
    extension_ws = ws
    logger.info("Xianyu Bridge extension connected")
    try:
      async for raw in ws:
        msg = json.loads(raw)
        msg_id = msg.get("id")
        if msg_id and msg_id in pending:
            fut = pending.pop(msg_id)
            if "error" in msg and msg["error"]:
                fut.set_result({"error": msg["error"]})
            else:
                fut.set_result({"result": msg.get("result")})
    finally:
        if extension_ws is ws:
            extension_ws = None
        logger.info("Xianyu Bridge extension disconnected")


async def handle_cli(ws: websockets.WebSocketServerProtocol, first: dict[str, Any]) -> None:
    if first.get("method") == "__status__":
        await ws.send(json.dumps({"result": {"extension_connected": extension_ws is not None}}))
        return

    if extension_ws is None:
        await ws.send(json.dumps({"error": "Xianyu Bridge extension is not connected"}))
        return

    msg_id = str(uuid.uuid4())
    payload = {"id": msg_id, "method": first.get("method"), "params": first.get("params", {})}
    loop = asyncio.get_running_loop()
    fut = loop.create_future()
    pending[msg_id] = fut
    await extension_ws.send(json.dumps(payload, ensure_ascii=False))
    try:
        resp = await asyncio.wait_for(fut, timeout=120)
    except asyncio.TimeoutError:
        pending.pop(msg_id, None)
        resp = {"error": "extension command timeout"}
    await ws.send(json.dumps(resp, ensure_ascii=False))


async def handler(ws: websockets.WebSocketServerProtocol) -> None:
    raw = await ws.recv()
    msg = json.loads(raw)
    role = msg.get("role")
    if role == "extension":
        await handle_extension(ws)
    elif role == "cli":
        await handle_cli(ws, msg)
    else:
        await ws.send(json.dumps({"error": f"unknown role: {role}"}))


async def main() -> None:
    logger.info("Starting Xianyu bridge server at ws://%s:%s", HOST, PORT)
    async with websockets.serve(handler, HOST, PORT, max_size=80 * 1024 * 1024):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
