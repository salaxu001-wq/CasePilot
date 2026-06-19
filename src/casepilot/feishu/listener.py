from __future__ import annotations

import json
from typing import Callable

from lark_oapi.channel import FeishuChannel

from casepilot.config import Settings
from casepilot.feishu.url_parser import extract_prd_url


MessageHandler = Callable[[str, str, str], None]


class FeishuLongConnectionListener:
    def __init__(self, settings: Settings, handler: MessageHandler) -> None:
        if not settings.feishu_app_id or not settings.feishu_app_secret:
            raise RuntimeError("FEISHU_APP_ID and FEISHU_APP_SECRET are required")
        self._handler = handler
        self._channel = FeishuChannel(
            app_id=settings.feishu_app_id,
            app_secret=settings.feishu_app_secret,
        )
        self._register()

    def start(self) -> None:
        self._channel.connect()

    def _register(self) -> None:
        @self._channel.on("im.message.receive_v1")
        def on_message(data: dict) -> None:
            event = data.get("event", data)
            message = event.get("message", {})
            sender = event.get("sender", {})
            chat_id = message.get("chat_id", "")
            message_id = message.get("message_id", "")
            sender_id = sender.get("sender_id", {}).get("open_id", "")
            text = self._extract_text(message)
            prd_url = extract_prd_url(text)
            if not chat_id or not prd_url:
                return
            self._handler(chat_id, sender_id, prd_url)
            _ = message_id

    @staticmethod
    def _extract_text(message: dict) -> str:
        content = message.get("content", "")
        if isinstance(content, dict):
            return str(content.get("text", ""))
        try:
            decoded = json.loads(content)
        except (TypeError, json.JSONDecodeError):
            return str(content)
        return str(decoded.get("text", ""))

