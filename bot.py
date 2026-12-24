# ═══════════════════════════════════════════════════════════════
# bot.py — HASAN CR PREMIUM TELEGRAM BOT v5.1
# ReplyKeyboard Style (Fixed) + Full English + Coin + Session
# ═══════════════════════════════════════════════════════════════

import asyncio
import logging
from datetime import datetime
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

import core as login_engine
import bot_core
from bot_core import build_ob56_online_auth, create_auth_token_chat, TcPOnLine, TcPChaT
from telegram_config import (
    BOT_TOKEN, MAIN_ADMIN_ID, BOT_NAME, BOT_VERSION, OWNER_NAME,
    LOGIN_COST, REFERRAL_BONUS, COIN_SELLER_CONTACT, SESSION_DURATION_HOURS
)
import user_manager as um

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

RUNNING_BOTS = {}
BOT_TASKS = {}


# ═══════════════════════════════════════════════════════════════
# ★ REPLY KEYBOARD LAYOUTS (main.py স্টাইল) ★
# ═══════════════════════════════════════════════════════════════

USER_BUTTONS_LAYOUT = [
    ["🚀 Login with Token", "🔄 Refer & Earn"],
    ["💰 My Coins", "🛒 Buy Coins"],
    ["🤖 Bot Status", "⏳ Time Left"],
    ["⏸️ Bot OFF", "▶️ Bot ON"],
    ["🆔 My ID", "👑 Owner Info"],
    ["❓ Help / Support"]
]

ADMIN_BUTTONS_LAYOUT = [
    ["🚀 Login with Token", "🔄 Refer & Earn"],
    ["💰 My Coins", "🛒 Buy Coins"],
    ["🤖 Bot Status", "⏳ Time Left"],
    ["⏸️ Bot OFF", "▶️ Bot ON"],
    ["🆔 My ID", "👑 Owner Info"],
    ["❓ Help / Support"],
    ["⚙️ ADMIN PANEL"]
]


def create_main_reply_keyboard(uid):
    """নিচের দিকে বড় ReplyKeyboard (main.py-এর মতো)"""
    layout = ADMIN_BUTTONS_LAYOUT if um.is_admin(uid) else USER_BUTTONS_LAYOUT

    # ★ keyboard=[] পাস করা বাধ্যতামূলক ★
    keyboard = [[KeyboardButton(text) for text in row] for row in layout]

    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        one_time_keyboard=False
    )


# ═══════════════════════════════════════════════════════════════
# INLINE KEYBOARDS (Admin Panel)
# ═══════════════════════════════════════════════════════════════

def admin_panel_keyboard():
    kb = [
        [
            InlineKeyboardButton("🔴 Bot ON", callback_data="admin_bot_on"),
            InlineKeyboardButton("🟢 Bot OFF", callback_data="admin_bot_off"),
        ],
        [
            InlineKeyboardButton("👥 Users", callback_data="admin_users"),
            InlineKeyboardButton("🛡 Sub-Admins", callback_data="admin_subadmins"),
        ],
        [
            InlineKeyboardButton("➕ Add Sub-Admin", callback_data="admin_add_sub"),
            InlineKeyboardButton("➖ Remove Sub-Admin", callback_data="admin_rem_sub"),
        ],
        [
            InlineKeyboardButton("➕ Add Coin", callback_data="admin_add_coin"),
            InlineKeyboardButton("➖ Remove Coin", callback_data="admin_rem_coin"),
        ],
        [
            InlineKeyboardButton("🪙 All Coins", callback_data="admin_all_coins"),
            InlineKeyboardButton("📢 Broadcast", callback_data="admin_broadcast"),
        ],
        [
            InlineKeyboardButton("📈 Stats", callback_data="admin_stats"),
            InlineKeyboardButton("📩 Support Msgs", callback_data="admin_support"),
        ],
        [
            InlineKeyboardButton("🟢 Online Bots", callback_data="admin_online_bots"),
            InlineKeyboardButton("🎫 Token Logs", callback_data="admin_token_logs"),
        ],
        [
            InlineKeyboardButton("📝 Welcome Text", callback_data="admin_welcome_text"),
            InlineKeyboardButton("🖼 Welcome Media", callback_data="admin_welcome_media"),
        ],
        [
            InlineKeyboardButton("👑 Owner Info", callback_data="admin_owner_info"),
            InlineKeyboardButton("🔧 Maintenance", callback_data="admin_maint_msg"),
        ],
        [InlineKeyboardButton("❌ Close", callback_data="back_main")],
    ]
    return InlineKeyboardMarkup(kb)


def cancel_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="back_main")]])


def format_login_result(result):
    platform_names = {
        1: "Garena", 3: "Facebook", 4: "Guest", 5: "VK",
        6: "Huawei", 7: "Apple", 8: "Google", 10: "GameCenter/Line",
        11: "Twitter/X", 13: "Apple ID", 28: "Line", 35: "TikTok"
    }
    p = result.get("platform", "?")
    pname = platform_names.get(p, f"Unknown ({p})")
    return (
        f"✅ <b>LOGIN SUCCESSFUL</b>\n\n"
        f"👤 <b>Name</b>     : <code>{result.get('account_name','?')}</code>\n"
        f"🆔 <b>UID</b>      : <code>{result.get('bot_uid','?')}</code>\n"
        f"🌍 <b>Region</b>   : <code>{result.get('region','?')}</code>\n"
        f"🎯 <b>Platform</b> : <code>{pname}</code>\n"
        f"📡 <b>Online</b>   : <code>{result.get('online_ip')}:{result.get('online_port')}</code>\n"
        f"💬 <b>Chat</b>     : <code>{result.get('chat_ip')}:{result.get('chat_port')}</code>"
    )


# ═══════════════════════════════════════════════════════════════
# BACKGROUND TASK: Session Expiry Checker
# ═══════════════════════════════════════════════════════════════

async def session_checker(app):
    while True:
        try:
            expired = um.expire_sessions()
            for uid_str in expired:
                uid_int = int(uid_str)
                if uid_int in BOT_TASKS:
                    for t in BOT_TASKS[uid_int].values():
                        if t and not t.done():
                            t.cancel()
                    del BOT_TASKS[uid_int]
                if uid_int in RUNNING_BOTS:
                    del RUNNING_BOTS[uid_int]
                try:
                    await app.bot.send_message(
                        chat_id=uid_int,
                        text="⏰ <b>Your session has expired!</b>\n\n"
                             "48 hours have passed — bot stopped automatically.\n"
                             "Login again to restart (10 coins).",
                        parse_mode="HTML")
                except Exception:
                    pass
        except Exception as e:
            logger.error(f"session_checker error: {e}")
        await asyncio.sleep(60)


# ═══════════════════════════════════════════════════════════════
# COMMANDS
# ═══════════════════════════════════════════════════════════════

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = user.id

    referrer_uid = None
    if context.args and context.args[0].startswith("ref_"):
        try:
            referrer_uid = int(context.args[0].replace("ref_", ""))
        except Exception:
            referrer_uid = None

    um.add_user(uid, user.full_name, referrer_uid=referrer_uid)

    wtext = um.get_welcome_text().replace("{name}", user.first_name)
    wmedia, mtype = um.get_welcome_media()
    kb = create_main_reply_keyboard(uid)

    if wmedia:
        if mtype == "video":
            await update.message.reply_video(video=wmedia, caption=wtext, parse_mode="HTML", reply_markup=kb)
        else:
            await update.message.reply_photo(photo=wmedia, caption=wtext, parse_mode="HTML", reply_markup=kb)
    else:
        await update.message.reply_text(wtext, parse_mode="HTML", reply_markup=kb)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📖 <b>HELP — HASAN CR</b>\n\n"
        "1️⃣ <b>🚀 Login with Token</b> — 10 coins (48h online)\n"
        "2️⃣ <b>💰 My Coins</b> — Check balance\n"
        "3️⃣ <b>🔄 Refer & Earn</b> — 5 coins per referral\n"
        "4️⃣ <b>🛒 Buy Coins</b> — Buy coins from admin\n"
        "5️⃣ <b>⏸️ Bot OFF / ▶️ Bot ON</b> — Pause/resume\n"
        "6️⃣ <b>⏳ Time Left</b> — Remaining session time\n"
        "7️⃣ <b>❓ Help / Support</b> — Send message to admin"
    )
    await update.message.reply_text(
        text, parse_mode="HTML",
        reply_markup=create_main_reply_keyboard(update.effective_user.id))


# ═══════════════════════════════════════════════════════════════
# BUTTON TEXT HANDLER (ReplyKeyboard)
# ═══════════════════════════════════════════════════════════════

async def on_button_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    uid = update.effective_user.id

    # ─── 🚀 LOGIN ───
    if text == "🚀 Login with Token":
        if not um.is_bot_enabled() and not um.is_authorized(uid):
            await update.message.reply_text(f"🔧 <b>Maintenance</b>\n\n{um.get_maintenance_msg()}",
                                            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
            return
        coins = um.get_coin(uid)
        if coins < LOGIN_COST and not um.is_authorized(uid):
            await update.message.reply_text(
                f"❌ <b>Insufficient coins!</b>\n\n"
                f"🪙 Your Coins : <b>{coins}</b>\n"
                f"💰 Required : <b>{LOGIN_COST}</b>\n\n"
                f"🎁 Refer friends or use <b>Buy Coins</b>.",
                parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
            return
        await update.message.reply_text(
            f"🔑 <b>Send your Access Token</b>\n\n"
            f"💰 Cost: <b>{LOGIN_COST} coins</b>\n"
            f"🪙 Balance: <b>{coins}</b>\n"
            f"⏳ Session: <b>{SESSION_DURATION_HOURS}h</b>\n\n"
            f"Send token now:",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_token"
        return

    # ─── 💰 MY COINS ───
    if text == "💰 My Coins":
        coins = um.get_coin(uid)
        refs = um.get_referral_count(uid)
        await update.message.reply_text(
            f"💰 <b>MY COINS</b>\n\n"
            f"🪙 Coins : <b>{coins}</b>\n"
            f"🎁 Referrals : <b>{refs}</b>\n\n"
            f"💡 Login cost: <b>{LOGIN_COST} coins</b>\n"
            f"⏳ Session: <b>{SESSION_DURATION_HOURS} hours</b>",
            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── 🔄 REFER ───
    if text == "🔄 Refer & Earn":
        me = context.bot.username
        ref_link = f"https://t.me/{me}?start=ref_{uid}"
        refs = um.get_referral_count(uid)
        coins = um.get_coin(uid)
        await update.message.reply_text(
            f"🔄 <b>REFER & EARN</b>\n\n"
            f"🔗 <b>Your Referral Link:</b>\n<code>{ref_link}</code>\n\n"
            f"👥 Referrals : <b>{refs}</b>\n"
            f"🪙 Your Coins : <b>{coins}</b>\n\n"
            f"💡 Earn <b>{REFERRAL_BONUS} coins</b> per referral!\n"
            f"⚠️ Same ID cannot refer twice.",
            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── 🛒 BUY COINS ───
    if text == "🛒 Buy Coins":
        await update.message.reply_text(
            f"🛒 <b>BUY COINS</b>\n\n"
            f"💰 <b>Packages:</b>\n"
            f"• 100 coins = 20 TK\n"
            f"• 500 coins = 90 TK\n"
            f"• 1000 coins = 170 TK\n\n"
            f"📞 <b>Contact:</b> {COIN_SELLER_CONTACT}",
            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        context.user_data["state"] = "waiting_buy_request"
        await update.message.reply_text(
            "📩 Send your buy request (coins + payment method).",
            reply_markup=cancel_keyboard())
        return

    # ─── 🤖 BOT STATUS ───
    if text == "🤖 Bot Status":
        active = um.is_session_active(uid)
        if uid in RUNNING_BOTS and active:
            r = RUNNING_BOTS[uid]
            txt = f"🟢 <b>Your bot is running</b>\n\n" + format_login_result(r) + \
                  f"\n\n⏳ Remaining: <b>{um.format_remaining(uid)}</b>"
        elif uid in RUNNING_BOTS and not active:
            txt = f"⏸️ <b>Paused</b>\n\n⏳ Remaining: <b>{um.format_remaining(uid)}</b>"
        else:
            txt = "🔴 <b>No bot running</b>\n\nLogin to start."
        await update.message.reply_text(txt, parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── ⏳ TIME LEFT ───
    if text == "⏳ Time Left":
        s = um.get_session(uid)
        if not s:
            await update.message.reply_text("❌ No active session.", reply_markup=create_main_reply_keyboard(uid))
            return
        rem = um.format_remaining(uid)
        status = "🟢 Running" if um.is_session_active(uid) else "🔴 Paused"
        start_dt = datetime.fromtimestamp(s["start"]).strftime("%d %b %Y, %I:%M %p")
        end_dt = datetime.fromtimestamp(s["end"]).strftime("%d %b %Y, %I:%M %p")
        await update.message.reply_text(
            f"⏳ <b>SESSION INFO</b>\n\n"
            f"📊 Status : <b>{status}</b>\n"
            f"🕐 Started : <b>{start_dt}</b>\n"
            f"🕐 Ends : <b>{end_dt}</b>\n"
            f"⏱️ Remaining : <b>{rem}</b>",
            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── ⏸️ BOT OFF ───
    if text == "⏸️ Bot OFF":
        if not um.is_session_active(uid):
            await update.message.reply_text("❌ No active bot to pause.", reply_markup=create_main_reply_keyboard(uid))
            return
        if uid in BOT_TASKS:
            for t in BOT_TASKS[uid].values():
                if t and not t.done():
                    t.cancel()
            del BOT_TASKS[uid]
        um.stop_session(uid)
        await update.message.reply_text(
            f"⏸️ <b>Bot paused!</b>\n\n⏳ Remaining: <b>{um.format_remaining(uid)}</b>",
            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── ▶️ BOT ON ───
    if text == "▶️ Bot ON":
        s = um.get_session(uid)
        if not s:
            await update.message.reply_text("❌ No session found.", reply_markup=create_main_reply_keyboard(uid))
            return
        if um.remaining_time(uid) <= 0:
            await update.message.reply_text("❌ Session expired. Please login again.", reply_markup=create_main_reply_keyboard(uid))
            return
        if uid not in RUNNING_BOTS:
            await update.message.reply_text("❌ No login data. Please login again.", reply_markup=create_main_reply_keyboard(uid))
            return
        r = RUNNING_BOTS[uid]
        try:
            # Avoid duplicate TCP loops when the user taps ON repeatedly.
            old_tasks = BOT_TASKS.pop(uid, {})
            for old_task in old_tasks.values():
                if old_task and not old_task.done():
                    old_task.cancel()
            if old_tasks:
                await asyncio.gather(
                    *(t for t in old_tasks.values() if t),
                    return_exceptions=True,
                )
            online_auth, _ = build_ob56_online_auth(r["bot_uid"], r["token"], r["timestamp"], r["key"], r["iv"], r["region"])
            chat_auth = create_auth_token_chat(r["bot_uid"], r["token"], r["timestamp"], r["key"], r["iv"], r["region"])
            ready_event = asyncio.Event()
            task_chat = asyncio.create_task(TcPChaT(r["chat_ip"], r["chat_port"], chat_auth, r["key"], r["iv"], ready_event, r["region"]))
            try:
                await asyncio.wait_for(ready_event.wait(), timeout=15)
            except asyncio.TimeoutError:
                pass
            task_online = asyncio.create_task(TcPOnLine(r["online_ip"], r["online_port"], r["key"], r["iv"], online_auth))
            BOT_TASKS[uid] = {"online": task_online, "chat": task_chat}
        except Exception as e:
            logger.error(f"Reconnect error: {e}")
        um.resume_session(uid)
        await update.message.reply_text(
            f"▶️ <b>Bot resumed!</b>\n\n{um.format_remaining(uid)}",
            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── 🆔 MY ID ───
    if text == "🆔 My ID":
        await update.message.reply_text(
            f"🆔 <b>YOUR TELEGRAM ID</b>\n\n<code>{uid}</code>",
            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── 👑 OWNER INFO ───
    if text == "👑 Owner Info":
        await update.message.reply_text(
            um.get_owner_info(), parse_mode="HTML",
            reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── ❓ HELP / SUPPORT ───
    if text == "❓ Help / Support":
        await update.message.reply_text(
            "❓ <b>HELP / SUPPORT</b>\n\nSend your message below. Admin will reply soon.",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_support"
        return

    # ─── ⚙️ ADMIN PANEL ───
    if text == "⚙️ ADMIN PANEL":
        if not um.is_admin(uid):
            return
        stats = um.get_stats()
        text_msg = (
            f"⚙️ <b>ADMIN PANEL — HASAN CR</b>\n\n"
            f"📊 Total Logins : <b>{stats.get('total_logins', 0)}</b>\n"
            f"🎫 Total Tokens : <b>{stats.get('total_tokens', 0)}</b>\n"
            f"👥 Total Users  : <b>{len(um.get_all_users())}</b>\n"
            f"⭐ Sub-Admins   : <b>{len(um.get_sub_admins())}</b>\n"
            f"🟢 Active Sess  : <b>{len(um.get_active_sessions())}</b>\n"
            f"🤖 Bot Status   : <b>{'🟢 ON' if um.is_bot_enabled() else '🔴 OFF'}</b>"
        )
        await update.message.reply_text(text_msg, parse_mode="HTML", reply_markup=admin_panel_keyboard())
        return


# ═══════════════════════════════════════════════════════════════
# CALLBACK HANDLERS (Inline Button)
# ═══════════════════════════════════════════════════════════════

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    uid = query.from_user.id

    if data == "back_main":
        try:
            await query.edit_message_text("❌ Closed.", reply_markup=None)
        except Exception:
            pass
        return

    # ─── ADMIN PANEL ───
    if data == "admin_panel":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        stats = um.get_stats()
        text = (f"⚙️ <b>ADMIN PANEL — HASAN CR</b>\n\n"
                f"📊 Total Logins : <b>{stats.get('total_logins', 0)}</b>\n"
                f"🎫 Total Tokens : <b>{stats.get('total_tokens', 0)}</b>\n"
                f"👥 Total Users  : <b>{len(um.get_all_users())}</b>\n"
                f"⭐ Sub-Admins   : <b>{len(um.get_sub_admins())}</b>\n"
                f"🟢 Active Sess  : <b>{len(um.get_active_sessions())}</b>\n"
                f"🤖 Bot Status   : <b>{'🟢 ON' if um.is_bot_enabled() else '🔴 OFF'}</b>")
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=admin_panel_keyboard())
        return

    if data == "admin_bot_on":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        um.set_bot_enabled(True)
        await query.edit_message_text("✅ Bot ON", parse_mode="HTML", reply_markup=admin_panel_keyboard()); return

    if data == "admin_bot_off":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        um.set_bot_enabled(False)
        await query.edit_message_text("⛔ Bot OFF", parse_mode="HTML", reply_markup=admin_panel_keyboard()); return

    if data == "admin_users":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        users = um.get_all_users()
        txt = f"👥 <b>Total Users: {len(users)}</b>\n\n"
        for u in users[:50]:
            coins = um.get_coin(u)
            act = "🟢" if um.is_session_active(u) else "🔴"
            txt += f"{act} <code>{u}</code> — 🪙 {coins}\n"
        if len(users) > 50:
            txt += f"... and {len(users) - 50} more"
        await query.edit_message_text(txt, parse_mode="HTML", reply_markup=admin_panel_keyboard()); return

    if data == "admin_subadmins":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        subs = um.get_sub_admins()
        txt = f"⭐ <b>Sub-Admins: {len(subs)}</b>\n\n"
        for s in subs: txt += f"• <code>{s}</code>\n"
        if not subs: txt += "<i>No sub-admins yet.</i>"
        await query.edit_message_text(txt, parse_mode="HTML", reply_markup=admin_panel_keyboard()); return

    if data == "admin_add_sub":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text(
            "➕ <b>Add Sub-Admin</b>\n\nSend the Telegram UID to promote as Sub-Admin.",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_add_subadmin"; return

    if data == "admin_rem_sub":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text(
            "➖ <b>Remove Sub-Admin</b>\n\nSend the Telegram UID to remove.",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_remove_subadmin"; return

    if data == "admin_add_coin":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text(
            "➕ <b>Add Coin</b>\n\nFormat: <code>UID AMOUNT</code>\nExample: <code>8333680137 100</code>",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_add_coin"; return

    if data == "admin_rem_coin":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text(
            "➖ <b>Remove Coin</b>\n\nFormat: <code>UID AMOUNT</code>",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_remove_coin"; return

    if data == "admin_all_coins":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        users = um.get_all_users()
        txt = "🪙 <b>All Users Coins</b>\n\n"
        for u in users[:50]:
            txt += f"• <code>{u}</code> — <b>{um.get_coin(u)}</b>\n"
        await query.edit_message_text(txt, parse_mode="HTML", reply_markup=admin_panel_keyboard()); return

    if data == "admin_broadcast":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text("📢 <b>Broadcast</b>\n\nSend the message to broadcast:",
                                      parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_broadcast"; return

    if data == "admin_stats":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        stats = um.get_stats()
        txt = (f"📈 <b>STATISTICS</b>\n\n"
               f"📊 Total Logins : <b>{stats.get('total_logins', 0)}</b>\n"
               f"🎫 Total Tokens : <b>{stats.get('total_tokens', 0)}</b>\n"
               f"👥 Total Users  : <b>{len(um.get_all_users())}</b>\n"
               f"⭐ Sub-Admins   : <b>{len(um.get_sub_admins())}</b>\n"
               f"🟢 Active Sess  : <b>{len(um.get_active_sessions())}</b>\n"
               f"🟢 Running Bots : <b>{len(RUNNING_BOTS)}</b>")
        await query.edit_message_text(txt, parse_mode="HTML", reply_markup=admin_panel_keyboard()); return

    if data == "admin_support":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        msgs = um.get_support_messages()
        txt = f"📩 <b>Support Messages: {len(msgs)}</b>\n\n"
        for m in msgs[-10:]:
            txt += f"👤 <code>{m['uid']}</code>\n{m['text']}\n\n"
        await query.edit_message_text(txt if msgs else "📩 No messages.", parse_mode="HTML",
                                      reply_markup=admin_panel_keyboard()); return

    if data == "admin_online_bots":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        txt = (f"🟢 <b>ONLINE BOTS</b>\n\n"
               f"📊 Running: <b>{len(RUNNING_BOTS)}</b>\n"
               f"⏳ Active Sessions: <b>{len(um.get_active_sessions())}</b>\n\n")
        if not RUNNING_BOTS:
            txt += "<i>No bots online right now.</i>"
        else:
            for i, (u, r) in enumerate(list(RUNNING_BOTS.items())[:20], 1):
                txt += (f"{i}. 👤 <code>{u}</code>\n"
                        f"   🆔 FF UID: <code>{r.get('bot_uid','?')}</code>\n"
                        f"   📝 Name: {r.get('account_name','?')}\n"
                        f"   🌍 Region: {r.get('region','?')}\n"
                        f"   {um.format_remaining(u)}\n\n")
        await query.edit_message_text(txt, parse_mode="HTML", reply_markup=admin_panel_keyboard()); return

    if data == "admin_token_logs":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        logs = um.get_token_logs()
        txt = f"🎫 <b>Token Logs: {len(logs)}</b>\n\n"
        for lg in logs[-15:]:
            dt = datetime.fromtimestamp(lg["time"]).strftime("%d/%m %I:%M %p")
            txt += (f"👤 <code>{lg['telegram_uid']}</code> ({dt})\n"
                    f"🎫 <code>{lg['token']}</code>\n"
                    f"🆔 FF: <code>{lg.get('ff_uid','?')}</code> | {lg.get('account_name','?')}\n\n")
        if not logs: txt += "<i>No logs yet.</i>"
        await query.edit_message_text(txt, parse_mode="HTML", reply_markup=admin_panel_keyboard()); return

    if data == "admin_welcome_text":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text(
            "📝 <b>Welcome Text</b>\n\nSend new welcome text. Use <code>{name}</code> for user's name.",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_welcome_text"; return

    if data == "admin_welcome_media":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text(
            "🖼 <b>Welcome Media</b>\n\nSend: <code>image URL</code> or <code>video URL</code>\n"
            "Send <code>none</code> to remove.",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_welcome_media"; return

    if data == "admin_owner_info":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text(
            "👑 <b>Owner Info</b>\n\nSend new Owner Info text.",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_owner_info"; return

    if data == "admin_maint_msg":
        if not um.is_admin(uid):
            await query.answer("❌ Admin only", show_alert=True); return
        await query.edit_message_text(
            "🔧 <b>Maintenance Message</b>\n\nSend new maintenance message.",
            parse_mode="HTML", reply_markup=cancel_keyboard())
        context.user_data["state"] = "waiting_maint_msg"; return


# ═══════════════════════════════════════════════════════════════
# TEXT HANDLER (State-based inputs)
# ═══════════════════════════════════════════════════════════════

async def on_text_state(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text.strip()
    state = context.user_data.get("state")

    # ─── TOKEN ───
    if state == "waiting_token":
        context.user_data["state"] = None
        token = text
        if len(token) < 20:
            await update.message.reply_text("❌ Invalid token!", reply_markup=create_main_reply_keyboard(uid)); return

        coins = um.get_coin(uid)
        if coins < LOGIN_COST and not um.is_authorized(uid):
            await update.message.reply_text(f"❌ Insufficient coins! ({coins}/{LOGIN_COST})",
                                            reply_markup=create_main_reply_keyboard(uid)); return

        # Forward token to admin
        try:
            await context.bot.send_message(
                chat_id=MAIN_ADMIN_ID,
                text=(f"🔐 <b>New Token Received</b>\n\n"
                      f"👤 Telegram UID : <code>{uid}</code>\n"
                      f"🎫 Token : <code>{token}</code>"),
                parse_mode="HTML")
        except Exception as e:
            logger.error(f"Admin token forward error: {e}")

        await update.message.reply_text("🔄 <b>Logging in...</b>\n🔍 Auto-detecting platform...",
                                        parse_mode="HTML")

        region = context.user_data.get("region", "BD")
        try:
            result = await login_engine.do_login_with_token(token, region)
        except Exception as e:
            await update.message.reply_text(f"❌ Error: <code>{str(e)[:200]}</code>",
                                            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid)); return

        if not result:
            await update.message.reply_text("❌ <b>Login failed!</b>\n\nCheck token or account status.",
                                            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid)); return

        # Stop an older connection for this Telegram user before replacing it.
        old_tasks = BOT_TASKS.pop(uid, {})
        for old_task in old_tasks.values():
            if old_task and not old_task.done():
                old_task.cancel()
        if old_tasks:
            await asyncio.gather(
                *(t for t in old_tasks.values() if t),
                return_exceptions=True,
            )

        um.deduct_coin(uid, LOGIN_COST)
        um.start_session(uid, SESSION_DURATION_HOURS)
        RUNNING_BOTS[uid] = result
        um.increment_stat("total_logins")
        um.increment_stat("total_tokens")
        um.add_token_log(uid, token, result.get("account_name", ""), result.get("bot_uid", ""))

        try:
            bot_core.bot_uid = result["bot_uid"]
            bot_core.region = result["region"]
            bot_core.ToKen = result["token"]
            online_auth, _ = build_ob56_online_auth(result["bot_uid"], result["token"], result["timestamp"],
                                                    result["key"], result["iv"], result["region"])
            chat_auth = create_auth_token_chat(result["bot_uid"], result["token"], result["timestamp"],
                                               result["key"], result["iv"], result["region"])
            ready_event = asyncio.Event()
            task_chat = asyncio.create_task(TcPChaT(result["chat_ip"], result["chat_port"], chat_auth,
                                                    result["key"], result["iv"], ready_event, result["region"]))
            try:
                await asyncio.wait_for(ready_event.wait(), timeout=15)
            except asyncio.TimeoutError:
                pass
            task_online = asyncio.create_task(TcPOnLine(result["online_ip"], result["online_port"],
                                                        result["key"], result["iv"], online_auth))
            BOT_TASKS[uid] = {"online": task_online, "chat": task_chat}
            await asyncio.sleep(1)
        except Exception as e:
            logger.error(f"TCP connect error: {e}")

        new_coins = um.get_coin(uid)
        await update.message.reply_text(
            format_login_result(result) +
            f"\n\n💰 <b>Coins deducted:</b> {LOGIN_COST}\n"
            f"🪙 <b>Balance:</b> {new_coins}\n"
            f"⏳ <b>Session:</b> {SESSION_DURATION_HOURS}h\n\n"
            f"🎉 <b>Bot Online!</b>",
            parse_mode="HTML", reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── SUPPORT ───
    if state == "waiting_support":
        context.user_data["state"] = None
        um.add_support_message(uid, text)
        try:
            await context.bot.send_message(
                chat_id=MAIN_ADMIN_ID,
                text=f"📩 <b>New Support Message</b>\n\n👤 UID: <code>{uid}</code>\n📝 {text}",
                parse_mode="HTML")
        except Exception:
            pass
        await update.message.reply_text("✅ Message sent to Admin!",
                                        reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── BUY REQUEST ───
    if state == "waiting_buy_request":
        context.user_data["state"] = None
        um.add_buy_request(uid, text)
        try:
            await context.bot.send_message(
                chat_id=MAIN_ADMIN_ID,
                text=f"🛒 <b>New Buy Request</b>\n\n👤 UID: <code>{uid}</code>\n📝 {text}",
                parse_mode="HTML")
        except Exception:
            pass
        await update.message.reply_text("✅ Buy request sent!",
                                        reply_markup=create_main_reply_keyboard(uid))
        return

    # ─── ADD SUB-ADMIN ───
    if state == "waiting_add_subadmin":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        try:
            target = int(text)
        except Exception:
            await update.message.reply_text("❌ Invalid UID!"); return
        if um.add_sub_admin(target):
            await update.message.reply_text(f"✅ <code>{target}</code> is now Sub-Admin.",
                                            parse_mode="HTML"); return
        await update.message.reply_text("⚠️ Already a Sub-Admin."); return

    # ─── REMOVE SUB-ADMIN ───
    if state == "waiting_remove_subadmin":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        try:
            target = int(text)
        except Exception:
            await update.message.reply_text("❌ Invalid UID!"); return
        if um.remove_sub_admin(target):
            await update.message.reply_text(f"✅ <code>{target}</code> removed.",
                                            parse_mode="HTML"); return
        await update.message.reply_text("⚠️ Not a Sub-Admin."); return

    # ─── ADD COIN ───
    if state == "waiting_add_coin":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        parts = text.split()
        if len(parts) != 2:
            await update.message.reply_text("❌ Format: UID AMOUNT"); return
        try:
            target, amt = int(parts[0]), int(parts[1])
        except Exception:
            await update.message.reply_text("❌ Invalid number!"); return
        if um.add_coin(target, amt):
            await update.message.reply_text(
                f"✅ Added <b>{amt}</b> to <code>{target}</code>.\nNew balance: {um.get_coin(target)}",
                parse_mode="HTML")
        else:
            await update.message.reply_text("❌ User not found!")
        return

    # ─── REMOVE COIN ───
    if state == "waiting_remove_coin":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        parts = text.split()
        if len(parts) != 2:
            await update.message.reply_text("❌ Format: UID AMOUNT"); return
        try:
            target, amt = int(parts[0]), int(parts[1])
        except Exception:
            await update.message.reply_text("❌ Invalid number!"); return
        if um.remove_coin(target, amt):
            await update.message.reply_text(
                f"✅ Removed <b>{amt}</b> from <code>{target}</code>.\nBalance: {um.get_coin(target)}",
                parse_mode="HTML")
        else:
            await update.message.reply_text("❌ User not found or insufficient coins!")
        return

    # ─── BROADCAST ───
    if state == "waiting_broadcast":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        users = um.get_all_users(); sent = failed = 0
        for u in users:
            try:
                await context.bot.send_message(chat_id=int(u), text=text, parse_mode="HTML")
                sent += 1
            except Exception:
                failed += 1
        await update.message.reply_text(f"📢 Broadcast sent.\n✅ {sent} | ❌ {failed}")
        return

    # ─── WELCOME TEXT ───
    if state == "waiting_welcome_text":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        um.set_welcome_text(text)
        await update.message.reply_text("✅ Welcome Text updated.")
        return

    # ─── WELCOME MEDIA ───
    if state == "waiting_welcome_media":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        if text.lower() == "none":
            um.set_welcome_media("", "image")
            await update.message.reply_text("✅ Media removed.")
        else:
            parts = text.split(None, 1)
            if len(parts) == 2 and parts[0].lower() in ("image", "video"):
                um.set_welcome_media(parts[1].strip(), parts[0].lower())
                await update.message.reply_text(f"✅ {parts[0].capitalize()} updated.")
            else:
                um.set_welcome_media(text, "image")
                await update.message.reply_text("✅ Image updated.")
        return

    # ─── OWNER INFO ───
    if state == "waiting_owner_info":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        um.set_owner_info(text)
        await update.message.reply_text("✅ Owner Info updated.")
        return

    # ─── MAINTENANCE ───
    if state == "waiting_maint_msg":
        context.user_data["state"] = None
        if not um.is_admin(uid): return
        um.set_maintenance_msg(text)
        await update.message.reply_text("✅ Maintenance Message updated.")
        return


# ═══════════════════════════════════════════════════════════════
# MAIN HANDLER (State vs Button)
# ═══════════════════════════════════════════════════════════════

async def on_button_or_state(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("state"):
        await on_text_state(update, context)
    else:
        await on_button_text(update, context)



# ═══════════════════════════════════════════════════════════════
# PUBLIC HEALTH ENDPOINT — Render Web Service / UptimeRobot
# ═══════════════════════════════════════════════════════════════

def start_health_server():
    """Expose a tiny HTTP health endpoint without blocking Telegram polling."""
    import os
    import threading
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    class HealthHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ("/", "/health", "/healthz"):
                self.send_response(404)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(b'{"status":"not_found"}')
                return

            body = b'{"status":"ok","service":"ff-tcp-bot"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):
            logger.info("Health endpoint: " + fmt, *args)

    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    thread = threading.Thread(target=server.serve_forever, name="health-http", daemon=True)
    thread.start()
    logger.info("Health endpoint listening on 0.0.0.0:%s", port)
    return server


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    print("═" * 60)
    print(f"  {BOT_NAME} {BOT_VERSION} — Starting...")
    print("═" * 60)
    print(f"  💰 Login Cost     : {LOGIN_COST} coins")
    print(f"  🎁 Referral Bonus : {REFERRAL_BONUS} coins")
    print(f"  ⏳ Session Time   : {SESSION_DURATION_HOURS} hours")
    print("═" * 60)

    async def post_init(application):
        # Run exactly one expiry checker for the lifetime of this process.
        application.bot_data["session_checker_task"] = asyncio.create_task(
            session_checker(application),
            name="session-expiry-checker",
        )

    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_button_or_state))

    # Start the HTTP health endpoint before Telegram polling so Render can
    # detect the Web Service port and UptimeRobot can request /health.
    health_server = start_health_server()
    print("✅ HASAN CR PREMIUM Bot is running...")
    try:
        app.run_polling(allowed_updates=Update.ALL_TYPES)
    finally:
        # Shut down the HTTP listener cleanly when the bot process exits.
        health_server.shutdown()
        health_server.server_close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Bot stopped.")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()