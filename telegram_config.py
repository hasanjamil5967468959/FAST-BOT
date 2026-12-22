import os

# ═══════════════════════════════════════════════════════════════
# telegram_config.py — HASAN CR PREMIUM BOT CONFIG
# © 2026 HASAN CR — All rights reserved
# ═══════════════════════════════════════════════════════════════

# ★★★ ১. এখানে আপনার BotFather থেকে নেওয়া Bot Token বসান ★★★
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

# ★★★ ২. এখানে আপনার Telegram UID বসান (Main Admin) ★★★
MAIN_ADMIN_ID = int(os.getenv("MAIN_ADMIN_ID", "0"))

# ★★★ ৩. বটের নাম ও ভার্সন ★★★
BOT_NAME = "HASAN CR"
BOT_VERSION = "v3.0 PREMIUM"
OWNER_NAME = "HASAN CR"

# ★★★ ৪. কয়েন ও সেশন সিস্টেম সেটিংস ★★★
LOGIN_COST = 10              # ১টি বট অনলাইন করতে কত কয়েন কাটবে
REFERRAL_BONUS = 5           # রেফার করলে কত কয়েন পাবে
STARTING_COINS = 5          # নতুন ইউজার শুরুতে কত কয়েন পাবে

# ★★★ ৫. সেশন টাইমার (ঘণ্টায়) ★★★
SESSION_DURATION_HOURS = 99999  # ৪৮ ঘণ্টা = ২ দিন

# ★★★ ৬. কয়েন বিক্রেতার টেলিগ্রাম ইউজারনেম ★★★
COIN_SELLER_CONTACT = "@rudrohasan5967468959"

# ★★★ ৭. ডাটাবেস ফাইল ★★★
DB_FILE = os.getenv("DB_FILE", "hasan_bot_data.json")


if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is required.")
if MAIN_ADMIN_ID <= 0:
    raise RuntimeError("Set MAIN_ADMIN_ID to your Telegram numeric user ID.")
