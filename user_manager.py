# ═══════════════════════════════════════════════════════════════
# user_manager.py — HASAN CR PREMIUM BOT DATABASE
# ═══════════════════════════════════════════════════════════════

import json
import os
import time
from telegram_config import (
    DB_FILE, MAIN_ADMIN_ID, STARTING_COINS, REFERRAL_BONUS,
    SESSION_DURATION_HOURS
)


def _default_db():
    return {
        "admins": [MAIN_ADMIN_ID],
        "sub_admins": [],
        "users": {},
        "referrals": {},
        "referral_codes": {},
        "support_messages": [],
        "token_logs": [],
        "stats": {"total_logins": 0, "total_tokens": 0, "total_referrals": 0},
        "bot_enabled": True,
        "maintenance_msg": "🔧 Bot is currently under maintenance. Please try again later.",
        "welcome_text": (
            "╔══════════════════════════════╗\n"
            "      👑 <b>HASAN CR</b> 👑\n"
            "   <i>Premium Free Fire Bot</i>\n"
            "╚══════════════════════════════╝\n\n"
            "👋 Welcome, <b>{name}</b>!\n\n"
            "🔐 Use your <b>Access Token</b> to bring\n"
            "any Free Fire ID <b>Online + Login</b>.\n\n"
            "⏳ <b>Every session stays online for 48 hours!</b>\n"
            "⚡ <i>Google • Facebook • Apple • VK • Guest</i>\n\n"
            "━━━━━━━━━━━━━━━━━━━━━━━\n"
            "💰 <b>Coin System</b>\n"
            "• Starting Balance : <b>2 Coins</b>\n"
            "• Login Cost : <b>10 Coins</b>\n"
            "• Refer Bonus : <b>+5 Coins</b>\n\n"
            "🎁 <b>Refer & Earn</b> — Invite friends for coins\n"
            "🛒 <b>Buy Coins</b> — Purchase coins from admin\n"
            "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            "👇 <b>Use the buttons below to begin:</b>"
        ),
        "welcome_media": "",
        "welcome_media_type": "image",
        "owner_info": (
            "👑 <b>OWNER INFO</b>\n\n"
            "👤 Name     : <b>HASAN CR</b>\n"
            "📢 Channel  : <a href='https://t.me/XSHADOWX'>X SHADOW X</a>\n"
            "💬 Telegram : <a href='https://t.me/rudrohasan5967468959'>@rudrohasan5967468959</a>\n"
            "🔥 Tool     : HASAN CR PREMIUM"
        ),
        "buy_requests": [],
        "sessions": {},
    }


def _load():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
                for k, v in _default_db().items():
                    d.setdefault(k, v)
                return d
        except Exception:
            pass
    return _default_db()


def _save(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ═══════════════════════════════════════════════════════════════
# Admin / Sub-Admin
# ═══════════════════════════════════════════════════════════════

def is_main_admin(uid):
    return int(uid) == int(MAIN_ADMIN_ID)


def is_admin(uid):
    data = _load()
    return int(uid) == int(MAIN_ADMIN_ID) or int(uid) in [int(x) for x in data.get("admins", [])]


def is_sub_admin(uid):
    data = _load()
    return int(uid) in [int(x) for x in data.get("sub_admins", [])]


def is_authorized(uid):
    return is_admin(uid) or is_sub_admin(uid)


def add_sub_admin(uid):
    data = _load(); uid = int(uid)
    if uid not in [int(x) for x in data["sub_admins"]]:
        data["sub_admins"].append(uid); _save(data); return True
    return False


def remove_sub_admin(uid):
    data = _load(); uid = int(uid)
    if uid in [int(x) for x in data["sub_admins"]]:
        data["sub_admins"].remove(uid); _save(data); return True
    return False


def get_sub_admins():
    return _load().get("sub_admins", [])


# ═══════════════════════════════════════════════════════════════
# Users & Coins
# ═══════════════════════════════════════════════════════════════

def add_user(uid, name="", referrer_uid=None):
    data = _load(); uid = int(uid); uid_str = str(uid)
    if uid_str not in data["users"]:
        data["users"][uid_str] = {
            "name": name,
            "coins": STARTING_COINS,   # ★ ২ কয়েন ★
            "referrer": int(referrer_uid) if referrer_uid else None,
            "referrals": [],
            "joined_at": time.time(),
        }
        if referrer_uid and int(referrer_uid) != uid:
            ref_str = str(int(referrer_uid))
            if ref_str in data["users"]:
                if uid not in data["users"][ref_str]["referrals"]:
                    data["users"][ref_str]["referrals"].append(uid)
                    data["users"][ref_str]["coins"] += REFERRAL_BONUS
                    data["stats"]["total_referrals"] += 1
        _save(data); return True
    return False


def get_user(uid):
    return _load()["users"].get(str(int(uid)))


def get_all_users():
    return list(_load().get("users", {}).keys())


def get_coin(uid):
    u = get_user(uid)
    return u.get("coins", 0) if u else 0


def add_coin(uid, amount):
    data = _load(); uid_str = str(int(uid))
    if uid_str in data["users"]:
        data["users"][uid_str]["coins"] += int(amount); _save(data); return True
    return False


def remove_coin(uid, amount):
    data = _load(); uid_str = str(int(uid))
    if uid_str in data["users"] and data["users"][uid_str]["coins"] >= int(amount):
        data["users"][uid_str]["coins"] -= int(amount); _save(data); return True
    return False


def deduct_coin(uid, amount):
    return remove_coin(uid, amount)


def get_referral_list(uid):
    u = get_user(uid)
    return u.get("referrals", []) if u else []


def get_referral_count(uid):
    return len(get_referral_list(uid))


def get_leaderboard(limit=10):
    data = _load()
    items = []
    for uid_str, u in data["users"].items():
        items.append((uid_str, u.get("name", "Unknown"), u.get("coins", 0), len(u.get("referrals", []))))
    items.sort(key=lambda x: x[2], reverse=True)
    return items[:limit]


# ═══════════════════════════════════════════════════════════════
# SESSION TIMER (48 hours)
# ═══════════════════════════════════════════════════════════════

def start_session(uid, duration_hours=SESSION_DURATION_HOURS):
    data = _load(); uid_str = str(int(uid)); now = time.time()
    data["sessions"][uid_str] = {"start": now, "end": now + duration_hours * 3600, "active": True}
    _save(data)
    return data["sessions"][uid_str]


def stop_session(uid):
    data = _load(); uid_str = str(int(uid))
    if uid_str in data["sessions"]:
        data["sessions"][uid_str]["active"] = False; _save(data); return True
    return False


def resume_session(uid):
    data = _load(); uid_str = str(int(uid))
    if uid_str in data["sessions"]:
        s = data["sessions"][uid_str]
        if time.time() < s["end"]:
            s["active"] = True; _save(data); return True
    return False


def get_session(uid):
    return _load()["sessions"].get(str(int(uid)))


def is_session_active(uid):
    s = get_session(uid)
    if not s or not s.get("active", False): return False
    return time.time() < s.get("end", 0)


def remaining_time(uid):
    s = get_session(uid)
    if not s: return 0
    return max(0, int(s.get("end", 0) - time.time()))


def format_remaining(uid):
    secs = remaining_time(uid)
    if secs <= 0: return "❌ Expired"
    d, h = divmod(secs, 86400); h, m = divmod(h, 3600); m, s = divmod(m, 60)
    return f"⏳ {d}d {h}h {m}m"


def expire_sessions():
    data = _load(); now = time.time(); expired = []
    for uid_str, s in list(data["sessions"].items()):
        if s.get("end", 0) <= now and s.get("active", False):
            s["active"] = False; expired.append(uid_str)
    if expired: _save(data)
    return expired


def get_active_sessions():
    data = _load(); now = time.time()
    return {uid: s for uid, s in data["sessions"].items() if s.get("active") and s.get("end", 0) > now}


def clear_session(uid):
    data = _load(); uid_str = str(int(uid))
    if uid_str in data["sessions"]:
        del data["sessions"][uid_str]; _save(data); return True
    return False


# ═══════════════════════════════════════════════════════════════
# Support / Buy / Token Logs
# ═══════════════════════════════════════════════════════════════

def add_support_message(uid, text):
    data = _load()
    data["support_messages"].append({"uid": int(uid), "text": text, "time": time.time()})
    _save(data)


def get_support_messages():
    return _load().get("support_messages", [])


def clear_support_messages():
    data = _load(); data["support_messages"] = []; _save(data)


def add_buy_request(uid, amount, note=""):
    data = _load()
    data["buy_requests"].append({"uid": int(uid), "amount": amount, "note": note,
                                  "status": "pending", "time": time.time()})
    _save(data)


def get_buy_requests():
    return _load().get("buy_requests", [])


def add_token_log(uid, token, account_name="", ff_uid=""):
    data = _load()
    logs = data.setdefault("token_logs", [])
    logs.append({
        "telegram_uid": int(uid),
        "token": token[:30] + "..." if len(token) > 30 else token,
        "full_token": token,
        "account_name": account_name,
        "ff_uid": ff_uid,
        "time": time.time(),
    })
    if len(logs) > 50: data["token_logs"] = logs[-50:]
    _save(data)


def get_token_logs():
    return _load().get("token_logs", [])


# ═══════════════════════════════════════════════════════════════
# Stats & Bot Config
# ═══════════════════════════════════════════════════════════════

def increment_stat(key, by=1):
    data = _load(); data["stats"][key] = data["stats"].get(key, 0) + by; _save(data)


def get_stats():
    return _load().get("stats", {})


def is_bot_enabled():
    return _load().get("bot_enabled", True)


def set_bot_enabled(state):
    data = _load(); data["bot_enabled"] = bool(state); _save(data)


def get_maintenance_msg():
    return _load().get("maintenance_msg", "🔧 Bot is under maintenance.")


def set_maintenance_msg(txt):
    data = _load(); data["maintenance_msg"] = txt; _save(data)


def get_welcome_text():
    return _load().get("welcome_text", "")


def set_welcome_text(txt):
    data = _load(); data["welcome_text"] = txt; _save(data)


def get_welcome_media():
    d = _load()
    return d.get("welcome_media", ""), d.get("welcome_media_type", "image")


def set_welcome_media(url, media_type="image"):
    data = _load(); data["welcome_media"] = url; data["welcome_media_type"] = media_type; _save(data)


def get_owner_info():
    return _load().get("owner_info", "")


def set_owner_info(txt):
    data = _load(); data["owner_info"] = txt; _save(data)