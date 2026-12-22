# ═══════════════════════════════════════════════════════════════
# main.py — SHIHAB TCP  |  TCP BOT (ACCESS TOKEN LOGIN)
# © 2026 SHIHAB — All rights reserved
# ═══════════════════════════════════════════════════════════════

import asyncio
import time
import sys
import os
import json
from cfonts import render

import core as login_engine
import random

# bot_core থেকে সব ফাংশন import করো
from bot_core import (
    TcPOnLine, TcPChaT,
    build_ob56_online_auth, create_auth_token_chat,
    bot_uid, region, ToKen
)

# বটের গ্লোবাল ভেরিয়েবল আপডেট করার জন্য
import bot_core


# ═══════════════════════════════════════════════════════════════
# BANNER
# ═══════════════════════════════════════════════════════════════

def print_banner():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(render("SHIHAB", font="block", colors=["#FF0000", "#FFFFFF"]))
    print("=" * 60)
    print("     ACCESS TOKEN LOGIN  |  SHIHAB-Tᴄᴩ BOT")
    print("=" * 60)
    print()


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

async def main():
    print_banner()

    # ─── ১. Access Token নাও ───
    print("🔑 Access Token দাও:")
    access_token = input("» ").strip()
    if not access_token:
        print("❌ Access Token খালি!")
        return

    # ─── ২. Region নাও ───
    print("\n🌍 Region (BD/IND/PK/ME) [default: BD]:")
    region_input = input("» ").strip().upper() or "BD"

    print(f"\n🔄 Access Token দিয়ে লগইন শুরু হচ্ছে... (Region={region_input})")

    # ─── ৩. Access Token → JWT + Login ───
    result = await login_engine.do_login_with_token(access_token, region_input)

    if not result:
        print("\n❌ লগইন ব্যর্থ হয়েছে!")
        print("   Token টা সঠিক/সক্রিয় কি না চেক করো।")
        return

    # ─── ৪. রেজাল্ট থেকে সব ভ্যালু ───
    uid = result["bot_uid"]
    token = result["token"]
    reg = result["region"]
    key = result["key"]
    iv = result["iv"]
    ts = result["timestamp"]
    oip = result["online_ip"]
    oport = result["online_port"]
    cip = result["chat_ip"]
    cport = result["chat_port"]
    name = result.get("account_name", "?")

    print(f"\n✅ লগইন সফল!")
    print(f"   👤 Name   : {name}")
    print(f"   🆔 UID    : {uid}")
    print(f"   🌍 Region : {reg}")
    print(f"   📡 Online : {oip}:{oport}")
    print(f"   💬 Chat   : {cip}:{cport}")

    # ─── ৫. bot_core-এর গ্লোবাল আপডেট ───
    bot_core.bot_uid = uid
    bot_core.region = reg
    bot_core.ToKen = token

    # ─── ৬. Auth Token বানাও ───
    print("\n⏳ Auth token তৈরি হচ্ছে...")
    online_auth, _ = build_ob56_online_auth(uid, token, ts, key, iv, reg)
    chat_auth = create_auth_token_chat(uid, token, ts, key, iv, reg)

    if not chat_auth:
        print("❌ Chat auth token তৈরি ব্যর্থ!")
        return

    print("✅ Auth token তৈরি হয়েছে!")

    # ─── ৭. TCP Connect ───
    print("\n⏳ Chat server connect হচ্ছে...")
    ready_event = asyncio.Event()

    asyncio.create_task(TcPChaT(
        cip, cport, chat_auth, key, iv, ready_event, reg
    ))

    try:
        await asyncio.wait_for(ready_event.wait(), timeout=15)
        print("✅ Chat server connect সফল!")
    except asyncio.TimeoutError:
        print("⚠️ Chat connect সময়মতো হয়নি")

    print("\n⏳ Online server connect হচ্ছে...")
    asyncio.create_task(TcPOnLine(oip, oport, key, iv, online_auth))

    await asyncio.sleep(2)

    print("\n" + "=" * 60)
    print("  ✅ বট Online! কমান্ড পাঠাও চ্যাটে।")
    print("=" * 60)
    print()

    # ─── ৮. চিরকাল চলবে ───
    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 বট বন্ধ করা হয়েছে।")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()