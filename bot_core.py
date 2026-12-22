# ═══════════════════════════════════════════════════════════════
# bot_core.py — HASAN CR PREMIUM BOT CORE
# Auto Squad/Team Invite Accept (ALL PLAYERS) + Full Commands
# © 2026 HASAN CR — All rights reserved
# ═══════════════════════════════════════════════════════════════

import asyncio
import time
import sys
import os
import json
import random
import math
import pickle
import aiohttp
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

from xC4 import *
from xP import JoinSq, OpenCh, MsqSq, ExitSq, PrOtO
from byte import Encrypt_ID, encrypt_api
from Pb2 import DEcwHisPErMsG_pb2, sQ_pb2

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

import core as login_engine


def get_random_color():
    return random.choice([
        "[FF0000]", "[00FF00]", "[0000FF]", "[FFFF00]",
        "[FF00FF]", "[00FFFF]", "[FF66CC]", "[FFD700]", "[FFFFFF]",
        "[FFA500]", "[800080]", "[00FF7F]", "[FF1493]",
        "[1E90FF]", "[ADFF2F]", "[DC143C]", "[4B0082]",
        "[7FFF00]", "[FF4500]", "[2E8B57]", "[00BFFF]",
        "[BA55D3]", "[FF69B4]", "[40E0D0]", "[7B68EE]",
        "[8B0000]", "[006400]", "[00008B]", "[2F4F4F]",
        "[191970]", "[800000]", "[008080]", "[ADD8E6]",
        "[90EE90]", "[FFB6C1]", "[E6E6FA]", "[FFFACD]",
        "[F0FFF0]", "[FFE4E1]", "[D8BFD8]", "[39FF14]",
        "[FE019A]", "[00F5FF]", "[BF00FF]", "[FF3131]",
        "[CCFF00]", "[FF10F0]", "[00FFEF]", "[C71585]",
        "[E0115F]", "[B57EDC]", "[FFBF00]", "[DE3163]",
        "[9FE2BF]", "[6495ED]", "[CCCCFF]", "[F4A460]",
        "[FA8072]", "[20B2AA]", "[87CEEB]", "[9370DB]",
        "[FF7F50]", "[6A5ACD]", "[3CB371]", "[A52A2A]",
        "[5F9EA0]", "[D2691E]", "[FF8C00]", "[9932CC]",
        "[8FBC8F]", "[E9967A]", "[00CED1]", "[9400D3]",
        "[FF00FF]", "[66CDAA]", "[000080]", "[BDB76B]",
        "[FFDEAD]", "[FAFAD2]", "[E0FFFF]", "[F5F5DC]",
        "[FF6347]", "[4682B4]", "[EE82EE]", "[9ACD32]",
        "[FFCC00]", "[FF3399]", "[33CCFF]", "[66FF66]",
        "[CC33FF]", "[FF6666]", "[00CC99]", "[3399FF]"
    ])


h1_color = get_random_color()
h2_color = get_random_color()
h3_color = get_random_color()
h4_color = get_random_color()


# ═══════════════════════════════════════════════════════════════
# GLOBALS
# ═══════════════════════════════════════════════════════════════

SPAM_TARGETS_FILE = "spam_targets.json"
online_writer = None
whisper_writer = None
spam_running = False
SPAM_INTERVAL = 0.5
bot_uid = None
ToKen = None
region = None

ADMIN_LIST = [
    ("7733108466", "male"),
    ("13424165613", "female"),
    ("", "male"),
]
ADMIN_UIDS = {u: g for u, g in ADMIN_LIST if u}
admin_uid = next(iter(ADMIN_UIDS), "7733108466")


def is_admin_uid(check_uid):
    return str(check_uid) in ADMIN_UIDS


def admin_honorific(check_uid):
    gender = ADMIN_UIDS.get(str(check_uid), "male")
    return "ম্যাডাম" if gender == "female" else "স্যার"


pending_ghost_future = None
ghost_team_id = None
ghost_squad_code = None

spm_tasks = {}
ban_task = None
ban_running = False
ban_targets = set()
evo_cycle_running = False
evo_cycle_task = None
freeze_running = False
freeze_task = None
fast_spam_running = False
fast_spam_task = None
custom_spam_running = False
custom_spam_task = None
msg_spam_running = False
msg_spam_task = None
mg_spam_task = None
reject_spam_running = False
reject_spam_task = None
emote_hijack = False
bot_enabled = True

BOT_UID_FOR_HI = None
BOT_PW_FOR_HI = None

BLOCK_EMOTE_UID = admin_uid
CACHE_FILE = "status_cache.pkl"
CACHE_TIMEOUT = 30

_clan_msg_key = None
_clan_msg_iv = None
_clan_msg_bot_uid = None
_clan_msg_clan_id = None
_clan_message_task = None

BADGE_VALUES = {"s1": 1048576, "s2": 32768, "s3": 2048, "s4": 64, "s5": 262144}
BADGE_REQUESTS = 5
PACKET_DELAY_ULTRA_FAST = 0.1

EVO_IDS = [
    909000063, 909000075, 909040010, 909000081, 909039011,
    909045001, 909038012, 909042008, 909051003, 909035012,
    909000098, 909033002, 909037011, 909049010, 909041005,
    909038010, 909033001, 909035007, 909000090, 909000085,
    909000068, 909056007, 909056011, 909056012, 909056013,
    909056014, 909056015
]


# ═══════════════════════════════════════════════════════════════
# EMOTE SYSTEMS
# ═══════════════════════════════════════════════════════════════

GENERAL_EMOTES_MAP = {}
EMOTE_MAP = {}
NAME_TO_EMOTE_ID = {}
EMOTE_MENU = {}

try:
    with open("emotes.json", "r", encoding="utf-8") as _f:
        _raw = json.load(_f)
    for _num, _info in _raw.items():
        _id = int(_info["id"])
        _name = str(_info.get("name", f"emote_{_num}"))
        GENERAL_EMOTES_MAP[str(_num)] = _id
        EMOTE_MAP[int(_num)] = _id
        EMOTE_MENU[str(_num)] = _name
        _n = _name.lower().strip()
        if _n and not _n.startswith("emote_") and _n not in NAME_TO_EMOTE_ID:
            NAME_TO_EMOTE_ID[_n] = _id
    print(f"✅ Loaded {len(GENERAL_EMOTES_MAP)} emotes from emotes.json")
    print(f"✅ Built {len(NAME_TO_EMOTE_ID)} name→emote mappings")
except Exception as _e:
    print(f"❌ emotes.json load error: {_e}")

try:
    with open("emote_menu.json", "r", encoding="utf-8") as _f:
        EMOTE_MENU = json.load(_f)
except Exception:
    EMOTE_MENU = {}

NAME_EMOTES = {
    "ak": 909000063, "scar": 909000068, "mp40": 909000075,
    "m1014": 909000081, "xm8": 909000085, "famas": 909000090,
    "ump": 909000098, "m1887": 909035007, "woodpecker": 909042008,
    "groza": 909041005, "m4a1": 909033001, "thompson": 909038010,
    "g18": 909038012, "parafal": 909045001, "p90": 909049010,
    "m60": 909051003, "fist": 909037011, "ring": 909050009,
    "heart": 909038004, "love": 909000010, "dance": 909000027,
    "hello": 909000001, "hi": 909000001, "money": 909000129,
    "lol": 909000002, "sad": 909038005, "angry": 909000014,
    "chicken": 909000006, "dab": 909000005, "selfie": 909000040,
    "shower": 909051004, "flower": 909051002, "petals": 909051013,
}
NUMBER_EMOTES = GENERAL_EMOTES_MAP


def get_menu_page(page=1, per_page=5):
    try:
        items = sorted(EMOTE_MENU.items(), key=lambda x: int(x[0]))
    except Exception:
        items = list(EMOTE_MENU.items())

    total_items = len(items)
    if total_items == 0:
        return "[B][C][FF0000]❌ Emote menu is empty."

    total_pages = max(1, math.ceil(total_items / per_page))
    try:
        page = int(page)
    except Exception:
        page = 1
    page = max(1, min(page, total_pages))

    start = (page - 1) * per_page
    end = start + per_page

    text = f"[B][C][FF0000]🎭 MENU {page}/{total_pages}\n"
    text += f"[C][FFFFFF]────────────────\n"

    for num, name in items[start:end]:
        text += f"[C][FFFFFF]{num} ⬩➤ [FFFF00]{name}\n"

    text += f"[C][FFFFFF]────────────────\n"
    nav = []
    if page > 1:
        nav.append(f"[00FF00]/menu {page-1} ◀")
    if page < total_pages:
        nav.append(f"[00FF00]/menu {page+1} ▶")
    if nav:
        text += f"[C]{'  '.join(nav)}\n"

    return text


# ═══════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════

def load_spam_targets():
    if os.path.exists(SPAM_TARGETS_FILE):
        with open(SPAM_TARGETS_FILE, "r") as f:
            return set(json.load(f))
    return set()


def save_spam_targets():
    with open(SPAM_TARGETS_FILE, "w") as f:
        json.dump(list(spam_targets), f)


spam_targets = load_spam_targets()


def get_random_avatar():
    avatar_list = [
        902050001, 902050002, 902050003, 902039016, 902050004,
        902047011, 902047010, 902049015, 902050006, 902049020
    ]
    return random.choice(avatar_list)


def get_random_sticker():
    sticker_packs = [
        ("1200000001", 1, 24),
        ("1200000004", 1, 15),
        ("1200000002", 1, 13),
    ]
    pack_id, start, end = random.choice(sticker_packs)
    sticker_no = random.randint(start, end)
    return f"[1={pack_id}-{sticker_no}]"


def xMsGFixinG(n):
    return '🗿'.join(str(n)[i:i + 3] for i in range(0, len(str(n)), 3))


def fix_num(number):
    fixed = ""
    count = 0
    num_str = str(number)
    for char in num_str:
        if char.isdigit():
            count += 1
        fixed += char
        if count == 3:
            fixed += "[c]"
            count = 0
    return fixed


def fixnum(num):
    num_str = str(num)
    return "[C]" + "[C]".join(num_str) + "[C]"


def dec_to_hex(decimal):
    hex_str = hex(decimal)[2:]
    return hex_str.upper() if len(hex_str) % 2 == 0 else '0' + hex_str.upper()


async def encrypt_packet(packet_hex, key, iv):
    cipher = AES.new(key, AES.MODE_CBC, iv)
    packet_bytes = bytes.fromhex(packet_hex)
    padded_packet = pad(packet_bytes, AES.block_size)
    return cipher.encrypt(padded_packet).hex()


async def nmnmmmmn(packet_hex, key, iv):
    return await encrypt_packet(packet_hex, key, iv)


# ═══════════════════════════════════════════════════════════════
# AUTH TOKEN BUILDERS
# ═══════════════════════════════════════════════════════════════

def _ob56_suffix(region):
    reg = str(region or 'BD').upper()
    return '19' if reg in ('ID', 'BD') else '14' if reg == 'IND' else '15'


def _to_bytes_key(v):
    if isinstance(v, str):
        try:
            return bytes.fromhex(v)
        except Exception:
            return v.encode()
    return v


def build_ob56_online_auth(account_uid, token, kts, key, iv, region='BD'):
    K, V = _to_bytes_key(key), _to_bytes_key(iv)
    enc_token = AES.new(K, AES.MODE_CBC, V).encrypt(pad(token.encode("utf-8"), 16))
    uid_hex = f"{int(account_uid):016x}"
    ts_hex = f"{int(kts):08x}"
    enc_len = f"{len(enc_token):08x}"
    pkt = bytes.fromhex(f"73{_ob56_suffix(region)}{uid_hex}{ts_hex}00000000{ts_hex}{enc_len}{enc_token.hex()}")
    return pkt, enc_token


def create_auth_token_chat(account_id, jwt_token, timestamp, key, iv, region='BD'):
    try:
        K, V = _to_bytes_key(key), _to_bytes_key(iv)
        ct = AES.new(K, AES.MODE_CBC, V).encrypt(pad(jwt_token.encode('utf-8'), AES.block_size))
        uid_hex = f"{int(account_id):016x}"
        ts_hex = f"{int(timestamp):08x}"
        len_hex = f"{len(ct):08x}"
        return f"92{_ob56_suffix(region)}{uid_hex}{ts_hex}{len_hex}{ct.hex()}"
    except Exception as e:
        print(f"[AUTH TOKEN ERROR] {e}")
        return None


async def _keepalive_loop(writer, reg, interval):
    ka = bytes.fromhex('02' + _ob56_suffix(reg))
    try:
        while True:
            if writer is None or writer.is_closing():
                return
            writer.write(ka)
            await writer.drain()
            await asyncio.sleep(interval)
    except asyncio.CancelledError:
        return
    except Exception:
        return


async def cHTypE(H):
    if not H:
        return 'Squid'
    elif H == 1:
        return 'CLan'
    elif H == 2:
        return 'PrivaTe'


async def DecodeWhisperMessage(hex_packet):
    packet = bytes.fromhex(hex_packet)
    proto = DEcwHisPErMsG_pb2.DecodeWhisper()
    proto.ParseFromString(packet)
    return proto


async def GeTSQDaTa(D):
    try:
        return D['5']['data']['1']['data'], D['5']['data']['17']['data'], D['5']['data']['31']['data']
    except KeyError:
        return None, None, None


async def get_colorful_message(message_text, message_number):
    color = "FF0000" if message_number % 2 else "FFFFFF"
    return f"[C][B][{color}]{message_text}"


# ═══════════════════════════════════════════════════════════════
# PACKET BUILDERS
# ═══════════════════════════════════════════════════════════════

async def NewClanChatPacket(message_text, key, iv, clan_id=3102281341):
    fields = {
        1: 16801068917, 2: 18, 4: 1,
        5: {
            1: 16801068917, 2: clan_id, 3: 1, 4: 'HASAN CR',
            5: 1785944381, 7: 6,
            9: {
                1: message_text, 4: 301, 8: '♧HASAN CR♧', 13: '',
                14: {1: 16801068917},
                18: {1: 16801068917, 3: 1, 4: ''}
            },
            10: 'ar', 13: {2: 1, 3: 1}, 14: '',
            16: int(time.time() * 1000)
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)


async def AuthClan(clan_id, clan_compiled_data, key, iv):
    if isinstance(clan_compiled_data, str):
        try:
            clan_compiled_data = clan_compiled_data.encode('latin-1', errors='surrogateescape')
        except Exception:
            clan_compiled_data = clan_compiled_data.encode('utf-8', errors='surrogateescape')
    fields = {1: 3, 2: {1: int(clan_id), 2: 1, 4: clan_compiled_data}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '1201', key, iv)


async def SEndMsG(H, message, Uid, chat_id, key, iv):
    TypE = await cHTypE(H)
    if TypE == 'Squid':
        return await xSEndMsgsQ(message, chat_id, key, iv, region or "BD")
    elif TypE == 'CLan':
        try:
            return await xSEndMsg(message, 1, chat_id, chat_id, key, iv)
        except Exception as e:
            print(f"Guild old packet error, fallback: {e}")
            return await NewClanChatPacket(message, key, iv, chat_id)
    elif TypE == 'PrivaTe':
        return await xSEndMsg(message, 2, Uid, Uid, key, iv)


async def SEndPacKeT(OnLinE, ChaT, TypE, PacKeT):
    if TypE == 'ChaT' and ChaT:
        whisper_writer.write(PacKeT); await whisper_writer.drain()
    elif TypE == 'OnLine':
        online_writer.write(PacKeT); await online_writer.drain()


async def safe_send_message(chat_type, message, uid, chat_id, key, iv, max_retries=3):
    for attempt in range(max_retries):
        try:
            packet = await SEndMsG(chat_type, message, uid, chat_id, key, iv)
            if packet:
                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', packet)
                return True
        except Exception as e:
            print(f"❌ Send fail (attempt {attempt+1}): {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(0.5)
    return False


# ═══════════════════════════════════════════════════════════════
# WELCOME
# ═══════════════════════════════════════════════════════════════

HELP_DELAY = 0.15
WELCOME_DELAY = 1
WELCOME_COOLDOWN = 1800

WELCOME_TEXT = (
    "[B][C][FFFF00]╔═══════════════╗\n"
    "[B][C][FFFF00]       [FFFFFF]HASAN CR Bot\n"
    "[B][C][FFFF00]       [FFFFFF]Welcome User\n"
    "[B][C][FFFF00]╚═══════════════╝\n"
    "\n"
    "[B][C][FFFFFF]Hello, Welcome to HASAN CR!\n"
    "\n"
    "[B][C][00FFFF]╭─── ✦ FEATURES ✦ ───╮\n"
    "[B][FFFFFF]  ⬩➤ AI System\n"
    "[B][FFFFFF]  ⬩➤ Fun Commands\n"
    "[B][FFFFFF]  ⬩➤ Tools System\n"
    "[B][FFFFFF]  ⬩➤ Download System\n"
    "[B][FFFFFF]  ⬩➤ Fast Response\n"
    "[B][C][00FFFF]╰───────────────╯\n"
    "\n"
    "[B][C][FFFFFF]Type [ffff00]/help [ffffff]to see all commands\n"
    "[B][C][FFFFFF]Type menu to open menu\n"
    "\n"
    "[B][C][00FF00]━━━━━━━━━━━━━━━━━\n"
    "[B][C][FFD700]     HASAN CR PREMIUM  \n"
    "[B][C][FFFFFF]     Fᴀꜱᴛ • Sᴇᴄᴜʀᴇ • Sᴍᴀʀᴛ\n"
    "[B][C][00FF00]━━━━━━━━━━━━━━━━━"
)
WELCOMED = {}


async def send_welcome(chat_code, key, iv, delay=None):
    now = time.time()
    last = WELCOMED.get(chat_code)
    if last and now - last < WELCOME_COOLDOWN:
        return
    WELCOMED[chat_code] = now
    await asyncio.sleep(WELCOME_DELAY if delay is None else delay)
    await safe_send_message(0, WELCOME_TEXT, None, chat_code, key, iv)


# ═══════════════════════════════════════════════════════════════
# ⭐ CLAN AUTO MESSAGE ⭐
# ═══════════════════════════════════════════════════════════════

async def clan_message_loop():
    global _clan_msg_key, _clan_msg_iv, _clan_msg_bot_uid, _clan_msg_clan_id
    try:
        await asyncio.sleep(5)
        if _clan_msg_clan_id and _clan_msg_clan_id > 0 and _clan_msg_key and _clan_msg_iv:
            clan_msg = """[B][C][FFFF00]╔═══════════════╗
[B][C][FFFF00]       [FFFFFF]HASAN CR PREMIUM
[B][C][FFFF00]       [FFFFFF]Wᴇʟᴄᴏᴍᴇ Uꜱᴇʀ
[B][C][FFFF00]╚═══════════════╝

[B][C][FFFFFF]Hello, Welcome to HASAN CR!

[B][C][00FFFF]╭─── ✦ FEATURES ✦ ───╮
[B][FFFFFF]  ⬩➤ Fun Commands
[B][FFFFFF]  ⬩➤ Tools System
[B][FFFFFF]  ⬩➤ Download System
[B][FFFFFF]  ⬩➤ Fast Response
[B][C][00FFFF]╰───────────────╯

[B][C][FFFFFF]Type [FFFF00]/help [FFFFFF]to see all commands
[B][C][FFFFFF]Type menu to open menu

[B][C][00FF00]━━━━━━━━━━━━━━━━━
[B][C][FFD700]      HASAN CR PREMIUM
[B][C][FFFFFF]      Fᴀꜱᴛ • Sᴇᴄᴜʀᴇ • Sᴍᴀʀᴛ
[B][C][00FF00]━━━━━━━━━━━━━━━━━"""
            await safe_send_message(1, clan_msg, _clan_msg_bot_uid, _clan_msg_clan_id, _clan_msg_key, _clan_msg_iv)
            print(f"[CLAN] Startup message sent to clan {_clan_msg_clan_id}")

        while True:
            await asyncio.sleep(18000)
            if _clan_msg_clan_id and _clan_msg_clan_id > 0 and _clan_msg_key and _clan_msg_iv:
                clan_msg = """[B][C][FFFF00]╔═══════════════╗
[B][C][FFFF00]       [FFFFFF]HASAN CR PREMIUM
[B][C][FFFF00]       [FFFFFF]Wᴇʟᴄᴏᴍᴇ Uꜱᴇʀ
[B][C][FFFF00]╚═══════════════╝

[B][C][FFFFFF]Hello, Welcome to HASAN CR!

[B][C][00FFFF]╭─── ✦ FEATURES ✦ ───╮
[B][FFFFFF]  ⬩➤ Fun Commands
[B][FFFFFF]  ⬩➤ Tools System
[B][FFFFFF]  ⬩➤ Download System
[B][FFFFFF]  ⬩➤ Fast Response
[B][C][00FFFF]╰───────────────╯

[B][C][FFFFFF]Type [FFFF00]/help [FFFFFF]to see all commands
[B][C][FFFFFF]Type menu to open menu

[B][C][00FF00]━━━━━━━━━━━━━━━━━
[B][C][FFD700]      HASAN CR PREMIUM
[B][C][FFFFFF]      Fᴀꜱᴛ • Sᴇᴄᴜʀᴇ • Sᴍᴀʀᴛ
[B][C][00FF00]━━━━━━━━━━━━━━━━━"""
                await safe_send_message(1, clan_msg, _clan_msg_bot_uid, _clan_msg_clan_id, _clan_msg_key, _clan_msg_iv)
                print(f"[CLAN] 5-hour message sent to clan {_clan_msg_clan_id}")
    except asyncio.CancelledError:
        print("[CLAN] Message loop cancelled")
    except Exception as e:
        print(f"[CLAN] Message loop error: {e}")


# ═══════════════════════════════════════════════════════════════
# BANNER FUNCTIONS
# ═══════════════════════════════════════════════════════════════

async def base_to_hex(number):
    hex_str = hex(number)[2:]
    if len(hex_str) % 2 != 0:
        hex_str = '0' + hex_str
    return hex_str.upper()


async def DEVIL(client_id, key, iv):
    banner_text = f"""   
.
.
.
[B][C][00FF00]★  H A S A N  C R ★
[00FF00]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][FF9900]W E L C O M E   T O
[B][C][E75480]H A S A N  C R ' S  G U I L D
[81DACA]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][00FF00]H A V E   A   N I C E   D A Y
[CCFFCC]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][81DACA]P O W E R E D   B Y   H A S A N  C R
[FFFF00]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][00FF00]S T A Y   A N D   H A V E   F U N
[B][C][81DACA]W I T H   T H E   G U I L D
        """
    fields = {1: 5, 2: {1: int(client_id), 2: 1, 3: int(client_id), 4: banner_text}}
    packet = await CrEaTe_ProTo(fields)
    packet_hex = packet.hex()
    encrypted_packet = await EnC_PacKeT(packet_hex, key, iv)
    header_length = len(encrypted_packet) // 2
    header_length_final = await DecodE_HeX(header_length)
    if len(header_length_final) == 2:
        final_packet = "0515000000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 3:
        final_packet = "051500000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 4:
        final_packet = "05150000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 5:
        final_packet = "0515000" + header_length_final + encrypted_packet
    else:
        final_packet = "0515000000" + header_length_final + encrypted_packet
    return bytes.fromhex(final_packet)


async def DEVIL1(client_id, key, iv):
    gay_text = f"""   
.
.
.
[B][C][00FF00]★  H A S A N  C R ★
[00FF00]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][FF9900]W E L C O M E   T O
[B][C][E75480]H A S A N  C R ' S  G U I L D
[81DACA]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][00FF00]H A V E   A   N I C E   D A Y
[CCFFCC]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][81DACA]P O W E R E D   B Y   H A S A N  C R
[FFFF00]━━━━━━━━━━━━━━━━━━━━━━━━━━
[B][C][00FF00]S T A Y   A N D   H A V E   F U N
[B][C][81DACA]W I T H   T H E   G U I L D
        """
    fields = {1: int(client_id), 2: 5, 4: 50, 5: {1: int(client_id), 2: gay_text}}
    packet = await CrEaTe_ProTo(fields)
    packet_hex = packet.hex()
    encrypted_packet = await EnC_PacKeT(packet_hex, key, iv)
    header_length = len(encrypted_packet) // 2
    header_length_final = await DecodE_HeX(header_length)
    if len(header_length_final) == 2:
        final_packet = "0515000000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 3:
        final_packet = "051500000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 4:
        final_packet = "05150000" + header_length_final + encrypted_packet
    elif len(header_length_final) == 5:
        final_packet = "0515000" + header_length_final + encrypted_packet
    else:
        final_packet = "0515000000" + header_length_final + encrypted_packet
    return bytes.fromhex(final_packet)


# ═══════════════════════════════════════════════════════════════
# BADGE COMMAND FUNCTIONS
# ═══════════════════════════════════════════════════════════════

async def request_join_with_badge(target_uid, badge_value, key, iv, region):
    fields = {
        1: 33,
        2: {
            1: int(target_uid), 2: region.upper(), 3: 1, 4: 1,
            5: bytes([1, 7, 9, 10, 11, 18, 25, 26, 32]),
            6: "iG:[C][B][FF0000] HASAN CR",
            7: 330, 8: 1000, 10: region.upper(),
            11: bytes([49, 97, 99, 52, 98, 56, 48, 101, 99, 102, 48, 52, 55, 56, 97, 52, 52, 50, 48, 51, 98, 102, 56, 102, 97, 99, 54, 49, 50, 48, 102, 53]),
            12: 1, 13: int(target_uid),
            14: {1: 2203434355, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"},
            16: 1, 17: 1, 18: 312, 19: 46,
            23: bytes([16, 1, 24, 1]),
            24: int(get_random_avatar()), 26: "", 28: "",
            31: {1: 1, 2: int(badge_value)},
            32: int(badge_value),
            34: {1: int(target_uid), 2: 8, 3: bytes([15, 6, 21, 8, 10, 11, 19, 12, 17, 4, 14, 20, 7, 2, 1, 5, 16, 3, 13, 18])}
        },
        10: "en", 13: {2: 1, 3: 1}
    }
    packet = (await CrEaTe_ProTo(fields)).hex()
    if region.lower() == "ind":
        packet_type = '0514'
    elif region.lower() == "bd":
        packet_type = "0519"
    else:
        packet_type = "0515"
    return await GeneRaTePk(packet, packet_type, key, iv)


async def handle_badge_command(cmd, inPuTMsG, uid, chat_id, key, iv, region, chat_type):
    parts = inPuTMsG.strip().split()
    if len(parts) < 2:
        error_msg = f"[B][C][FF0000]❌ Usage: /{cmd} (uid)\nExample: /{cmd} 123456789\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)
        return
    target_uid = parts[1]
    badge_value = BADGE_VALUES.get(cmd, 1048576)
    if not target_uid.isdigit():
        error_msg = f"[B][C][FF0000]❌ Please write a valid player ID!\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)
        return
    total_requests = BADGE_REQUESTS
    packet_delay = PACKET_DELAY_ULTRA_FAST
    badge_names = {
        's1': 'Craftland Badge 🏆', 's2': 'New V-Badge 🔥',
        's3': 'Moderator Badge 👮', 's4': 'Small V-Badge ⚡',
        's5': 'Pro Badge 💎'
    }
    badge_name = badge_names.get(cmd, 'Unknown Badge')
    initial_msg = f"[B][C][1E90FF]🌀 {badge_name}\n🎯 Target: {target_uid}\n📦 Requests: {total_requests}\n⚡ Speed: {packet_delay}s\n"
    await safe_send_message(chat_type, initial_msg, uid, chat_id, key, iv)
    try:
        leave_packet = await ExiT(None, key, iv)
        await SEndPacKeT(whisper_writer, online_writer, 'OnLine', leave_packet)
        await asyncio.sleep(0.3)
        join_packet = await request_join_with_badge(target_uid, badge_value, key, iv, region)
        for i in range(total_requests):
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_packet)
            await asyncio.sleep(packet_delay)
        success_msg = f"[B][C][00FF00]✅ {badge_name} COMPLETE!\n🎯 Target: {target_uid}\n📦 Sent: {total_requests} requests\n⚡ Speed: {packet_delay}s\n"
        await safe_send_message(chat_type, success_msg, uid, chat_id, key, iv)
    except Exception as e:
        error_msg = f"[B][C][FF0000]❌ Error in /{cmd}: {str(e)}\n"
        await safe_send_message(chat_type, error_msg, uid, chat_id, key, iv)


async def Room_Spam(Uid, Rm, Nm, K, V):
    badge_sequence = [1048576, 32768, 2048, 64, 262144]
    badge_index = 0
    for i in range(3000):
        try:
            current_badge_value = badge_sequence[badge_index % 5]
            fields = {
                1: 78,
                2: {
                    1: int(Rm), 2: "iG:[C][B][FF0000] HASAN CR", 3: {2: 1, 3: 1},
                    4: 330, 5: 6000, 6: 201,
                    10: int(get_random_avatar()), 11: int(Uid), 12: 1,
                    15: {1: 1, 2: current_badge_value}, 16: current_badge_value,
                    18: {1: 11481904755, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"},
                    31: {1: 1, 2: current_badge_value}, 32: current_badge_value,
                    34: {1: int(Uid), 2: 8, 3: bytes([15, 6, 21, 8, 10, 11, 19, 12, 17, 4, 14, 20, 7, 2, 1, 5, 16, 3, 13, 18])}
                }
            }
            spam_packet = await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0e15', K, V)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', spam_packet)
            badge_index += 1
            await asyncio.sleep(PACKET_DELAY_ULTRA_FAST)
        except Exception:
            await asyncio.sleep(0.1)
    return True


# ═══════════════════════════════════════════════════════════════
# FULL PACKET BUILDERS
# ═══════════════════════════════════════════════════════════════

async def JoinSq_original(code, K, V):
    skinz = {
        1: 4,
        2: {
            4: "\u0001\u0007\t\n\u000b\u0012\u0019 '",
            5: str(code), 6: 6, 8: 1,
            9: {
                1: "08FFF3BE903F27DF0203110111110000006B0003006800169194106F13CF106E4676251411010404dfe9e8b5ca3ca4f96a3119c00000004f03060301cacfa16d",
                2: 130,
                3: "tY_S\u0013\b\u0001M\u0002\u0000T\u0000\u0005\u000e\b\t\u0002\u0000\u0003U\u0003\u0001V\u000fR\u000e\tRQ\u0002\u0004\u0005US\u0003XS\u0005\u0001\u0002\u0011\u0001\u0002JuTAEN\u001e\u0002\u001c\u0002\u001f\u0013\b\u0003M\u001cDbz_Q@}p_QOgsC\u001dYVI\u0004UAAj_ga\u0004\u0012\u0000K\u001d\u0007_t\u0019b\bCx\u0002UeGat\u001fTTCBLER`\u0006\u0001\r\f\u0012\u0006\u0005N^^\u0002acH~r\u0004_\u0003RO|\u000bcd_@~`Rnqrgh\n\u0015\nL\\Nh\u0000~G\u000et\u0000eb]VQ\u0006t^F[ZIGxCdZD\u000b\u0011\u0002OA~LP@\u000fcSDyATQApaT^{|wa]\\\u0001E\u000f\u0013\nJfxve}\u0004J\u0003c{YL\u0007^^yDYQf\bhe\u0005_wg\r\u0010\u0007\bEHpX@||\u0002Z\\uTGyA\u0001JP\u0005t~VkTE\u0000J\\\u000b\u0013\nMr\u0018zTzK}qE]vnvwROuheYvwduvQ\r\u001a\u0005M\u0006z\u001dfXfzvHFc~dXUz}O\u001aB\u0005t\u0002i\u001co_\u0004\u0012\u0003\u0007J\u0006b\u0003\u000eqlfvbEstgu~wB\u0001v@`yI\u0002ZPx\f\u0014\u0003NR\u0002yBZvuD_cd\u0004q]lH]\u0007bD}pCe\t\u0004t\n",
                4: "w^_R", 6: 11, 7: "\u0014\u0004aqrg\u0015\u0013", 8: "1.132.1", 9: 3, 10: 2,
                11: "\u0003bbSQ6wxegh9qAdV2KyoVleA17yPmYF+yTnOrl+JMknmppeUBe5ZsiHueP2mZZ4KOs6b2Ail1S9z3qIeU9hGFZ2M6PP39/zjIc/RFVPAkgDagySswMVmYaPhkzU5IqNPow2843fyQUz9xI10NdMhl1WiI4Y6wCXBotiUS9wSgujQ4j0fWXUyklCxBWo8r27hyoGSVrPdTPXFMnJJpPRRFFmWqc3fWvMg+BNfxSRJOZRSrkzG0nNvSIJ4uZB2pqAlHIPEYx7bI6zsgwUVDiLZJKTUTyuCGbOd1DegDUFfazFesTG1LJknT5WhgzCsrBIy+f2l+LeJe5DW7wEwNaHambM7ECXcJcLIhB9kJJsW0tFvXkk3HSdcQ8N1K6wjSKWhpkW0kV8Zrjj0jkhS/7AZ6T9GJRIA827YDtTorBvbx1UkXjYrqYI1nSa2GaMexGnqlurc5DE3v1R+mUBI9GqmjEPgTSYVBxyeCdQMHaMXGtspAhvkiO84ToU87sP45pylDEfFOVoc/rcmdzWeqlYPsv6txKRtIHcb0cO+MoVShoU8ZUVRDF3znbqzVrscPIfplBaa79lwvQqzRubLl9XY="
            },
            11: {1: "IDC4", 2: 281, 3: "ME"},
            13: "fr", 16: "7OR\u0019", 20: "\b\u0015", 27: "\bH\u0010\u0003"
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(skinz)).hex(), '0515', K, V)


async def SKANHAIYAAccepted(uid, code, K, V, region):
    fields = {
        1: 4,
        2: {
            1: int(uid), 3: int(uid),
            4: "rYUW\u0017\t\u0007NR\u000f\u0005\u0004\\W\u0002\u000fV\u0004TPQ\u0003\u000f\u0005\u0004]\u0005\u000b\u0000\u0002W\u0005\r\nVY\u0004\u0007\u0007\u0007\u0017\u0001\bNQ\fS\u0005\u000e\u0006\f\u0005\rT\u0002\r\u0000TS\u0007U\u0004X\u0006RY\u0005\u0003\u0003SW\u0000\u000eQ\u0000^\u0014\u0003\u0004JXS\u000f\u0000g{gqfePblEZJp{_xU\bmQW\f\u0007\u000f\u0015\u0007H\\U^CHXh@Ax`\u000f~\rPN~Nz\\\u001fr_ckPU\u000b\u0015\u0005\u0003Ekfp\u007fcY\u0001nWV\u0002\u0005azE~N\u0007HTg\u0007w}@\u0002{\t\u0013\u0001NeNP]DUf|]ugINs{\u0001\\rAgB_\u0004fA]\u0004\r\u001a\u0000HpOv\\\u0005|gS\u0019\\A\u007fWW\u0003\u007fTqFGi\u0004Qr\u0019dW\u0004\u0011\rD\u0002yeZ]A\u0016a\u0007Ungeg\u0007E\\P\u001b\u000b\u0004\u0005dd\ff\r\u000f\u0017\t\u000fNRyZd\u0012tZ\fe\u0007AGv\u007fw]{P\u001c\u007f\u000ff\u0005ZJK\u0004\u0005\u0014\u0001Jgq\u001frymsB\u0001\u000fd`\u001bj~[}\u0004SDZ|IxKB\u0000\n\u0011\u0002J^`tjYN\u0007WQdE[PQ\u0002_{VP`S\t\u007f\u001dP\n\u000f\u000f\u0015\u0004\u0004L{V\u0003@yP[rgJ{Hpk\u0001\u000bw\u0001Agt_\u0003HxPc\u000b\u0017\u0005E`y\ngWoy\u0006S{A\u001b``Y\u0002Xzw}dDWOKsg\t\u0013\u000eNf\u000e\\`\u0005AwJc\u0003BM\u0001^\u0000R\u0002Qoh]tbS~`G\r\u001a\u0004HibAQ\u000f^XNt~kDUWaeaNqcLQ]Py[G\u0004",
            8: 1,
            9: {
                1: "08FBA33CFF105FDD02030A01111100000003000100020000B687046B0D6D2083467625141101030175a63c900e748c3f6a311e04000000ff00040202cacfa16d",
                2: 197,
                3: "735154531406054a035305025a0e50560f5100040250020f5e0401520653000303505e0d520302501500064d705548424e1f051a001e12040a441d45677f5a56477574565e4f6274451d585849005a4f456d5b64670c1400496d017842740c670100040069536e72586c02016e657e566b524403081500044d0d515b637f757c19095c7c510b00417f565e5e066f5b584d6e02400a160e4d58496d0177400e750763605c575d0f7d5f475e5f4c407f4b60534b0b140549751e66407a4860726e44400e6103557e515c646f43577106077b60051b0f4b4e474e58457e4f615c01406000051e0361516e7b67614e040102540c1609004a0e40730f62517f446a135179507e706850547f7e7a67795553597c0a1206445b456640046265725c4d505d446d50737b7c42035970486370645e0b12034d506f5c7a1c554f574b0e765a0f0a7364505203477569456c6c420f0a1604014b647149136c186f795f5d78755e550e7842545e53747b08705f7f5d0a14004a08666b5a5b5f00045c7f5e584d72584262705f56055c61475564790515004b76514178587f52797a0f077a070953507d7f4d784f794f667b4256081b0e4a75627d4778417a06717574747c4c78557b4b7a0a697f0e714573600a",
                4: "{Y_R", 6: 13, 7: "1c6f017306741513", 8: "2.126.22", 9: 2, 10: 1,
                11: "036262535136784d584e38742b416456324b796f566c6537392f763672324d4773683377706379634f6b6b6f7447397934523930517432797246474c464c624c777a7747344d4d5257623146756d2b6556777a62597736743973492b787059612f55596e43465a59485235713348705830306c485a6f3632565145574e7145705866414c38734a754646575247386d376f5444566a4c484c576e714c52576f4e653236437a734c346a4144482b71694b55384d71476c5936546669544863716c487a345568463869396a365233366d49774b71746c36714f797568513854367945714b69742f45466d2b3636634b787649304f384d6c41385166454b6253467366477a2f30684e6a543873305369722f3962635a2f4679376c752f61632f366765704d415734566b442b36374f535756473665377a775a79312b797a42334b70632b7571782b577437414d39727761644439575765704570567849526d66654f5847627775787a68574b5664344c49586f415a364b387063647450627953575857455135706a542b653669365a2f6177444a3179356f774d5a534f64487262392b7877424a4d444f7848565a7a483372547a30314a316738517675466b656c3042433746473630683456427041494457487956684e794b4f5145507139467a4a6272686b316146306768766578512f6a2f484767426a5268675134645243372b477a5a687a2b77505967376454746f2b494d56363774642b54435653314234346b4148395a6d415872763758615941626477644e664f533170484875736b7336346f72463452534d3772656345417661484e61484854314c5545686e786a5a616d4d4f303d"
            },
            10: str(code),
            11: {1: "IDC3", 2: 84, 3: "BD"},
            13: "en", 16: "374f5219",
            20: {1: 21}, 23: "a_1477547277882450725", 27: {1: 2, 2: 8}
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', K, V)


async def accept_squad_invite(group_id, joiner_account_id, invitee_type, key, iv, region="bd"):
    fields = {1: 38, 2: {1: int(group_id), 2: int(joiner_account_id), 8: int(invitee_type)}}
    pkt_type = '0514' if region.lower() == "ind" else ('0519' if region.lower() == "bd" else '0515')
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), pkt_type, key, iv)


async def leave_channel_req(channel_id, channel_type, key, iv):
    fields = {1: 4, 2: {1: int(channel_id), 2: int(channel_type), 3: "en"}}
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '1215', key, iv)


async def SPamSqForSpm(Uid, K, V):
    same_value = random.choice([4096, 16384, 8192])
    fields = {
        1: 33,
        2: {
            1: int(Uid), 2: "ME", 3: 1, 4: 1,
            5: bytes([1, 7, 9, 10, 11, 18, 25, 26, 32]),
            6: "TT:[C][B][FF0000] HASAN CR",
            7: 330, 8: 1000, 10: "ME",
            11: bytes([49, 97, 99, 52, 98, 56, 48, 101, 99, 102, 48, 52, 55, 56, 97, 52, 52, 50, 48, 51, 98, 102, 56, 102, 97, 99, 54, 49, 50, 48, 102, 53]),
            12: 1, 13: int(Uid),
            14: {1: 2203434355, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0013\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"},
            16: 1, 17: 1, 18: 312, 19: 46,
            23: bytes([16, 1, 24, 1]),
            24: await xBunnEr(), 26: "", 28: "",
            31: {1: 1, 2: same_value}, 32: same_value,
            34: {1: int(Uid), 2: 8, 3: bytes([15, 6, 21, 8, 10, 11, 19, 12, 17, 4, 14, 20, 7, 2, 1, 5, 16, 3, 13, 18])}
        },
        10: "en", 13: {2: 1, 3: 1}
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', K, V)


async def GhostPakcet(player_id, nm, secret_code, key, iv):
    fields = {
        1: 61,
        2: {
            1: int(player_id),
            2: {1: int(player_id), 2: 1159, 3: f"[b][c]{get_random_color()}{nm}", 5: 12, 6: 999, 7: 1, 8: {2: 1, 3: 1}, 9: 3},
            3: secret_code
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)


async def xSKINZxLag(K, I):
    return await GeneRaTePk((await CrEaTe_ProTo({1: 15, 2: {1: 804266360, 2: 1}})).hex(), '0515', K, I)


async def xBaNchaTxSkInZ(uidd, K, V):
    return await GeneRaTePk((await CrEaTe_ProTo({1: 3, 2: {1: int(uidd), 3: "fr", 4: "1750728024661459697_3qind8eeqs"}})).hex(), '1215', K, V)


async def create_lw5_packet1(key, iv):
    fields = {
        1: 1,
        2: {
            2: "0b", 3: 43, 4: 1, 5: "en",
            8: {1: "IDC3", 2: 109, 3: "BD"},
            9: 1, 10: "01090a0b12192027", 11: 1, 13: 1,
            14: {
                1: "08FBA33CFF11B915020FEB099999000002BF000C02B3024798E574700E9B7471467625142200004375a63c900e748c3f6a311e04000000ff42002b09cacfa16d",
                2: 1023,
                3: "715c5f561b06054a03530500570555590f5100040250000255010e520653000303525306570c02501500064d72584347411f051a001e1206074f184a677f5a564775765b554a6d74451d58584902574440625b64670c14004b600a7d4d740c670100040264586b7d586c02016e657c5b60574b03081500044d60795258726206047f04600f405b18710347746242085f055442530a160e4d58496f0c7c4501750763605c575f02765a485e5f4c407f4b625e400e1b054973535b40655e5151566e6507797e6b47727a1c6e455762637d650708100a447e704c1e530200437a604b66065d595f58444c5a06095a6c44677a0c14040b4f705b7d75624374067840416d60067353017f5972506356014354680a12044950406940046265725c4f5d56416250737b7c42035b7d43667f645e0b12034d5262577f13554f574b0e76580201766b50520347756947616747000a1604014b6473441869176f795f5d78755c58057d4d545e53747b08725274580514004a08666b585654050b5c7f5e584d725a4f69755056055c61475566740e100f4b76514178587d5f727f00077a070953507f72467d40794f667b42560a16054f7a627d4778417a047c7e717b7c4c78557b4b7807627a01714573600a",
                4: "{Y_R", 6: 13, 7: "136601706b6f54001513", 8: "2.126.20", 9: 2, 10: 1,
                11: "0362625351367a6e2f56386835416456324b796f566c576a3265735033734558335070623443526c656c47355732327673496e477a425a49677375684a664336766942532f4277526d3632374a624a724c562b586b664c516c6749424634615664544e34473869494c456e4c7643347754354670754e66444b7746367765466d675a2b2b36704d57694549677343415756457144554a454d737271515a306b544266635a45334959485661774d5332622b4f6b5a477a755171576e3645624c6a3932646c31307754614d55714e355556796742506f454572376651673249754332545a773333796c71493838627562512f6e425072353577785436617955544d63624d2b756d4542345a736c5165504d58725365737864622f30577967786849384a352f73484f685730494a49643450534b6d6a41734b315251495257634c35646355554b457a6d33334475735877384a5267483364412b66414b336433726a4241317954327451326c2f73584c6d4b4b6456707062624b4f3272694c384947382b634a3863506533314241456d517876744f495631323658394c4b35414c6a38533631526d6159617077676e4579724a5a7a624d4c596c3542554b6d7934473546334c6152454c4e6d726a684f557065462f39686f64356c526378623250777244566d455665715355764a456548644e375279344c707035563466392f6f6d3837426b5a6c6159364c5439396b5579554266434c5538647a4a2b43655a35784a44585064654a51686e46496945506e7a506d32334b637a2b512b384a51307a522b5a5a41762b694873454748516a536e61467862356a517a526c374f5a793241385731437263513d"
            },
            19: 329, 21: "374f5219", 24: {1: 21}, 27: "a_1477547277882450725"
        }
    }
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)


async def create_lw5_packet2(key, iv):
    return await GeneRaTePk(
        (await CrEaTe_ProTo({1: 17, 2: {1: 17165783357, 2: 1, 3: 4, 4: 6100, 5: b'\x1a', 8: 5, 13: 329}})).hex(),
        '0515', key, iv
    )


async def send_sticker_packet(target_uid, chat_id, key, iv, nickname="HASAN CR"):
    try:
        sticker_value = get_random_sticker()
        fields = {
            1: 1,
            2: {
                1: int(target_uid), 2: int(chat_id),
                5: int(time.time()),
                8: f'{{"StickerStr" : "{sticker_value}", "type":"Sticker"}}',
                9: {
                    1: f"[C][B][FF0000]{nickname}", 2: get_random_avatar(), 4: 330, 5: 827001007,
                    8: "HASAN CR TEAM", 10: 1, 11: 66, 12: 66, 13: {1: 2},
                    14: {1: 1158053040, 2: 8, 3: b"\x10\x15\x08\x0a\x0b\x15\x0c\x0f\x11\x04\x07\x02\x03\x0d\x0e\x12\x01\x05\x06"}
                },
                10: "en", 13: {2: 2, 3: 1}, 14: {}
            }
        }
        packet_hex = (await CrEaTe_ProTo(fields)).hex()
        encrypted = await encrypt_packet(packet_hex, key, iv)
        pl = len(encrypted) // 2
        hl = f"{pl:04x}"
        prefix = "121500" + ("0" * (6 - len(hl)))
        return bytes.fromhex(prefix + hl + encrypted)
    except Exception as e:
        print(f"❌ Sticker error: {e}")
        return None


async def animation_packet(animation_id, key, iv):
    fields = {1: 88, 2: {1: {1: int(animation_id)}}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    pl = len(encrypted) // 2
    hl = format(pl, 'x')
    final = "051500" + "0" * (6 - len(hl)) + hl + encrypted
    return bytes.fromhex(final)


async def Look_Changer(bundle_id, key, iv, look_type=1, region="bd"):
    fields = {1: 88, 2: {1: {1: bundle_id, 2: look_type}, 2: 2}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if region.lower() == "ind":
        pt = "0514"
    elif region.lower() == "bd":
        pt = "0519"
    else:
        pt = "0515"
    if len(hl) == 2:
        h = f"{pt}000000"
    elif len(hl) == 3:
        h = f"{pt}00000"
    elif len(hl) == 4:
        h = f"{pt}0000"
    elif len(hl) == 5:
        h = f"{pt}000"
    else:
        h = f"{pt}000000"
    return bytes.fromhex(h + hl + encrypted)


async def banecipher(target_uid, key, iv):
    banner_text = ".\n.\n.\n[b][FF0000]HASAN CR[FFFFFF] ⚡\n.\n.\n."
    fields = {1: 5, 2: {1: int(target_uid), 2: 1, 3: int(target_uid), 4: banner_text}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if len(hl) == 2:
        f = "0515000000"
    elif len(hl) == 3:
        f = "051500000"
    elif len(hl) == 4:
        f = "05150000"
    elif len(hl) == 5:
        f = "0515000"
    else:
        f = "0515000000"
    return bytes.fromhex(f + hl + encrypted)


async def banecipher1(target_uid, key, iv):
    gay_text = ".\n.\n.\n[b][FF0000]HASAN CR ⚡[FFFFFF]\n.\n.\n."
    fields = {1: int(target_uid), 2: 5, 4: 50, 5: {1: int(target_uid), 2: gay_text}}
    packet_hex = (await CrEaTe_ProTo(fields)).hex()
    encrypted = await encrypt_packet(packet_hex, key, iv)
    hl = await DecodE_HeX(len(encrypted) // 2)
    if len(hl) == 2:
        f = "0515000000"
    elif len(hl) == 3:
        f = "051500000"
    elif len(hl) == 4:
        f = "05150000"
    elif len(hl) == 5:
        f = "0515000"
    else:
        f = "0515000000"
    return bytes.fromhex(f + hl + encrypted)


async def convert_kyro_to_your_system(target_uid, chat_id, key, iv, nickname="HASAN CR", title_id=None):
    try:
        if title_id is None:
            available_titles = [905090075, 904990072, 904990069, 905190079, 904090014, 904090015,
                                904090024, 904090025, 904090026, 904090027, 904990070, 904990071]
            title_id = random.choice(available_titles)
        fields = {
            1: 1,
            2: {
                1: int(target_uid), 2: int(chat_id),
                5: int(time.time()),
                8: f'{{"TitleID":{title_id},"type":"Title"}}',
                9: {
                    1: f"[C][B][FF0000]{nickname}", 2: get_random_avatar(), 4: 330, 5: 827001007,
                    8: "HASAN CR TEAM", 10: 1, 11: 1, 13: {1: 2},
                    14: {1: 1158053040, 2: 8, 3: b"\x10\x15\x08\x0a\x0b\x15\x0c\x0f\x11\x04\x07\x02\x03\x0d\x0e\x12\x01\x05\x06"}
                },
                10: "en", 13: {2: 2, 3: 1}, 14: {}
            }
        }
        packet_hex = (await CrEaTe_ProTo(fields)).hex()
        encrypted = await encrypt_packet(packet_hex, key, iv)
        pl = len(encrypted) // 2
        hl = f"{pl:04x}"
        prefix = "121500" + ("0" * (6 - len(hl)))
        return bytes.fromhex(prefix + hl + encrypted)
    except Exception as e:
        print(f"❌ Title error: {e}")
        return None


# ═══════════════════════════════════════════════════════════════
# LOOPS
# ═══════════════════════════════════════════════════════════════

async def spm_loop(uid, key, iv, interval=0.5):
    while True:
        try:
            if online_writer is not None:
                packet = await SPamSqForSpm(uid, key, iv)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', packet)
            else:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            break
        except Exception as e:
            print(f"spm_loop error for {uid}: {e}")
        await asyncio.sleep(interval)


async def ban_loop(key, iv, interval=0.5):
    global ban_running, ban_targets
    ban_running = True
    while ban_running:
        if online_writer is not None and ban_targets:
            for uid in list(ban_targets):
                try:
                    ban_pkt = await xBaNchaTxSkInZ(uid, key, iv)
                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', ban_pkt)
                except Exception as e:
                    print(f"Ban error: {e}")
        await asyncio.sleep(interval)


async def evo_gun_cycle(uids, evo_ids_list, key, iv, region):
    global evo_cycle_running
    cc = 0
    while evo_cycle_running:
        cc += 1
        for emote_id in evo_ids_list:
            if not evo_cycle_running:
                break
            for uid_str in uids:
                try:
                    H = await Emote_k(int(uid_str), int(emote_id), key, iv, region)
                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
                except Exception as e:
                    print(f"Emote error: {e}")
            if evo_cycle_running:
                for i in range(5):
                    if not evo_cycle_running:
                        break
                    await asyncio.sleep(1)
        if evo_cycle_running:
            await asyncio.sleep(2)


async def fast_emote_spam(uids, emote_id, key, iv, region):
    global fast_spam_running
    count = 0
    while fast_spam_running and count < 25:
        for uid in uids:
            try:
                H = await Emote_k(int(uid), int(emote_id), key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            except Exception:
                pass
        count += 1
        await asyncio.sleep(0.1)


async def custom_emote_spam(uid, emote_id, times, key, iv, region):
    global custom_spam_running
    count = 0
    while custom_spam_running and count < times:
        try:
            H = await Emote_k(int(uid), int(emote_id), key, iv, region)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', H)
            count += 1
            await asyncio.sleep(0.1)
        except Exception:
            break


async def reject_spam_loop(target_uid, key, iv):
    global reject_spam_running
    count = 0
    while reject_spam_running and count < 150:
        try:
            p1 = await banecipher1(target_uid, key, iv)
            p2 = await banecipher(target_uid, key, iv)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', p1)
            await asyncio.sleep(0.1)
            await SEndPacKeT(whisper_writer, online_writer, 'OnLine', p2)
            count += 1
            await asyncio.sleep(0.2)
        except Exception as e:
            print(f"Reject error: {e}")
            break
    return count


async def msg_spam_loop(message_text, times, chat_id, key, iv, region):
    global msg_spam_running
    count = 0
    while msg_spam_running and count < times:
        try:
            colorful = await get_colorful_message(message_text, count + 1)
            msg_packet = await xSEndMsgsQQ(colorful, int(chat_id), key, iv)
            if msg_packet and whisper_writer:
                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                count += 1
                await asyncio.sleep(0.1)
        except Exception as e:
            print(f"Msg error: {e}")
            break
    return count


async def xSEndMsgsQQ(Msg, id, K, V):
    fields = {
        1: id, 2: id, 4: Msg, 5: 1756580149, 7: 2, 8: 904990072,
        9: {
            1: "HASAN CR - C4", 2: get_random_avatar(), 4: 330, 5: 1001000001,
            8: "HASAN CR - C4", 10: 1, 11: 1, 13: {1: 2},
            14: {1: 1158053040, 2: 8, 3: "\u0010\u0015\b\n\u000b\u0015\f\u000f\u0011\u0004\u0007\u0002\u0003\r\u000e\u0012\u0001\u0005\u0006"}
        },
        10: "en", 13: {2: 2, 3: 1}
    }
    Pk = (await CrEaTe_ProTo(fields)).hex()
    Pk = "080112" + await EnC_Uid(len(Pk) // 2, Tp='Uid') + Pk
    return await GeneRaTePk(Pk, '1201', K, V)


async def send_wave_messages(message_text, repeats, chat_id, key, iv, region):
    global msg_spam_running
    count = 0
    total_cycles = 0
    while msg_spam_running and total_cycles < repeats:
        try:
            for i in range(1, len(message_text) + 1):
                if not msg_spam_running:
                    break
                partial = message_text[:i]
                colorful = await get_colorful_message(partial, i)
                msg_packet = await xSEndMsgsQ(colorful, int(chat_id), key, iv)
                if msg_packet and whisper_writer:
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                    count += 1
                    await asyncio.sleep(0.1)
            for i in range(len(message_text) - 1, 0, -1):
                if not msg_spam_running:
                    break
                partial = message_text[:i]
                colorful = await get_colorful_message(partial, i)
                msg_packet = await xSEndMsgsQQ(colorful, int(chat_id), key, iv)
                if msg_packet and whisper_writer:
                    await SEndPacKeT(whisper_writer, online_writer, 'ChaT', msg_packet)
                    count += 1
                    await asyncio.sleep(0.1)
            total_cycles += 1
        except Exception as e:
            print(f"Wave error: {e}")
            break
    return count, total_cycles


async def freeze_emote_spam(uid, key, iv, region, chat_type, chat_id, sender_uid):
    global freeze_running
    FREEZE_EMOTES = [909052010, 909052010, 909052010]
    cycles = 0
    while freeze_running and cycles < 10:
        for emote_id in FREEZE_EMOTES:
            if not freeze_running:
                break
            try:
                emote_packet = await Emote_k(int(uid), emote_id, key, iv, region)
                await SEndPacKeT(whisper_writer, online_writer, 'OnLine', emote_packet)
                await asyncio.sleep(0.1)
            except Exception:
                pass
        cycles += 1
        await asyncio.sleep(1)
    return cycles


# ═══════════════════════════════════════════════════════════════
# API + Helpers
# ═══════════════════════════════════════════════════════════════

async def send_friend_request(target_uid, token, region):
    try:
        encrypted_id = Encrypt_ID(target_uid)
        payload = f"08a7c4839f1e10{encrypted_id}1801"
        kb = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
        ib = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
        cipher = AES.new(kb, AES.MODE_CBC, ib)
        ep = cipher.encrypt(pad(bytes.fromhex(payload), AES.block_size)).hex()
        url = "https://clientbp.ggpolarbear.com/RequestAddingFriend"
        headers = {
            "Authorization": f"Bearer {token}", "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1", "ReleaseVersion": "OB55",
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "Dalvik/2.1.0 (Linux; Android 9)"
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, data=bytes.fromhex(ep), ssl=False) as r:
                return (True, "✅ Friend request sent") if r.status == 200 else (False, f"❌ Status: {r.status}")
    except Exception as e:
        return False, f"❌ Error: {str(e)}"


async def remove_friend(target_uid, token, region):
    try:
        import RemoveFriend_Req_pb2 as RemoveFriend_Req_pb2
        msg = RemoveFriend_Req_pb2.RemoveFriend()
        msg.AuthorUid = int(admin_uid)
        msg.TargetUid = int(target_uid)
        kb = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
        ib = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
        cipher = AES.new(kb, AES.MODE_CBC, ib)
        eb = cipher.encrypt(pad(msg.SerializeToString(), AES.block_size))
        url = "https://clientbp.ggpolarbear.com/RemoveFriend"
        headers = {
            'Authorization': f"Bearer {token}", 'User-Agent': "Dalvik/2.1.0 (Linux; Android 9)",
            'Content-Type': "application/x-www-form-urlencoded", 'X-Unity-Version': "2018.4.11f1",
            'X-GA': "v1 1", 'ReleaseVersion': "OB55"
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(url, data=eb, headers=headers, ssl=False) as r:
                return (True, "✅ Friend removed") if r.status == 200 else (False, f"❌ Status: {r.status}")
    except Exception as e:
        return False, f"❌ Error: {str(e)}"


async def check_banned(player_id):
    try:
        url = f"https://ff.garena.com/api/antihack/check_banned?lang=en&uid={player_id}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 10)", "Accept": "application/json",
            "referer": "https://ff.garena.com/en/support/",
            "x-requested-with": "B6FksShzIgjfrYImLpTsadjS86sddhFH"
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, ssl=False) as r:
                if r.status == 200:
                    return True, await r.json()
                return False, f"Failed: {r.status}"
    except Exception as e:
        return False, f"Error: {str(e)}"


async def get_player_info(player_id):
    try:
        url = f"https://nirob-x-info.vercel.app/info?uid={player_id}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url, ssl=False) as r:
                if r.status == 200:
                    return True, await r.json()
                return False, f"Failed: {r.status}"
    except Exception as e:
        return False, f"Error: {str(e)}"


def format_player_info(data):
    basic = data.get("basicInfo", {})
    clan = data.get("clanBasicInfo", {})
    captain = data.get("captainBasicInfo", {})
    pet = data.get("petInfo", {})
    social = data.get("socialInfo", {})
    credit = data.get("creditScoreInfo", {})
    diamond = data.get("diamondCostRes", {})

    def x(v):
        return str(v) if v else "0"

    m1 = (f"[b][c]{get_random_color()} 🎮 PLAYER INFO\n"
          f"[b][c][FFFFFF]Name : {captain.get('nickname', basic.get('nickname', 'Unknown'))}\n"
          f"[b][c][FFFFFF]UID : {x(captain.get('accountId', basic.get('accountId', '0')))}\n"
          f"[b][c][FFFFFF]Likes : {x(captain.get('liked', basic.get('liked', '0')))}\n"
          f"[b][c][FFFFFF]Level : {captain.get('level', basic.get('level', '0'))}\n"
          f"[b][c][FFFFFF]Region : {captain.get('region', basic.get('region', 'Unknown'))}")

    m2 = (f"[b][c]{get_random_color()} 🏰 GUILD INFO\n"
          f"[b][c][FFFFFF]Guild : {clan.get('clanName', 'No Guild')}\n"
          f"[b][c][FFFFFF]Guild ID : {x(clan.get('clanId', '0'))}\n"
          f"[b][c][FFFFFF]Leader : {x(clan.get('captainId', 'Unknown'))}\n"
          f"[b][c][FFFFFF]Members : {clan.get('memberNum', '0')}/{clan.get('capacity', '0')}\n"
          f"[b][c][FFFFFF]Level : {clan.get('clanLevel', '0')}")

    m3 = (f"[b][c]{get_random_color()} ℹ️ EXTRA INFO\n"
          f"[b][c][FFFFFF]Pet : {pet.get('name', 'N/A')} (Lv {pet.get('level', 'N/A')})\n"
          f"[b][c][FFFFFF]Credit : {credit.get('creditScore', 'N/A')}\n"
          f"[b][c][FFFFFF]Diamond : {diamond.get('diamondCost', 'N/A')}\n"
          f"[b][c][FFFFFF]Bio : {social.get('signature', 'N/A')}")

    return m1, m2, m3


# ═══════════════════════════════════════════════════════════════
# STATUS + CACHE
# ═══════════════════════════════════════════════════════════════

async def createpacketinfo(uid, key, iv):
    try:
        ida = await EnC_Uid(uid, Tp='Uid')
        if len(ida) == 8:
            packet = f'080112080a04{ida}1005'
        elif len(ida) == 10:
            packet = f"080112090a05{ida}1005"
        else:
            packet = f"080112090A05{ida}1005"
        return await GeneRaTePk(packet, '0f15', key, iv)
    except Exception as e:
        print(f"createpacketinfo error: {e}")
        return None


def get_available_room(hex_packet):
    try:
        return json.dumps(PrOtO(hex_packet))
    except Exception as e:
        print(f"get_available_room error: {e}")
        return None


def get_player_status(packet):
    j = get_available_room(packet)
    if not j:
        return "OFFLINE"
    p = json.loads(j)
    try:
        data = p["5"]["data"]["1"]["data"]
        st = data["3"]["data"]
        if st == 1:
            return "SOLO"
        if st == 2:
            if "9" in data and "data" in data["9"]:
                gc = data["9"]["data"]
                mx = data["10"]["data"] + 1
                return f"INSQUAD ({gc}/{mx})"
            return "INSQUAD"
        if st in (3, 5):
            return "INGAME"
        if st == 4:
            return "IN ROOM"
        if st in (6, 7):
            return "IN SOCIAL ISLAND MODE"
        return "NOTFOUND"
    except Exception:
        return "OFFLINE"


def get_idroom_by_idplayer(packet):
    try:
        p = json.loads(get_available_room(packet))
        return p["5"]["data"]["1"]["data"]["15"]["data"]
    except Exception:
        return None


def get_leader(packet):
    try:
        p = json.loads(get_available_room(packet))
        return p["5"]["data"]["1"]["data"]["8"]["data"]
    except Exception:
        return None


def save_to_cache(player_id, data):
    cache = {}
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "rb") as f:
                cache = pickle.load(f)
        except Exception:
            cache = {}
    data["saved_at"] = time.time()
    cache[str(player_id)] = data
    with open(CACHE_FILE, "wb") as f:
        pickle.dump(cache, f)


def load_from_cache(player_id):
    if not os.path.exists(CACHE_FILE):
        return None
    try:
        with open(CACHE_FILE, "rb") as f:
            cache = pickle.load(f)
    except Exception:
        return None
    key = str(player_id)
    if key in cache:
        if time.time() - cache[key].get("saved_at", 0) > CACHE_TIMEOUT:
            del cache[key]
            with open(CACHE_FILE, "wb") as f:
                pickle.dump(cache, f)
            return None
        return cache[key]
    return None


# ═══════════════════════════════════════════════════════════════
# ONLINE TCP HANDLER (★ AUTO SQUAD INVITE ACCEPT — ALL PLAYERS ★)
# ═══════════════════════════════════════════════════════════════

async def TcPOnLine(ip, port, key, iv, AutHToKen, reconnect_delay=0.5):
    global online_writer, whisper_writer, region
    global pending_ghost_future, ghost_team_id, ghost_squad_code
    global emote_hijack, bot_uid

    ka_task = None
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            online_writer = writer
            token_bytes = bytes.fromhex(AutHToKen) if isinstance(AutHToKen, str) else AutHToKen
            writer.write(token_bytes)
            await writer.drain()
            print(f"✅ ONLINE connected to {ip}:{port}")
            ka_task = asyncio.create_task(_keepalive_loop(writer, region, 3.0))

            while True:
                data = await reader.read(9999)
                if not data:
                    break
                hex_data = data.hex()

                if hex_data.startswith("0f00") and len(hex_data) > 100:
                    try:
                        proto_part = f'08{hex_data.split("08", 1)[1]}'
                        parsed = get_available_room(proto_part)
                        if parsed:
                            pj = json.loads(parsed)
                            if "2" in pj and pj["2"]["data"] == 15:
                                player_id = pj["5"]["data"]["1"]["data"]["1"]["data"]
                                player_status = get_player_status(proto_part)
                                entry = {
                                    "status": player_status, "packet": proto_part,
                                    "timestamp": time.time(), "full_packet": hex_data, "parsed_json": pj,
                                }
                                save_to_cache(player_id, entry)
                    except Exception as e:
                        print(f"❌ status parse error: {e}")
                    continue

                if not hex_data.startswith("0500"):
                    continue

                try:
                    packet_json = json.loads(await DeCode_PackEt(hex_data[10:]))
                except Exception:
                    continue

                # ═══════════════════════════════════════════════
                # ★ AUTO SQUAD INVITE ACCEPT (সব প্লেয়ার) ★
                # ═══════════════════════════════════════════════
                try:
                    if ('5' in packet_json and 'data' in packet_json['5']):
                        f5 = packet_json['5']['data']

                        # Structure 1: field 1 = owner UID, field 8 = squad code
                        if '1' in f5 and '8' in f5:
                            owner = f5['1'].get('data')
                            code  = f5['8'].get('data')
                            if owner and code:
                                print(f"📩 Squad invite from {owner} — ACCEPTING...")
                                join_pkt = await SKANHAIYAAccepted(owner, code, key, iv, region)
                                if join_pkt and online_writer:
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_pkt)
                                    print(f"✅ Squad invite accepted from {owner}")

                        # Structure 2: field 1 = owner UID, field 31 = squad code
                        elif '1' in f5 and '31' in f5:
                            owner = f5['1'].get('data')
                            code  = f5['31'].get('data')
                            if owner and code:
                                print(f"📩 Squad invite (alt) from {owner} — ACCEPTING...")
                                join_pkt = await SKANHAIYAAccepted(owner, code, key, iv, region)
                                if join_pkt and online_writer:
                                    await SEndPacKeT(whisper_writer, online_writer, 'OnLine', join_pkt)
                                    print(f"✅ Squad invite accepted from {owner}")
                except Exception as e:
                    print(f"⚠️ Squad accept error: {e}")

                # ═══════════════════════════════════════════════
                # ★ CHAT INVITE AUTO JOIN ★
                # ═══════════════════════════════════════════════
                try:
                    uid_g, chat_code, squad_code = await GeTSQDaTa(packet_json)
                    if uid_g is not None:
                        INV_JOIN = await AutH_Chat(3, uid_g, chat_code, key, iv)
                        await SEndPacKeT(whisper_writer, online_writer, 'ChaT', INV_JOIN)
                        asyncio.create_task(send_welcome(uid_g, key, iv))
                        try:
                            p1 = await DEVIL1(uid_g, key, iv)
                            p2 = await DEVIL(uid_g, key, iv)
                            if p1 and online_writer:
                                online_writer.write(p1); await online_writer.drain()
                                await asyncio.sleep(0.2)
                            if p2 and online_writer:
                                online_writer.write(p2); await online_writer.drain()
                        except Exception:
                            pass
                except Exception:
                    pass

                try:
                    if pending_ghost_future and not pending_ghost_future.done():
                        f5 = packet_json.get('5', {}).get('data', {})
                        if '31' in f5:
                            ghost_squad_code = f5['31'].get('data')
                        if '1' in f5:
                            ghost_team_id = f5['1'].get('data')
                        if ghost_team_id and ghost_squad_code:
                            pending_ghost_future.set_result(True)
                except Exception:
                    pass

                try:
                    if packet_json.get('4', {}).get('data') == 8:
                        f5 = packet_json.get('5', {}).get('data', {})
                        if f5.get('2', {}).get('data') == 5:
                            chat_code = f5.get('17', {}).get('data')
                            if chat_code is not None:
                                WELCOMED.pop(chat_code, None)
                                LeAvE = await leave_channel_req(chat_code, 3, key, iv)
                                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', LeAvE)
                                print("🚪 Kicked — left channel")
                except Exception:
                    pass

            if ka_task:
                ka_task.cancel()
            writer.close()
            await writer.wait_closed()
            online_writer = None
        except Exception as e:
            print(f"Online error: {ip}:{port} - {e}")
            if ka_task:
                ka_task.cancel()
            online_writer = None
        await asyncio.sleep(reconnect_delay)


# ═══════════════════════════════════════════════════════════════
# CHAT TCP HANDLER
# ═══════════════════════════════════════════════════════════════

async def TcPChaT(ip, port, AutHToKen, key, iv, ready_event, region,
                  clan_id=None, clan_data=None, reconnect_delay=0.5):
    global whisper_writer, online_writer, spm_tasks, ToKen, bot_uid
    global bot_enabled, emote_hijack, spam_targets
    global evo_cycle_running, evo_cycle_task, ban_task, ban_running, ban_targets
    global fast_spam_running, fast_spam_task
    global custom_spam_running, custom_spam_task
    global msg_spam_running, msg_spam_task, mg_spam_task
    global reject_spam_running, reject_spam_task
    global freeze_running, freeze_task
    global _clan_message_task, _clan_msg_key, _clan_msg_iv
    global _clan_msg_bot_uid, _clan_msg_clan_id

    print(f"📡 {region} → TCP CHAT connecting...")

    chat_ka_task = None
    while True:
        try:
            reader, writer = await asyncio.open_connection(ip, int(port))
            whisper_writer = writer
            bytes_payload = bytes.fromhex(AutHToKen) if isinstance(AutHToKen, str) else AutHToKen
            whisper_writer.write(bytes_payload)
            await whisper_writer.drain()
            ready_event.set()
            print(f"✅ CHAT connected to {ip}:{port}")
            chat_ka_task = asyncio.create_task(_keepalive_loop(writer, region, 8.0))

            if clan_id and clan_data:
                try:
                    pK = await AuthClan(clan_id, clan_data, key, iv)
                    whisper_writer.write(pK); await whisper_writer.drain()
                except Exception as e:
                    print(f"❌ AuthClan failed: {e}")

            while True:
                data = await reader.read(9999)
                if not data:
                    break
                if not data.hex().startswith("120000"):
                    continue

                try:
                    response = await DecodeWhisperMessage(data.hex()[10:])
                    uid = response.Data.uid
                    chat_id = response.Data.Chat_ID
                    XX = response.Data.chat_type
                    inPuTMsG = response.Data.msg.lower()
                    msg_raw = response.Data.msg
                except Exception:
                    continue

                if not bot_enabled and not inPuTMsG.strip().startswith('/on'):
                    if inPuTMsG.strip() != '/on':
                        continue

                # /menu
                if inPuTMsG.strip().startswith('/menu'):
                    parts = inPuTMsG.strip().split()
                    page = 1
                    if len(parts) >= 2:
                        try:
                            page = int(parts[1])
                        except Exception:
                            page = 1
                    try:
                        menu_text = get_menu_page(page, per_page=5)
                        await safe_send_message(XX, menu_text, uid, chat_id, key, iv)
                    except Exception as e:
                        await safe_send_message(XX, f"[B][C][FF0000]❌ Menu error: {str(e)[:60]}", uid, chat_id, key, iv)

                # /on /off
                elif inPuTMsG.strip() == '/on':
                    if not is_admin_uid(uid):
                        await safe_send_message(XX, "[B][C][FF0000]❌ Only admin can use /on", uid, chat_id, key, iv)
                    else:
                        bot_enabled = True
                        await safe_send_message(XX, "[B][C][FFFFFF]✅ Bot is now ON", uid, chat_id, key, iv)

                elif inPuTMsG.strip() == '/off':
                    if not is_admin_uid(uid):
                        await safe_send_message(XX, "[B][C][FF0000]❌ Only admin can use /off", uid, chat_id, key, iv)
                    else:
                        bot_enabled = False
                        await safe_send_message(XX, "[B][C][FF0000]⛔ Bot is now OFF", uid, chat_id, key, iv)

                # /help
                elif inPuTMsG.strip() in ("/help", "help", "bot help", "/lucky"):
                    h1 = """[B][C][00BFFF]━━━ SQUAD ━━━
[C][B][FFFFFF]┣ ⬩➤ /join <code> [00FFFF]» Join squad
[C][B][FFFFFF]┣ ⬩➤ /exit [00FFFF]» Leave
[C][B][FFFFFF]┣ ⬩➤ /5 [00FFFF]» 5-person group
[C][B][FFFFFF]┣ ⬩➤ /spm <uid> [00FFFF]» Spam request
[C][B][FFFFFF]┣ ⬩➤ /stp <uid> [00FFFF]» Stop spam
[B][C][00BFFF]━━━━━━━━━━━━━━"""

                    h2 = """[B][C][1E90FF]━━━ SPAM ━━━
[C][B][FFFFFF]┣ ⬩➤ /gh <uid> [00FFFF]» Ghost join
[C][B][FFFFFF]┣ ⬩➤ /ban <uid> [00FFFF]» Ban spam
[C][B][FFFFFF]┣ ⬩➤ /reject <uid> [00FFFF]» Reject spam
[C][B][FFFFFF]┣ ⬩➤ /reject_stop [00FFFF]» Stop reject
[C][B][FFFFFF]┣ ⬩➤ /s1 - /s5 [00FFFF]» 5 spam modes
[B][C][1E90FF]━━━━━━━━━━━━"""

                    h3 = """[B][C][FF8C00]━━━ EMOTE ━━━
[C][B][FFFFFF]┣ ⬩➤ /e <uid> <emote> [00FFFF]» Send emote
[C][B][FFFFFF]┣ ⬩➤ /e <name> [00FFFF]» Name emote
[C][B][FFFFFF]┣ ⬩➤ /evo <uid> <1-21> [00FFFF]» Evo emote
[C][B][FFFFFF]┣ ⬩➤ /evos [00FFFF]» Start evo
[C][B][FFFFFF]┣ ⬩➤ /sevos [00FFFF]» Stop evo
[C][B][FFFFFF]┣ ⬩➤ /sticker [00FFFF]» Sticker
[B][C][FF8C00]━━━━━━━━━━━━━"""

                    h4 = """[B][C][FFA500]━━━ TITLE ━━━
[C][B][FFFFFF]┣ ⬩➤ /title [00FFFF]» All titles
[C][B][FFFFFF]┣ ⬩➤ /animation <1-12> [00FFFF]» Animation
[C][B][FFFFFF]┣ ⬩➤ /b <1-13> [00FFFF]» Bundle
[C][B][FFFFFF]┣ ⬩➤ /ice <uid> [00FFFF]» Ice emote
[C][B][FFFFFF]┣ ⬩➤ /room <uid> [00FFFF]» Room emote
[C][B][FFFFFF]┣ ⬩➤ 1, 2, 3... [00FFFF]» Number emote
[B][C][FFA500]━━━━━━━━━━━━━"""

                    h5 = """[B][C][FF69B4]━━━ CHAT 1 ━━━
[C][B][FFFFFF]┣ ⬩➤ /love <name> [00FFFF]» Love
[C][B][FFFFFF]┣ ⬩➤ /praisa <name> [00FFFF]» Praise
[C][B][FFFFFF]┣ ⬩➤ /gali <name> [00FFFF]» Fun
[C][B][FFFFFF]┣ ⬩➤ /rt <name> [00FFFF]» Roast
[C][B][FFFFFF]┣ ⬩➤ /later <name> [00FFFF]» Love letter
[C][B][FFFFFF]┣ ⬩➤ /sadlater <name> [00FFFF]» Sad letter
[B][C][FF69B4]━━━━━━━━━━━━━━"""

                    h6 = """[B][C][FF1493]━━━ CHAT 2 ━━━
[C][B][FFFFFF]┣ ⬩➤ /joke [00FFFF]» Joke
[C][B][FFFFFF]┣ ⬩➤ /dare [00FFFF]» Dare
[C][B][FFFFFF]┣ ⬩➤ /truth [00FFFF]» Truth
[C][B][FFFFFF]┣ ⬩➤ /wyr [00FFFF]» WYR game
[C][B][FFFFFF]┣ ⬩➤ /quiz [00FFFF]» Quiz
[C][B][FFFFFF]┣ ⬩➤ /roll [00FFFF]» Dice roll
[C][B][FFFFFF]┣ ⬩➤ /zodiac [00FFFF]» Zodiac
[C][B][FFFFFF]┣ ⬩➤ /weather [00FFFF]» Weather
[C][B][FFFFFF]┣ ⬩➤ /luck <name> [00FFFF]» Luck
[B][C][FF1493]━━━━━━━━━━━━━━"""

                    h7 = """[B][C][32CD32]━━━ INFO ━━━
[C][B][FFFFFF]┣ ⬩➤ /info <uid> [00FFFF]» Player info
[C][B][FFFFFF]┣ ⬩➤ /check <uid> [00FFFF]» Status
[C][B][FFFFFF]┣ ⬩➤ /status [00FFFF]» Bot status
[C][B][FFFFFF]┣ ⬩➤ /ai <text> [00FFFF]» AI chat
[C][B][FFFFFF]┣ ⬩➤ /menu [00FFFF]» Emote menu
[C][B][FFFFFF]┣ ⬩➤ /help [00FFFF]» This menu
[B][C][32CD32]━━━━━━━━━━━━━"""

                    h8 = """[B][C][9370DB]━━ ADMIN ONLY ━━
[C][B][FFFFFF]┣ ⬩➤ /on [00FFFF]» Bot ON
[C][B][FFFFFF]┣ ⬩➤ /off [00FFFF]» Bot OFF
[C][B][FFFFFF]┣ ⬩➤ /hi [00FFFF]» Login info
[C][B][FFFFFF]┣ ⬩➤ /add <uid> [00FFFF]» Friend request
[C][B][FFFFFF]┣ ⬩➤ /remove <uid> [00FFFF]» Remove friend
[C][B][FFFFFF]┣ ⬩➤ /mimic_on /off [00FFFF]» Emote mimic
[B][C][9370DB]━━━━━━━━━━━━━━━"""

                    h9 = """[B][C][FFD700]════════════════
[C][B][FFFFFF]★ H A S A N   C R ★
[B][C][FFD700]════════════════
[B][C][FFFFFF]★ TCP SUPER BOT ★
[B][C][FFD700]════════════════"""

                    for m in (h1, h2, h3, h4, h5, h6, h7, h8, h9):
                        try:
                            P = await SEndMsG(XX, m, uid, chat_id, key, iv)
                            if P:
                                await SEndPacKeT(whisper_writer, online_writer, 'ChaT', P)
                            await asyncio.sleep(HELP_DELAY)
                        except Exception as e:
                            print(f"Help send error: {e}")

                # /token_login
                elif inPuTMsG.strip().startswith('/token_login'):
                    if not is_admin_uid(uid):
                        await safe_send_message(XX, "[B][C][FF0000]❌ Only admin can use /token_login", uid, chat_id, key, iv)
                    else:
                        parts = inPuTMsG.strip().split()
                        if len(parts) < 2:
                            await safe_send_message(XX,
                                "[B][C][FF0000]❌ Usage: /token_login <access_token> [region]",
                                uid, chat_id, key, iv)
                        else:
                            tok = parts[1]
                            reg = parts[2].upper() if len(parts) >= 3 else "BD"
                            await safe_send_message(XX,
                                f"[B][C][FFFF00]🔄 Logging in with Access Token...\n[FFFFFF]🌍 Region: {reg}",
                                uid, chat_id, key, iv)
                            try:
                                result = await login_engine.do_login_with_token(tok, reg)
                                if not result:
                                    await safe_send_message(XX, "[B][C][FF0000]❌ Token login failed", uid, chat_id, key, iv)
                                    continue

                                new_bot_uid = result["bot_uid"]
                                new_token = result["token"]
                                new_region = result["region"]
                                new_key = result["key"]
                                new_iv = result["iv"]
                                new_ts = result["timestamp"]
                                new_oip = result["online_ip"]
                                new_oport = result["online_port"]
                                new_cip = result["chat_ip"]
                                new_cport = result["chat_port"]
                                new_name = result.get("account_name", "?")

                                await safe_send_message(XX,
                                    f"[B][C][00FF00]✅ Login successful!\n"
                                    f"[FFFFFF]👤 Name   : {new_name}\n"
                                    f"[FFFFFF]🆔 UID    : {new_bot_uid}\n"
                                    f"[FFFFFF]🌍 Region : {new_region}",
                                    uid, chat_id, key, iv)

                                online_auth, _ = build_ob56_online_auth(
                                    new_bot_uid, new_token, new_ts, new_key, new_iv, new_region)
                                chat_auth = create_auth_token_chat(
                                    new_bot_uid, new_token, new_ts, new_key, new_iv, new_region)

                                if not chat_auth:
                                    await safe_send_message(XX, "[B][C][FF0000]❌ Chat auth failed", uid, chat_id, key, iv)
                                    continue

                                bot_uid = new_bot_uid
                                region = new_region

                                ready_event_new = asyncio.Event()
                                asyncio.create_task(TcPOnLine(new_oip, new_oport, new_key, new_iv, online_auth))
                                asyncio.create_task(TcPChaT(new_cip, new_cport, chat_auth, new_key, new_iv, ready_event_new, new_region))

                                try:
                                    await asyncio.wait_for(ready_event_new.wait(), timeout=15)
                                    await safe_send_message(XX,
                                        f"[B][C][00FF00]✅ Bot Online!\n"
                                        f"[FFFFFF]👤 {new_name} | 🆔 {new_bot_uid} | 🌍 {new_region}",
                                        uid, chat_id, key, iv)
                                except asyncio.TimeoutError:
                                    await safe_send_message(XX, "[B][C][FFFF00]⚠️ Login OK but TCP timeout", uid, chat_id, key, iv)
                            except Exception as e:
                                await safe_send_message(XX, f"[B][C][FF0000]❌ Error: {str(e)[:100]}", uid, chat_id, key, iv)

            if chat_ka_task:
                chat_ka_task.cancel()
            writer.close()
            await writer.wait_closed()
            whisper_writer = None
        except Exception as e:
            print(f"Chat error: {ip}:{port} - {e}")
            if chat_ka_task:
                chat_ka_task.cancel()
            whisper_writer = None
        await asyncio.sleep(reconnect_delay)


# ═══════════════════════════════════════════════════════════════
# MAIN START
# ═══════════════════════════════════════════════════════════════

async def start_bot():
    global bot_uid, region, ToKen

    uid = input("🔑 UID: ").strip()
    pw = input("🔑 Password: ").strip()
    reg = input("🌍 Region (BD/IND/PK): ").strip().upper() or "BD"

    print(f"\n🔄 Logging in... (UID={uid}, Region={reg})")
    result = await login_engine.do_login(uid, pw, reg)

    if not result:
        print("❌ Login failed!")
        return

    bot_uid = result["bot_uid"]
    region = result["region"]
    ToKen = result["token"]
    key = result["key"]
    iv = result["iv"]
    ts = result["timestamp"]
    oip = result["online_ip"]
    oport = result["online_port"]
    cip = result["chat_ip"]
    cport = result["chat_port"]
    name = result.get("account_name", "?")

    print(f"✅ Login success — {name} | UID: {bot_uid} | Region: {region}")

    online_auth, _ = build_ob56_online_auth(bot_uid, ToKen, ts, key, iv, region)
    chat_auth = create_auth_token_chat(bot_uid, ToKen, ts, key, iv, region)

    if not chat_auth:
        print("❌ Chat auth failed!")
        return

    ready_event = asyncio.Event()

    asyncio.create_task(TcPOnLine(oip, oport, key, iv, online_auth))
    asyncio.create_task(TcPChaT(cip, cport, chat_auth, key, iv, ready_event, region))

    try:
        await asyncio.wait_for(ready_event.wait(), timeout=15)
        print("✅ Bot Online!")
    except asyncio.TimeoutError:
        print("⚠️ TCP timeout")

    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    try:
        asyncio.run(start_bot())
    except KeyboardInterrupt:
        print("\n👋 Stopped")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()