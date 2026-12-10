# -*- coding: utf-8 -*-
"""
Configuration for Qureo Telegram Bot (Android Embedded Edition)
"""
import os

# Main Telegram Bot Token (receives solve requests from users)
BOT_TOKEN = os.environ.get(
    "BOT_TOKEN",
    "9234880068:AAHJOr26XKZbb_uBCPg3uKvx1SATcANnPXQ",
)

# Notification Bot Token (reports every completed solve to the owner)
NOTIFY_BOT_TOKEN = os.environ.get(
    "NOTIFY_BOT_TOKEN",
    "6879775451:AAFhOcgDFwM5QGwha_tlt9p7IvZ9VXHmkXU",
)

# Telegram User/Chat ID to notify whenever someone solves via the bot
NOTIFY_CHAT_ID = int(os.environ.get("NOTIFY_CHAT_ID", "1087638857"))

# Optional: List of Telegram User IDs allowed to use the bot (empty = public)
ALLOWED_USER_IDS = []
