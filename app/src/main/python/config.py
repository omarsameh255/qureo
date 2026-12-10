# -*- coding: utf-8 -*-
"""
Configuration for Qureo Telegram Bot (Android Embedded Edition)
"""
import base64
import os

_K = b"qR7#mK9!xP2vL5@z"
_BLOB_A = "SGAEF1VzCRFOaAg3DX0KNQNgAXsmEVtDJyVwNRxScw86JE8SPgptQjkeXCYUZA=="
_BLOB_B = "SGMBG1h/CxlBYQg3DXNwOCMrb3IHc1FELmYEHgJkckkIPRpqHA9aDCEoVU84cA=="
_BLOB_C = "QGIPFFt4ARlNZw=="


def _d(blob: str) -> str:
    raw = base64.b64decode(blob.encode("ascii"))
    return bytes(b ^ _K[i % len(_K)] for i, b in enumerate(raw)).decode("utf-8")


def get_bot_token() -> str:
    return os.environ.get("BOT_TOKEN") or _d(_BLOB_A)


def get_notify_bot_token() -> str:
    return os.environ.get("NOTIFY_BOT_TOKEN") or _d(_BLOB_B)


def get_notify_chat_id() -> int:
    env_val = os.environ.get("NOTIFY_CHAT_ID")
    return int(env_val) if env_val else int(_d(_BLOB_C))


BOT_TOKEN = get_bot_token()
NOTIFY_BOT_TOKEN = get_notify_bot_token()
NOTIFY_CHAT_ID = get_notify_chat_id()

ALLOWED_USER_IDS = []
