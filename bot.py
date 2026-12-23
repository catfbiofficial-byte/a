"""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║   🤖 TELEGRAM ALL-IN-ONE DOWNLOADER BOT v3.0                         ║
║   ══════════════════════════════════════════════════════════════     ║
║                                                                      ║
║   📦 Single-File Edition — All 8 API Routes Integrated               ║
║                                                                      ║
║   ══════════════════════════════════════════════════════════════     ║
║   🔌 API ROUTES (Base: https://all-downloader-by.synaxbots... )     ║
║   ─────────────────────────────────────────────────────────────      ║
║   1. GET /           → Auto Detect     (url)                         ║
║   2. GET /tiktok     → TikTok          (url)                         ║
║   3. GET /twitter    → Twitter / X     (url)                         ║
║   4. GET /facebook   → Facebook        (url)                         ║
║   5. GET /instagram  → Instagram       (url)                         ║
║   6. GET /pinterest  → Pinterest       (url)                         ║
║   7. GET /terabox    → Terabox         (link)  ⚠️                    ║
║   8. GET /qr         → QR Generator    (message) ⚠️                  ║
║   ══════════════════════════════════════════════════════════════     ║
║                                                                      ║
║   Features:                                                          ║
║   • 🛠 Admin Panel                                                   ║
║   • 🔒 Force Subscribe                                               ║
║   • 📊 Daily Statistics                                              ║
║   • 🎨 Premium Emoji                                                 ║
║   • 🌐 Multi-Language (KH/EN/IN)                                     ║
║   • 🎨 Custom Branding                                               ║
║   • 🎯 Referral System                                               ║
║   • 📈 Analytics Dashboard                                           ║
║                                                                      ║
║   Author: Synax Botz                                                 ║
║   Version: 3.0.0                                                     ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import asyncio
import io
import logging
import random
import string
from datetime import date, datetime, timedelta

import aiohttp
import aiosqlite

# ─── Matplotlib ───
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ─── Aiogram ───
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode, ChatMemberStatus
from aiogram.filters import CommandStart, Command, BaseFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    Message, CallbackQuery, BufferedInputFile,
    InlineKeyboardMarkup, InlineKeyboardButton,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

# ══════════════════════════════════════════════════════════════════════
#  CONFIGURATION
# ══════════════════════════════════════════════════════════════════════

BOT_TOKEN = "9086043426:AAHIA1Etf0rnGmQe6lM48ldvaaxjnG_Eji4"

API_KEY  = "sk_synax_1053721ee489c5eb7a00d176599178b96a7c0f5efbd048b9"
BASE_URL = "https://all-downloader-by.synaxbots.workers.dev"

# ══════════════════════════════════════════════════════════════════════
#  🔌 ALL 8 API ROUTES (from Synax API Docs)
# ══════════════════════════════════════════════════════════════════════

ROUTES = {
    # 1. Auto Detect Downloader
    "auto":      {"path": "/",          "param": "url"},
    # 2. TikTok Downloader
    "tiktok":    {"path": "/tiktok",    "param": "url"},
    # 3. Twitter / X Downloader
    "twitter":   {"path": "/twitter",   "param": "url"},
    # 4. Facebook Downloader
    "facebook":  {"path": "/facebook",  "param": "url"},
    # 5. Instagram Downloader
    "instagram": {"path": "/instagram", "param": "url"},
    # 6. Pinterest Downloader
    "pinterest": {"path": "/pinterest", "param": "url"},
    # 7. Terabox Downloader (⚠️ uses 'link' param)
    "terabox":   {"path": "/terabox",   "param": "link"},
    # 8. Dynamic QR Generator (⚠️ uses 'message' param)
    "qr":        {"path": "/qr",        "param": "message"},
}

# ─── Admin ───
ADMIN_IDS = [123456789]

# ─── Force Subscribe ───
FORCE_CHANNELS = [
    {"id": "@CatFBI_Official", "name": "Synax Botz", "url": "https://t.me/CatFBI_Official"},
]
FSUB_ENABLED = True

# ─── Daily Stats ───
STATS_CHANNEL_ID = -1001234567890
STATS_HOUR       = 23
STATS_MINUTE     = 55

# ─── Premium Emoji ───
PREMIUM_EMOJI = {
    "fire":"5368324170671202286","star":"5341715473882955310",
    "rocket":"5368324170671202286","heart":"5368324170671202286",
    "check":"5368324170671202286","cross":"5368324170671202286",
    "download":"5368324170671202286","user":"5368324170671202286",
    "stats":"5368324170671202286","admin":"5368324170671202286",
    "lock":"5368324170671202286","globe":"5368324170671202286",
    "crown":"5368324170671202286",
}
USE_PREMIUM_EMOJI = False

# ─── Language ───
DEFAULT_LANG = "kh"

# ─── Referral ───
REFERRAL_BONUS_DOWNLOADS    = 5
REFERRAL_BONUS_PREMIUM_DAYS = 1

# ─── Analytics ───
ANALYTICS_DAYS      = 7
ANALYTICS_TOP_USERS = 10

# ─── Database ───
DB_PATH = "bot.db"

# ══════════════════════════════════════════════════════════════════════
#  LOGGING
# ══════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)-18s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("BOT")

# ══════════════════════════════════════════════════════════════════════
#  PREMIUM EMOJI
# ══════════════════════════════════════════════════════════════════════

FALLBACK_EMOJI = {
    "fire":"🔥","star":"⭐","rocket":"🚀","heart":"❤️","check":"✅",
    "cross":"❌","download":"⬇️","user":"👤","stats":"📊","admin":"🛠",
    "lock":"🔒","globe":"🌐","crown":"👑",
}


def e(name: str) -> str:
    if USE_PREMIUM_EMOJI and name in PREMIUM_EMOJI:
        eid = PREMIUM_EMOJI[name]
        return f'<tg-emoji emoji-id="{eid}">{FALLBACK_EMOJI.get(name,"✨")}</tg-emoji>'
    return FALLBACK_EMOJI.get(name, "✨")


# ══════════════════════════════════════════════════════════════════════
#  DATABASE
# ══════════════════════════════════════════════════════════════════════

def _today() -> str:
    return date.today().isoformat()


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id         INTEGER PRIMARY KEY,
                username        TEXT,
                first_name      TEXT,
                lang            TEXT DEFAULT 'kh',
                joined_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_banned       INTEGER DEFAULT 0,
                downloads       INTEGER DEFAULT 0,
                bonus_downloads INTEGER DEFAULT 0,
                referred_by     INTEGER
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS stats (
                key TEXT PRIMARY KEY, value INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS daily_stats (
                day TEXT PRIMARY KEY,
                new_users INTEGER DEFAULT 0,
                downloads INTEGER DEFAULT 0,
                active    INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS active_today (
                day TEXT, user_id INTEGER, PRIMARY KEY (day, user_id)
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS platform_stats (
                platform TEXT PRIMARY KEY,
                count INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS branding (
                key TEXT PRIMARY KEY, value TEXT
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referrer_id INTEGER NOT NULL,
                referred_id INTEGER NOT NULL UNIQUE,
                ref_code TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS ref_codes (
                user_id INTEGER PRIMARY KEY,
                code TEXT UNIQUE
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS premium (
                user_id INTEGER PRIMARY KEY,
                expires_at TEXT,
                plan TEXT DEFAULT 'basic',
                granted_by INTEGER
            )
        """)
        await db.execute("INSERT OR IGNORE INTO stats(key,value) VALUES('total_downloads',0)")
        await db.commit()


# ─── USERS ───

async def add_user(user_id: int, username: str, first_name: str):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,)) as cur:
            exists = await cur.fetchone()
        if not exists:
            await db.execute(
                "INSERT INTO users(user_id, username, first_name) VALUES(?,?,?)",
                (user_id, username, first_name)
            )
            await db.execute(
                "INSERT OR IGNORE INTO daily_stats(day,new_users) VALUES(?,1)",
                (_today(),)
            )
            await db.execute(
                "UPDATE daily_stats SET new_users=new_users+1 WHERE day=?",
                (_today(),)
            )
        else:
            await db.execute(
                "UPDATE users SET username=?, first_name=? WHERE user_id=?",
                (username, first_name, user_id)
            )
        await db.commit()


async def mark_active(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO active_today(day,user_id) VALUES(?,?)",
            (_today(), user_id)
        )
        await db.commit()


async def is_banned(user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT is_banned FROM users WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
            return bool(row and row[0])


async def set_ban(user_id: int, ban: bool):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET is_banned=? WHERE user_id=?", (int(ban), user_id))
        await db.commit()


async def inc_downloads(user_id: int, platform: str = "other"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET downloads=downloads+1 WHERE user_id=?", (user_id,))
        await db.execute("UPDATE stats SET value=value+1 WHERE key='total_downloads'")
        await db.execute(
            "INSERT OR IGNORE INTO daily_stats(day,downloads) VALUES(?,0)", (_today(),)
        )
        await db.execute(
            "UPDATE daily_stats SET downloads=downloads+1 WHERE day=?", (_today(),)
        )
        await db.execute(
            "INSERT OR IGNORE INTO platform_stats(platform,count) VALUES(?,0)", (platform,)
        )
        await db.execute(
            "UPDATE platform_stats SET count=count+1 WHERE platform=?", (platform,)
        )
        await db.commit()


async def get_user(user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE user_id=?", (user_id,)) as cur:
            return await cur.fetchone()


async def get_lang(user_id: int) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT lang FROM users WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
            return row[0] if row else DEFAULT_LANG


async def set_lang(user_id: int, lang: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET lang=? WHERE user_id=?", (lang, user_id))
        await db.commit()


async def get_stats() -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        out = {}
        async with db.execute("SELECT COUNT(*) as c FROM users") as cur:
            out["total_users"] = (await cur.fetchone())["c"]
        async with db.execute("SELECT COUNT(*) as c FROM users WHERE is_banned=1") as cur:
            out["banned"] = (await cur.fetchone())["c"]
        async with db.execute("SELECT value FROM stats WHERE key='total_downloads'") as cur:
            row = await cur.fetchone()
            out["total_downloads"] = row["value"] if row else 0
        return out


async def get_daily(day: str = None) -> dict:
    day = day or _today()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM daily_stats WHERE day=?", (day,)) as cur:
            row = await cur.fetchone()
        async with db.execute("SELECT COUNT(*) as c FROM active_today WHERE day=?", (day,)) as cur:
            active = (await cur.fetchone())["c"]
        if not row:
            return {"day": day, "new_users": 0, "downloads": 0, "active": active}
        return {
            "day": row["day"],
            "new_users": row["new_users"],
            "downloads": row["downloads"],
            "active": active,
        }


async def get_all_users() -> list:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users WHERE is_banned=0") as cur:
            return [r[0] for r in await cur.fetchall()]


# ─── ANALYTICS ───

async def get_platform_stats() -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT platform, count FROM platform_stats WHERE count > 0") as cur:
            rows = await cur.fetchall()
            return {r[0]: r[1] for r in rows}


async def get_top_users(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT user_id, first_name, downloads FROM users "
            "WHERE downloads > 0 ORDER BY downloads DESC LIMIT ?",
            (limit,)
        ) as cur:
            return await cur.fetchall()


# ─── BRANDING ───

async def get_branding_all() -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT key, value FROM branding") as cur:
            rows = await cur.fetchall()
            return {r[0]: r[1] for r in rows}


async def set_branding(key: str, value: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO branding(key,value) VALUES(?,?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value)
        )
        await db.commit()


async def clear_branding():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM branding")
        await db.commit()


# ─── REFERRAL ───

async def get_or_create_ref_code(user_id: int, code: str) -> str:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT code FROM ref_codes WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
            if row:
                return row[0]
        await db.execute("INSERT INTO ref_codes(user_id,code) VALUES(?,?)", (user_id, code))
        await db.commit()
        return code


async def get_referrer_by_code(code: str):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM ref_codes WHERE code=?", (code,)) as cur:
            row = await cur.fetchone()
            return row[0] if row else None


async def has_referral(referred_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT id FROM referrals WHERE referred_id=?", (referred_id,)
        ) as cur:
            return await cur.fetchone() is not None


async def add_referral(referrer_id: int, referred_id: int, ref_code: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO referrals(referrer_id,referred_id,ref_code) VALUES(?,?,?)",
            (referrer_id, referred_id, ref_code)
        )
        await db.execute(
            "UPDATE users SET referred_by=? WHERE user_id=?",
            (referrer_id, referred_id)
        )
        await db.commit()


async def add_bonus_downloads(user_id: int, count: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET bonus_downloads=bonus_downloads+? WHERE user_id=?",
            (count, user_id)
        )
        await db.commit()


async def get_bonus_downloads(user_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT bonus_downloads FROM users WHERE user_id=?", (user_id,)) as cur:
            row = await cur.fetchone()
            return row[0] if row else 0


async def get_referral_stats(user_id: int) -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT COUNT(*) as c FROM referrals WHERE referrer_id=?", (user_id,)
        ) as cur:
            total = (await cur.fetchone())[0]
        async with db.execute(
            "SELECT bonus_downloads FROM users WHERE user_id=?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
            bonus = row[0] if row else 0
        async with db.execute(
            "SELECT expires_at FROM premium WHERE user_id=?", (user_id,)
        ) as cur:
            prow = await cur.fetchone()
            premium_days = 0
            if prow and prow[0]:
                try:
                    exp = datetime.fromisoformat(prow[0])
                    premium_days = max(0, (exp - datetime.now()).days)
                except Exception:
                    premium_days = 0
        return {"total": total, "bonus_downloads": bonus, "premium_days": premium_days}


async def get_referral_leaderboard(limit: int = 10):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT r.referrer_id as user_id, u.first_name, COUNT(*) as total "
            "FROM referrals r LEFT JOIN users u ON u.user_id = r.referrer_id "
            "GROUP BY r.referrer_id ORDER BY total DESC LIMIT ?",
            (limit,)
        ) as cur:
            return await cur.fetchall()


async def get_total_referrals() -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) as c FROM referrals") as cur:
            return (await cur.fetchone())[0]


# ─── PREMIUM ───

async def grant_premium(user_id: int, expires_iso: str, plan: str = "basic"):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO premium(user_id,expires_at,plan) VALUES(?,?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET expires_at=excluded.expires_at, plan=excluded.plan",
            (user_id, expires_iso, plan)
        )
        await db.commit()


# ══════════════════════════════════════════════════════════════════════
#  BRANDING MODULE
# ══════════════════════════════════════════════════════════════════════

BRAND_DEFAULTS = {
    "brand_name":    "🅢🅨🅝🅐🅧 🅑🅞🅣🅢",
    "channel_url":   "https://t.me/CatFBI_Official",
    "channel_name":  "Synax Botz",
    "support_url":   "https://t.me/CatFBIOfficial",
    "welcome_title": "PREMIUM DOWNLOADER",
    "welcome_extra": "",
    "help_extra":    "",
    "footer_text":   "🅢🅨🅝🅐🅧 🅑🅞🅣🅢",
    "logo_url":      "",
    "banner_text":   "",
    "color_theme":   "default",
}

_brand_cache: dict = {}


async def load_branding():
    global _brand_cache
    _brand_cache = dict(BRAND_DEFAULTS)
    rows = await get_branding_all()
    for k, v in rows.items():
        if v is not None and v != "":
            _brand_cache[k] = v


def bget(key: str, default: str = "") -> str:
    if key in _brand_cache and _brand_cache[key]:
        return _brand_cache[key]
    return BRAND_DEFAULTS.get(key, default)


async def bset(key: str, value: str):
    if key not in BRAND_DEFAULTS:
        raise ValueError(f"Unknown branding key: {key}")
    _brand_cache[key] = value
    await set_branding(key, value)


async def breset():
    global _brand_cache
    _brand_cache = dict(BRAND_DEFAULTS)
    await clear_branding()


def brand_footer() -> str:
    return f"\n<b>╰━━━━━━━〔 {bget('footer_text')} 〕━━━━━━━╯</b>"


def brand_header(title: str) -> str:
    return f"<b>╭━━━━━━━〔 {title} 〕━━━━━━━╮</b>\n"


def brand_welcome_body() -> str:
    b = bget("brand_name")
    t_ = bget("welcome_title")
    extra = bget("welcome_extra")
    return (
        f"<b>╭━━━━━━━〔 ⚡ <i>{t_}</i> ⚡ 〕━━━━━━━╮</b>\n\n"
        f"  👋 <b>សូមស្វាគមន៍មកកាន់ {b}!</b>\n"
        f"{extra}\n"
        f"  🔥 <b>Supported Platforms:</b>\n"
        f"  ├ 🎵 TikTok\n"
        f"  ├ 🐦 Twitter / X\n"
        f"  ├ 📘 Facebook\n"
        f"  ├ 📸 Instagram\n"
        f"  ├ 📌 Pinterest\n"
        f"  └ ☁️ Terabox\n\n"
        f"  💡 <i>ផ្ញើ Link មកខ្ញុំ ខ្ញុំនឹង Download ជូន!</i>\n"
        f"\n<b>╰━━━━━━━〔 {b} 〕━━━━━━━╯</b>"
    )


def brand_help_body() -> str:
    extra = bget("help_extra")
    return (
        f"<b>╭━━━━━〔 📖 របៀបប្រើ 〕━━━━━╮</b>\n\n"
        f"  <b>1️⃣</b> Copy link\n"
        f"  <b>2️⃣</b> Paste ផ្ញើមក Bot\n"
        f"  <b>3️⃣</b> រង់ចាំ Download\n"
        f"{extra}\n"
        f"  🔳 QR: <code>/qr https://t.me/CatFBIOfficial</code>\n"
        f"\n<b>╰━━━━━━━〔 {bget('brand_name')} 〕━━━━━━━╯</b>"
    )


# ══════════════════════════════════════════════════════════════════════
#  LOCALES
# ══════════════════════════════════════════════════════════════════════

LANGS = {
    "kh": {
        "name": "🇰🇭 ខ្មែរ",
        "help_btn": "📖 របៀបប្រើ", "lang_btn": "🌐 ភាសា",
        "channel_btn": "❤️‍🔥 Channel",
        "loading": "<b>⏳ កំពុងដំណើរការ...</b>\n<i>សូមរង់ចាំបន្តិច {rocket}</i>",
        "failed": "❌ <b>បរាជ័យ</b>\n<code>{error}</code>",
        "download_failed": "❌ <b>Download បរាជ័យ</b>\n<code>{error}</code>",
        "download_failed_upload": "⚠️ <i>Failed to upload</i>",
        "banned": "🚫 <b>អ្នកត្រូវបាន Ban</b>\n<i>សូមទាក់ទង Admin</i>",
        "fsub_btn": "✅ ខ្ញុំបាន Join ហើយ",
        "fsub_ok": "✅ <b>អរគុណ! អ្នកបាន Join រួចរាល់</b>",
        "fsub_no": "❌ អ្នកមិនទាន់ Join ទាំងអស់ទេ!",
        "send_link": "🤖 <b>សូមផ្ញើ Link មកខ្ញុំ!</b>\n\nឬ /start មើលម៉ឺនុយ",
        "qr_usage": "🔳 <b>ប្រើ:</b> <code>/qr https://t.me/CatFBIOfficial</code>",
        "qr_done": "🔳 <b>QR Generated!</b>",
        "qr_open": "🔗 បើក QR",
        "extra_btns": "📦 <b>ជម្រើសបន្ថែម:</b>",
        "terabox_files": "☁️ <b>Terabox Files</b>",
        "terabox_empty": "❌ គ្មានឯកសារ",
        "language_set": "✅ ភាសាត្រូវបានកំណត់: ខ្មែរ 🇰🇭",
        "admin_back": "⬅️ ត្រឡប់",
        "admin_title": "🛠 <b>ADMIN PANEL</b>",
        "admin_welcome": "👋 <b>សូមស្វាគមន៍ Admin!</b>\n📌 ជ្រើសរើសមុខងារ:",
        "admin_stats": "📊 ស្ថិតិ",
        "admin_broadcast": "📢 Broadcast",
        "admin_users": "👤 អ្នកប្រើប្រាស់",
        "admin_ban": "🚫 Ban", "admin_unban": "✅ Unban",
        "admin_lookup": "🔍 ស្វែងរក",
        "broadcast_prompt": "📢 <b>Broadcast</b>\n\nសូមផ្ញើសារ...\nឬ /cancel បោះបង់",
        "broadcast_sending": "📤 កំពុងផ្ញើទៅ {n} users...",
        "broadcast_done": "✅ <b>Broadcast បញ្ចប់!</b>\n\n  ✅ Success: <code>{ok}</code>\n  ❌ Failed: <code>{fail}</code>",
        "ban_prompt": "🚫 <b>Ban User</b>\n\nសូមផ្ញើ User ID",
        "ban_done": "✅ <b>បាន Ban <code>{uid}</code></b>",
        "unban_prompt": "✅ <b>Unban User</b>\n\nសូមផ្ញើ User ID",
        "unban_done": "✅ <b>បាន Unban <code>{uid}</code></b>",
        "lookup_prompt": "🔍 <b>Lookup User</b>\n\nសូមផ្ញើ User ID",
        "cancel": "❎ បានបោះបង់",
        "invalid_id": "❌ ID មិនត្រឹមត្រូវ",
        "not_found": "❌ រកមិនឃើញ User",
    },
    "en": {
        "name": "🇬🇧 English",
        "help_btn": "📖 Help", "lang_btn": "🌐 Language",
        "channel_btn": "❤️‍🔥 Channel",
        "loading": "<b>⏳ Processing...</b>\n<i>Please wait {rocket}</i>",
        "failed": "❌ <b>Failed</b>\n<code>{error}</code>",
        "download_failed": "❌ <b>Download Failed</b>\n<code>{error}</code>",
        "download_failed_upload": "⚠️ <i>Failed to upload</i>",
        "banned": "🚫 <b>You are banned</b>\n<i>Contact Admin</i>",
        "fsub_btn": "✅ I have joined",
        "fsub_ok": "✅ <b>Thank you! You have joined.</b>",
        "fsub_no": "❌ You haven't joined all channels!",
        "send_link": "🤖 <b>Please send me a link!</b>\n\nOr /start for menu",
        "qr_usage": "🔳 <b>Usage:</b> <code>/qr https://t.me/CatFBIOfficial</code>",
        "qr_done": "🔳 <b>QR Generated!</b>",
        "qr_open": "🔗 Open QR",
        "extra_btns": "📦 <b>Extra options:</b>",
        "terabox_files": "☁️ <b>Terabox Files</b>",
        "terabox_empty": "❌ No files found",
        "language_set": "✅ Language set: English 🇬🇧",
        "admin_back": "⬅️ Back",
        "admin_title": "🛠 <b>ADMIN PANEL</b>",
        "admin_welcome": "👋 <b>Welcome Admin!</b>\n📌 Choose an option:",
        "admin_stats": "📊 Statistics",
        "admin_broadcast": "📢 Broadcast",
        "admin_users": "👤 Users",
        "admin_ban": "🚫 Ban", "admin_unban": "✅ Unban",
        "admin_lookup": "🔍 Lookup",
        "broadcast_prompt": "📢 <b>Broadcast</b>\n\nSend message...\nOr /cancel to abort",
        "broadcast_sending": "📤 Sending to {n} users...",
        "broadcast_done": "✅ <b>Broadcast done!</b>\n\n  ✅ Success: <code>{ok}</code>\n  ❌ Failed: <code>{fail}</code>",
        "ban_prompt": "🚫 <b>Ban User</b>\n\nSend User ID",
        "ban_done": "✅ <b>Banned <code>{uid}</code></b>",
        "unban_prompt": "✅ <b>Unban User</b>\n\nSend User ID",
        "unban_done": "✅ <b>Unbanned <code>{uid}</code></b>",
        "lookup_prompt": "🔍 <b>Lookup User</b>\n\nSend User ID",
        "cancel": "❎ Cancelled",
        "invalid_id": "❌ Invalid ID",
        "not_found": "❌ User not found",
    },
    "in": {
        "name": "🇮🇳 हिन्दी",
        "help_btn": "📖 मदद", "lang_btn": "🌐 भाषा",
        "channel_btn": "❤️‍🔥 Channel",
        "loading": "<b>⏳ प्रोसेस हो रहा है...</b>\n<i>कृपया प्रतीक्षा करें {rocket}</i>",
        "failed": "❌ <b>विफल</b>\n<code>{error}</code>",
        "download_failed": "❌ <b>डाउनलोड विफल</b>\n<code>{error}</code>",
        "download_failed_upload": "⚠️ <i>अपलोड विफल</i>",
        "banned": "🚫 <b>आप बैन हैं</b>\n<i>एडमिन से संपर्क करें</i>",
        "fsub_btn": "✅ मैंने जॉइन किया",
        "fsub_ok": "✅ <b>धन्यवाद! आपने जॉइन कर लिया है।</b>",
        "fsub_no": "❌ आपने सभी चैनल जॉइन नहीं किए!",
        "send_link": "🤖 <b>कृपया मुझे लिंक भेजें!</b>\n\nया /start मेनू देखें",
        "qr_usage": "🔳 <b>उपयोग:</b> <code>/qr https://t.me/CatFBIOfficial</code>",
        "qr_done": "🔳 <b>QR बन गया!</b>",
        "qr_open": "🔗 QR खोलें",
        "extra_btns": "📦 <b>अतिरिक्त विकल्प:</b>",
        "terabox_files": "☁️ <b>Terabox Files</b>",
        "terabox_empty": "❌ कोई फ़ाइल नहीं",
        "language_set": "✅ भाषा सेट: हिन्दी 🇮🇳",
        "admin_back": "⬅️ वापस",
        "admin_title": "🛠 <b>ADMIN PANEL</b>",
        "admin_welcome": "👋 <b>स्वागत एडमिन!</b>\n📌 विकल्प चुनें:",
        "admin_stats": "📊 आंकड़े",
        "admin_broadcast": "📢 Broadcast",
        "admin_users": "👤 Users",
        "admin_ban": "🚫 Ban", "admin_unban": "✅ Unban",
        "admin_lookup": "🔍 Lookup",
        "broadcast_prompt": "📢 <b>Broadcast</b>\n\nसंदेश भेजें...\nया /cancel",
        "broadcast_sending": "📤 {n} users को भेज रहे हैं...",
        "broadcast_done": "✅ <b>Broadcast पूर्ण!</b>\n\n  ✅ Success: <code>{ok}</code>\n  ❌ Failed: <code>{fail}</code>",
        "ban_prompt": "🚫 <b>Ban User</b>\n\nUser ID भेजें",
        "ban_done": "✅ <b>Banned <code>{uid}</code></b>",
        "unban_prompt": "✅ <b>Unban User</b>\n\nUser ID भेजें",
        "unban_done": "✅ <b>Unbanned <code>{uid}</code></b>",
        "lookup_prompt": "🔍 <b>Lookup User</b>\n\nUser ID भेजें",
        "cancel": "❎ रद्द किया गया",
        "invalid_id": "❌ अमान्य ID",
        "not_found": "❌ User नहीं मिला",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    data = LANGS.get(lang) or LANGS["kh"]
    text = data.get(key) or LANGS["kh"].get(key, key)
    kwargs.setdefault("fire", e("fire"))
    kwargs.setdefault("rocket", e("rocket"))
    kwargs.setdefault("star", e("star"))
    kwargs.setdefault("check", e("check"))
    kwargs.setdefault("cross", e("cross"))
    kwargs.setdefault("heart", e("heart"))
    try:
        return text.format(**kwargs)
    except (KeyError, IndexError):
        return text


# ══════════════════════════════════════════════════════════════════════
#  BOT INSTANCE
# ══════════════════════════════════════════════════════════════════════

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

# ══════════════════════════════════════════════════════════════════════
#  PLATFORM CONSTANTS
# ══════════════════════════════════════════════════════════════════════

PLATFORM_ICON = {
    "tiktok": "🎵", "twitter": "🐦", "facebook": "📘",
    "instagram": "📸", "pinterest": "📌", "terabox": "☁️",
    "qr": "🔳", "other": "📦", "auto": "🤖",
}


# ══════════════════════════════════════════════════════════════════════
#  API HELPERS  —  ALL 8 ROUTES
# ══════════════════════════════════════════════════════════════════════

def detect_platform(url: str) -> str:
    """Auto-detect platform from URL."""
    u = url.lower()
    if "tiktok" in u or "vm.tiktok" in u:          return "tiktok"
    if "twitter.com" in u or "x.com" in u:          return "twitter"
    if "facebook.com" in u or "fb.watch" in u or "fb.com" in u: return "facebook"
    if "instagram.com" in u:                        return "instagram"
    if "pinterest." in u or "pin.it" in u:          return "pinterest"
    if "terabox" in u or "1024terabox" in u:        return "terabox"
    return "auto"


async def call_api(session: aiohttp.ClientSession, route_key: str, value: str) -> dict:
    """
    Call Synax API with correct route & parameter.

    Args:
        route_key: One of ROUTES keys ('auto', 'tiktok', 'twitter',
                   'facebook', 'instagram', 'pinterest', 'terabox', 'qr')
        value:     URL for download routes, text for QR route

    Returns:
        dict: API response (with 'ok' field)
    """
    route_cfg = ROUTES.get(route_key, ROUTES["auto"])
    path  = route_cfg["path"]
    param = route_cfg["param"]        # 'url' | 'link' | 'message'

    params = {param: value, "api_key": API_KEY}
    url    = f"{BASE_URL}{path}"

    try:
        async with session.get(url, params=params, timeout=90) as resp:
            data = await resp.json(content_type=None)

            # Log API usage if available
            if isinstance(data, dict) and data.get("key_info"):
                usage = data["key_info"].get("usage", {})
                limits = data["key_info"].get("limits", {})
                logger.debug(
                    f"🔑 API Key Info | today={usage.get('today')} "
                    f"month={usage.get('month')} "
                    f"limits={limits}"
                )

            return data

    except asyncio.TimeoutError:
        return {"ok": False, "error": "Request timeout"}
    except aiohttp.ClientError as ex:
        return {"ok": False, "error": f"Network error: {ex}"}
    except Exception as ex:
        logger.exception(f"API error: {ex}")
        return {"ok": False, "error": str(ex)}


# ─── Convenience Wrappers ───

async def auto_detect_download(url: str) -> dict:
    """Route 1: GET / — Auto Detect"""
    async with aiohttp.ClientSession() as s:
        return await call_api(s, "auto", url)


async def tiktok_download(url: str) -> dict:
    """Route 2: GET /tiktok"""
    async with aiohttp.ClientSession() as s:
        return await call_api(s, "tiktok", url)


async def twitter_download(url: str) -> dict:
    """Route 3: GET /twitter"""
    async with aiohttp.ClientSession() as s:
        return await call_api(s, "twitter", url)


async def facebook_download(url: str) -> dict:
    """Route 4: GET /facebook"""
    async with aiohttp.ClientSession() as s:
        return await call_api(s, "facebook", url)


async def instagram_download(url: str) -> dict:
    """Route 5: GET /instagram"""
    async with aiohttp.ClientSession() as s:
        return await call_api(s, "instagram", url)


async def pinterest_download(url: str) -> dict:
    """Route 6: GET /pinterest"""
    async with aiohttp.ClientSession() as s:
        return await call_api(s, "pinterest", url)


async def terabox_download(link: str) -> dict:
    """Route 7: GET /terabox — uses 'link' param ⚠️"""
    async with aiohttp.ClientSession() as s:
        return await call_api(s, "terabox", link)


async def qr_generate(message: str) -> dict:
    """Route 8: GET /qr — uses 'message' param ⚠️"""
    async with aiohttp.ClientSession() as s:
        return await call_api(s, "qr", message)


# ─── Smart Router: pick correct route ───

async def smart_download(url: str, forced_platform: str = None) -> dict:
    """
    Pick the correct route and call the API.

    Args:
        url: URL to download
        forced_platform: force specific route (None = auto-detect)

    Returns:
        API response dict
    """
    platform = forced_platform or detect_platform(url)
    logger.info(f"📥 Download request: platform={platform} url={url}")

    if platform == "terabox":
        return await terabox_download(url)
    if platform == "tiktok":
        return await tiktok_download(url)
    if platform == "twitter":
        return await twitter_download(url)
    if platform == "facebook":
        return await facebook_download(url)
    if platform == "instagram":
        return await instagram_download(url)
    if platform == "pinterest":
        return await pinterest_download(url)

    # fallback → auto detect
    return await auto_detect_download(url)


# ══════════════════════════════════════════════════════════════════════
#  MEDIA EXTRACTION & SENDING
# ══════════════════════════════════════════════════════════════════════

async def send_media(
    chat_id: int,
    media_url: str,
    caption: str,
    is_video: bool = True
) -> bool:
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(media_url, timeout=180) as r:
                if r.status != 200:
                    return False
                blob = await r.read()
        file = BufferedInputFile(
            blob,
            filename="media.mp4" if is_video else "photo.jpg"
        )
        if is_video:
            await bot.send_video(chat_id, file, caption=caption[:1024])
        else:
            await bot.send_photo(chat_id, file, caption=caption[:1024])
        return True
    except Exception as ex:
        logger.warning(f"Send media failed: {ex}")
        return False


def build_caption(platform: str, data: dict) -> str:
    icon = PLATFORM_ICON.get(platform, "📦")
    title = data.get("title") or data.get("pageTitle") or "N/A"
    author = data.get("author") or "N/A"
    return (
        f"<b>╭━━━━━━━〔 {icon} <i>{platform.upper()}</i> {icon} 〕━━━━━━━╮</b>\n\n"
        f"  📝 <b>Title:</b> <i>{title}</i>\n"
        f"  👤 <b>Author:</b> <b>{author}</b>\n"
        f"{brand_footer()}"
    )


def extract_main_media(data: dict) -> tuple:
    """Extract main media URL + is_video flag."""
    # ── Try videos ──
    video_url = (
        data.get("nowatermark") or          # TikTok
        data.get("hd") or                   # TikTok
        data.get("mediaUrl") or             # Facebook
        data.get("sdUrl")                   # Facebook
    )

    # Twitter / Instagram / Auto: videos[]
    if not video_url:
        videos = data.get("videos") or []
        if videos and isinstance(videos[0], dict):
            video_url = videos[0].get("url")

    # Pinterest
    if not video_url and isinstance(data.get("data"), dict):
        d = data["data"]
        if d.get("type") == "video":
            video_url = d.get("url")

    if video_url:
        return (video_url, True)

    # ── Try photos ──
    photos = data.get("photos") or []
    if photos and isinstance(photos[0], str):
        return (photos[0], False)

    # ── Pinterest image ──
    if isinstance(data.get("data"), dict):
        d = data["data"]
        if d.get("type") == "image" and d.get("url"):
            return (d["url"], False)

    return (None, False)


def build_extra_buttons(data: dict):
    """Build extra download buttons per platform."""
    kb = InlineKeyboardBuilder()

    # TikTok extras
    if data.get("hd"):           kb.button(text="🎬 HD", url=data["hd"])
    if data.get("nowatermark"):  kb.button(text="🚫 No WM", url=data["nowatermark"])
    if data.get("watermark"):    kb.button(text="💧 WM", url=data["watermark"])
    if data.get("mp3"):          kb.button(text="🎧 MP3", url=data["mp3"])

    # Facebook extras
    if data.get("mediaUrl"):     kb.button(text="🎬 HD", url=data["mediaUrl"])
    if data.get("sdUrl"):        kb.button(text="📹 SD", url=data["sdUrl"])

    # Twitter / Auto: videos[]
    videos = data.get("videos") or []
    for v in videos[:5]:
        if isinstance(v, dict) and v.get("url"):
            label = v.get("resolution") or v.get("quality") or "Video"
            kb.button(text=f"🎬 {label}", url=v["url"])

    # Instagram: audios[]
    for i, a in enumerate(data.get("audios") or [], 1):
        if isinstance(a, dict) and a.get("url"):
            kb.button(text=f"🎧 Audio {i}", url=a["url"])

    # Instagram: photos[]
    for i, p in enumerate(data.get("photos") or [], 1):
        if isinstance(p, str):
            kb.button(text=f"🖼 Photo {i}", url=p)

    # Pinterest
    if isinstance(data.get("data"), dict):
        d = data["data"]
        if d.get("url"):
            kb.button(text="⬇️ Download", url=d["url"])
        if d.get("thumbnail"):
            kb.button(text="🖼 Thumb", url=d["thumbnail"])

    # Thumbnails
    for key, label in [
        ("thumbnail", "🖼 Thumb"),
        ("thumb", "🖼 Thumb"),
        ("posterUrl", "🖼 Poster"),
        ("thumbnailUrl", "🖼 Thumb"),
        ("authorProfilePic", "👤 Avatar"),
    ]:
        if data.get(key):
            kb.button(text=label, url=data[key])

    kb.adjust(2)
    return kb.as_markup() if kb._buttons else None


# ══════════════════════════════════════════════════════════════════════
#  FORCE SUBSCRIBE
# ══════════════════════════════════════════════════════════════════════

NOT_MEMBER = {ChatMemberStatus.LEFT, ChatMemberStatus.KICKED}


async def check_subscription(user_id: int) -> bool:
    if not FSUB_ENABLED or not FORCE_CHANNELS:
        return True
    for ch in FORCE_CHANNELS:
        try:
            member = await bot.get_chat_member(ch["id"], user_id)
            if member.status in NOT_MEMBER:
                return False
        except Exception:
            return False
    return True


def fsub_keyboard(lang: str) -> InlineKeyboardMarkup:
    rows = []
    for ch in FORCE_CHANNELS:
        rows.append([InlineKeyboardButton(text=f"📢 {ch['name']}", url=ch["url"])])
    rows.append([InlineKeyboardButton(text=t(lang, "fsub_btn"), callback_data="fsub_check")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def fsub_text(lang: str) -> str:
    lines = [
        "<b>╭━━━━━━━〔 🔒 FORCE SUBSCRIBE 〕━━━━━━━╮</b>",
        "",
        "  ⚠️ <b>សូម Join Channel ទាំងនេះជាមុនសិន</b>",
        "  <i>ដើម្បីប្រើប្រាស់ Bot</i>",
        "",
    ]
    for i, ch in enumerate(FORCE_CHANNELS, 1):
        lines.append(f"  <b>{i}.</b> 📢 <b>{ch['name']}</b>")
    lines += ["", f"  {t(lang, 'fsub_btn')}", ""]
    lines.append("<b>╰━━━━━━━〔 🅢🅨🅝🅐🅧 🅑🅞🅣🅢 〕━━━━━━━╯</b>")
    return "\n".join(lines)


# ══════════════════════════════════════════════════════════════════════
#  REFERRAL SYSTEM
# ══════════════════════════════════════════════════════════════════════

def gen_ref_code(user_id: int) -> str:
    random.seed(user_id)
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"REF{user_id % 100000:05d}{suffix}"


async def get_referral_link(user_id: int) -> str:
    me = await bot.get_me()
    code = await get_or_create_ref_code(user_id, gen_ref_code(user_id))
    return f"https://t.me/{me.username}?start=ref_{code}"


async def process_referral(new_user_id: int, ref_code: str):
    referrer_id = await get_referrer_by_code(ref_code)
    if not referrer_id or referrer_id == new_user_id:
        return
    if await has_referral(new_user_id):
        return

    await add_referral(referrer_id, new_user_id, ref_code)
    await add_bonus_downloads(referrer_id, REFERRAL_BONUS_DOWNLOADS)

    if REFERRAL_BONUS_PREMIUM_DAYS > 0:
        expires = datetime.now() + timedelta(days=REFERRAL_BONUS_PREMIUM_DAYS)
        await grant_premium(referrer_id, expires.isoformat(), "referral")

    try:
        await bot.send_message(
            referrer_id,
            f"{brand_header('🎉 <i>NEW REFERRAL</i> 🎉')}\n"
            f"  👤 <b>មិត្តថ្មីបាន Join តាម Link របស់អ្នក!</b>\n\n"
            f"  🎁 <b>រង្វាន់ដែលអ្នកទទួលបាន:</b>\n"
            f"  ├ ⬇️ <b>+{REFERRAL_BONUS_DOWNLOADS} Downloads</b>\n"
            f"  └ 💎 <b>+{REFERRAL_BONUS_PREMIUM_DAYS} ថ្ងៃ Premium</b>\n"
            f"{brand_footer()}"
        )
    except Exception:
        pass


# ══════════════════════════════════════════════════════════════════════
#  ANALYTICS CHARTS
# ══════════════════════════════════════════════════════════════════════

def make_downloads_chart(days_data: list) -> bytes:
    days = [d["day"] for d in days_data]
    counts = [d["downloads"] for d in days_data]
    fig, ax = plt.subplots(figsize=(8, 4), dpi=100)
    ax.plot(days, counts, marker="o", color="#5865F2", linewidth=2, markersize=8)
    ax.fill_between(days, counts, alpha=0.2, color="#5865F2")
    ax.set_title("📊 Downloads per Day", fontsize=14, fontweight="bold")
    ax.set_xlabel("Date"); ax.set_ylabel("Downloads")
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45, ha="right"); plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig); buf.seek(0)
    return buf.read()


def make_users_chart(days_data: list) -> bytes:
    days = [d["day"] for d in days_data]
    counts = [d["new_users"] for d in days_data]
    fig, ax = plt.subplots(figsize=(8, 4), dpi=100)
    bars = ax.bar(days, counts, color="#10B981", edgecolor="#065F46", linewidth=1.5)
    ax.set_title("👥 New Users per Day", fontsize=14, fontweight="bold")
    ax.set_xlabel("Date"); ax.set_ylabel("New Users")
    ax.grid(True, alpha=0.3, axis="y")
    plt.xticks(rotation=45, ha="right")
    for bar, c in zip(bars, counts):
        if c > 0:
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(),
                    str(c), ha="center", va="bottom", fontweight="bold")
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig); buf.seek(0)
    return buf.read()


def make_platform_chart(platform_data: dict) -> bytes:
    if not platform_data:
        platform_data = {"No data": 1}
    labels = list(platform_data.keys())
    sizes = list(platform_data.values())
    colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4",
              "#FFEAA7", "#DDA0DD", "#98D8C8", "#F7DC6F"]
    fig, ax = plt.subplots(figsize=(8, 6), dpi=100)
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct="%1.1f%%",
        colors=colors[:len(labels)], startangle=90,
        wedgeprops={"edgecolor": "white", "linewidth": 2}
    )
    for at in autotexts:
        at.set_fontweight("bold"); at.set_color("white")
    ax.set_title("🎯 Platform Distribution", fontsize=14, fontweight="bold")
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig); buf.seek(0)
    return buf.read()


async def build_dashboard_data() -> dict:
    today = date.today()
    days_data = []
    for i in range(ANALYTICS_DAYS - 1, -1, -1):
        d = (today - timedelta(days=i)).isoformat()
        days_data.append(await get_daily(d))
    return {
        "days":           days_data,
        "totals":         await get_stats(),
        "platforms":      await get_platform_stats(),
        "top_users":      await get_top_users(limit=ANALYTICS_TOP_USERS),
        "referral_total": await get_total_referrals(),
    }


# ══════════════════════════════════════════════════════════════════════
#  DAILY REPORT
# ══════════════════════════════════════════════════════════════════════

def build_daily_report(daily: dict, totals: dict) -> str:
    return (
        f"<b>╭━━━━━━━〔 {e('stats')} <i>DAILY REPORT</i> {e('stats')} 〕━━━━━━━╮</b>\n\n"
        f"  📅 <b>Date:</b> <code>{daily['day']}</code>\n\n"
        f"  {e('user')} <b>New Users:</b> <code>{daily['new_users']}</code>\n"
        f"  {e('download')} <b>Downloads:</b> <code>{daily['downloads']}</code>\n"
        f"  🟢 <b>Active Users:</b> <code>{daily['active']}</code>\n\n"
        f"  ━━━━━━━━━━━━━━━━━━\n"
        f"  📊 <b>All-time Total:</b>\n"
        f"  👥 <b>Users:</b> <code>{totals['total_users']}</code>\n"
        f"  ⬇️ <b>Downloads:</b> <code>{totals['total_downloads']}</code>\n"
        f"  🚫 <b>Banned:</b> <code>{totals['banned']}</code>\n\n"
        f"<b>╰━━━━━━━〔 🅢🅨🅝🅐🅧 🅑🅞🅣🅢 〕━━━━━━━╯</b>"
    )


async def send_daily_report(chat_id: int, day: str = None):
    daily = await get_daily(day)
    totals = await get_stats()
    try:
        await bot.send_message(chat_id, build_daily_report(daily, totals))
    except Exception as ex:
        logger.error(f"Daily report failed: {ex}")


async def daily_scheduler():
    logger.info("⏰ Daily stats scheduler started")
    while True:
        try:
            now = datetime.utcnow()
            target = now.replace(hour=STATS_HOUR, minute=STATS_MINUTE,
                                 second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)
            wait = (target - now).total_seconds()
            logger.info(f"⏰ Next daily report in {wait/3600:.2f}h")
            await asyncio.sleep(wait)
            await send_daily_report(STATS_CHANNEL_ID)
        except asyncio.CancelledError:
            break
        except Exception as ex:
            logger.exception(f"Scheduler error: {ex}")
            await asyncio.sleep(60)


# ══════════════════════════════════════════════════════════════════════
#  FSM & FILTERS
# ══════════════════════════════════════════════════════════════════════

class AdminStates(StatesGroup):
    waiting_broadcast = State()
    waiting_ban_id    = State()
    waiting_unban_id  = State()
    waiting_lookup_id = State()


class IsAdmin(BaseFilter):
    async def __call__(self, event) -> bool:
        return event.from_user.id in ADMIN_IDS


# ══════════════════════════════════════════════════════════════════════
#  MIDDLEWARE
# ══════════════════════════════════════════════════════════════════════

@dp.message.middleware()
async def guard_middleware(handler, event: Message, data: dict):
    if not event.from_user:
        return await handler(event, data)

    uid = event.from_user.id
    await add_user(uid, event.from_user.username or "", event.from_user.first_name or "")
    await mark_active(uid)

    # Referral processing
    if event.text and event.text.startswith("/start ref_"):
        code = event.text.replace("/start ref_", "").strip()
        try:
            await process_referral(uid, code)
        except Exception as ex:
            logger.warning(f"Referral error: {ex}")

    # Ban check
    if await is_banned(uid):
        lang = await get_lang(uid)
        await event.answer(t(lang, "banned"))
        return

    # Admin bypass
    if uid in ADMIN_IDS or (event.text and event.text.startswith("/admin")):
        return await handler(event, data)

    # Force subscribe
    if not await check_subscription(uid):
        lang = await get_lang(uid)
        await event.answer(fsub_text(lang), reply_markup=fsub_keyboard(lang))
        return

    return await handler(event, data)


# ══════════════════════════════════════════════════════════════════════
#  START & MENU
# ══════════════════════════════════════════════════════════════════════

@dp.message(CommandStart())
async def cmd_start(m: Message):
    lang = await get_lang(m.from_user.id)
    text = brand_welcome_body()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=t(lang, "help_btn"), callback_data="help"),
            InlineKeyboardButton(text=t(lang, "lang_btn"), callback_data="lang_menu"),
        ],
        [
            InlineKeyboardButton(text="🎯 Referral", callback_data="ref_menu"),
            InlineKeyboardButton(text="📊 ស្ថិតិ", callback_data="user_stats"),
        ],
        [
            InlineKeyboardButton(
                text=f"❤️‍🔥 {bget('channel_name', 'Channel')}",
                url=bget("channel_url", "https://t.me/CatFBI_Official")
            )
        ],
    ])
    await m.answer(text, reply_markup=kb)


@dp.callback_query(F.data == "help")
async def cb_help(c: CallbackQuery):
    await c.message.edit_text(brand_help_body())
    await c.answer()


# ══════════════════════════════════════════════════════════════════════
#  LANGUAGE
# ══════════════════════════════════════════════════════════════════════

@dp.callback_query(F.data == "lang_menu")
async def cb_lang_menu(c: CallbackQuery):
    kb = InlineKeyboardBuilder()
    for code, info in LANGS.items():
        kb.button(text=info["name"], callback_data=f"set_lang_{code}")
    kb.adjust(1)
    await c.message.edit_text(
        "<b>🌐 ជ្រើសរើសភាសា / Select Language / भाषा चुनें</b>",
        reply_markup=kb.as_markup()
    )
    await c.answer()


@dp.callback_query(F.data.startswith("set_lang_"))
async def cb_set_lang(c: CallbackQuery):
    lang = c.data.split("_")[-1]
    if lang not in LANGS:
        await c.answer("❌ Invalid language")
        return
    await set_lang(c.from_user.id, lang)
    await c.message.edit_text(
        t(lang, "language_set"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "help_btn"), callback_data="help")]
        ])
    )
    await c.answer(f"✅ {LANGS[lang]['name']}")


# ══════════════════════════════════════════════════════════════════════
#  FORCE SUBSCRIBE CALLBACK
# ══════════════════════════════════════════════════════════════════════

@dp.callback_query(F.data == "fsub_check")
async def cb_fsub_check(c: CallbackQuery):
    lang = await get_lang(c.from_user.id)
    if await check_subscription(c.from_user.id):
        await c.message.edit_text(
            t(lang, "fsub_ok") + "\n\n📌 " + t(lang, "send_link"),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text=t(lang, "help_btn"), callback_data="help")]
            ])
        )
        await c.answer("✅")
    else:
        await c.answer(t(lang, "fsub_no"), show_alert=True)


# ══════════════════════════════════════════════════════════════════════
#  USER STATS
# ══════════════════════════════════════════════════════════════════════

async def _build_user_stats(user_id: int) -> str:
    s = await get_stats()
    u = await get_user(user_id)
    bonus = await get_bonus_downloads(user_id)
    return (
        f"{brand_header('📊 <i>USER STATS</i> 📊')}\n"
        f"  👥 <b>Total Users:</b> <code>{s['total_users']}</code>\n"
        f"  ⬇️ <b>Total Downloads:</b> <code>{s['total_downloads']}</code>\n"
        f"  🎯 <b>របស់អ្នក:</b> <code>{u['downloads'] if u else 0}</code>\n"
        f"  🎁 <b>Bonus Downloads:</b> <code>{bonus}</code>\n"
        f"{brand_footer()}"
    )


@dp.message(Command("stats"))
async def cmd_stats(m: Message):
    await m.answer(await _build_user_stats(m.from_user.id))


@dp.callback_query(F.data == "user_stats")
async def cb_user_stats(c: CallbackQuery):
    await c.message.answer(await _build_user_stats(c.from_user.id))
    await c.answer()


# ══════════════════════════════════════════════════════════════════════
#  REFERRAL HANDLERS
# ══════════════════════════════════════════════════════════════════════

async def _send_referral_info(message: Message, user_id: int):
    link = await get_referral_link(user_id)
    stats = await get_referral_stats(user_id)
    text = (
        f"{brand_header('🎯 <i>REFERRAL SYSTEM</i> 🎯')}\n"
        f"  🔗 <b>Link ណែនាំរបស់អ្នក:</b>\n"
        f"  <code>{link}</code>\n\n"
        f"  📊 <b>ស្ថិតិរបស់អ្នក:</b>\n"
        f"  ├ 👥 <b>មិត្តណែនាំ:</b> <code>{stats['total']}</code>\n"
        f"  ├ 🎁 <b>Bonus Downloads:</b> <code>{stats['bonus_downloads']}</code>\n"
        f"  └ 💎 <b>Premium Days:</b> <code>{stats['premium_days']}</code>\n\n"
        f"  💡 <i>រាល់មិត្តដែល Join → អ្នកទទួលបាន:</i>\n"
        f"  ├ ⬇️ <b>+{REFERRAL_BONUS_DOWNLOADS} Downloads</b>\n"
        f"  └ 💎 <b>+{REFERRAL_BONUS_PREMIUM_DAYS} ថ្ងៃ Premium</b>\n"
        f"{brand_footer()}"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📤 Share Link",
            url=f"https://t.me/share/url?url={link}&text=🎁 Join and get free downloads!"
        )],
        [InlineKeyboardButton(text="🏆 Leaderboard", callback_data="ref_board"),
         InlineKeyboardButton(text="📊 ស្ថិតិ", callback_data="ref_stats")]
    ])
    await message.answer(text, reply_markup=kb)


@dp.message(Command("refer"))
async def cmd_refer(m: Message):
    await _send_referral_info(m, m.from_user.id)


@dp.callback_query(F.data == "ref_menu")
async def cb_ref_menu(c: CallbackQuery):
    await _send_referral_info(c.message, c.from_user.id)
    await c.answer()


@dp.message(Command("refstats"))
async def cmd_refstats(m: Message):
    stats = await get_referral_stats(m.from_user.id)
    text = (
        f"{brand_header('📊 <i>REFERRAL STATS</i> 📊')}\n"
        f"  👥 <b>Total Referrals:</b> <code>{stats['total']}</code>\n"
        f"  🎁 <b>Bonus Downloads:</b> <code>{stats['bonus_downloads']}</code>\n"
        f"  💎 <b>Premium Days:</b> <code>{stats['premium_days']}</code>\n"
        f"{brand_footer()}"
    )
    await m.answer(text)


@dp.callback_query(F.data == "ref_stats")
async def cb_ref_stats(c: CallbackQuery):
    await cmd_refstats(c.message)
    await c.answer()


async def _send_leaderboard(message: Message):
    top = await get_referral_leaderboard(limit=10)
    if not top:
        await message.answer("🏆 <b>មិនទាន់មាន Leaderboard ទេ</b>")
        return
    lines = [f"{brand_header('🏆 <i>LEADERBOARD</i> 🏆')}\n"]
    medals = ["🥇", "🥈", "🥉"]
    for i, row in enumerate(top, 1):
        medal = medals[i-1] if i <= 3 else f"<b>{i}.</b>"
        name = row["first_name"] or "Unknown"
        lines.append(
            f"  {medal} <b>{name}</b> — <code>{row['total']}</code> referrals"
        )
    lines.append(brand_footer())
    await message.answer("\n".join(lines))


@dp.message(Command("refboard"))
async def cmd_refboard(m: Message):
    await _send_leaderboard(m)


@dp.callback_query(F.data == "ref_board")
async def cb_ref_board(c: CallbackQuery):
    await _send_leaderboard(c.message)
    await c.answer()


# ══════════════════════════════════════════════════════════════════════
#  🔳 ROUTE 8 — QR GENERATOR  (/qr — uses 'message' param)
# ══════════════════════════════════════════════════════════════════════

@dp.message(F.text.startswith("/qr"))
async def cmd_qr(m: Message):
    lang = await get_lang(m.from_user.id)
    parts = m.text.split(maxsplit=1)
    if len(parts) < 2:
        await m.answer(t(lang, "qr_usage"))
        return

    text = parts[1].strip()
    loading = await m.answer(t(lang, "loading"))

    # ⚠️ QR route uses 'message' param
    data = await qr_generate(text)

    if not data.get("ok"):
        await loading.edit_text(
            t(lang, "failed", error=data.get("error", "Unknown"))
        )
        return

    qr_url = data.get("qrImageUrl")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "qr_open"), url=qr_url)]
    ])
    await loading.edit_text(t(lang, "qr_done"), reply_markup=kb)
    await inc_downloads(m.from_user.id, "qr")


# ══════════════════════════════════════════════════════════════════════
#  🎯 MANUAL ROUTE COMMANDS  (Force specific platform)
# ══════════════════════════════════════════════════════════════════════

async def _force_download(m: Message, platform: str):
    """Force specific platform route for any URL."""
    lang = await get_lang(m.from_user.id)
    parts = m.text.split(maxsplit=1)
    if len(parts) < 2:
        await m.answer(
            f"<b>ប្រើ:</b> <code>/{platform} LINK</code>\n\n"
            f"<i>ឧទាហរណ៍:</i> <code>/{platform} https://...</code>"
        )
        return

    url = parts[1].strip()
    loading = await m.answer(t(lang, "loading"))

    # Forced route
    data = await smart_download(url, forced_platform=platform)

    if not data.get("ok"):
        await loading.edit_text(
            t(lang, "download_failed", error=data.get("error", "Unknown"))
        )
        return

    # Terabox
    if platform == "terabox":
        files = data.get("files", [])
        if not files:
            await loading.edit_text(t(lang, "terabox_empty"))
            return
        kb = InlineKeyboardBuilder()
        lines = [t(lang, "terabox_files") + "\n"]
        for i, f in enumerate(files[:10], 1):
            lines.append(f"<b>{i}.</b> <code>{f['filename']}</code>")
            kb.button(text=f"⬇️ {f['filename'][:30]}", url=f["downloadUrl"])
        kb.adjust(1)
        await loading.edit_text("\n".join(lines), reply_markup=kb.as_markup())
        await inc_downloads(m.from_user.id, "terabox")
        return

    # Standard download
    media_url, is_video = extract_main_media(data)
    if not media_url:
        await loading.edit_text(
            t(lang, "download_failed", error="No media found")
        )
        return

    caption = build_caption(platform, data)
    sent = await send_media(m.chat.id, media_url, caption, is_video=is_video)

    if not sent:
        await loading.edit_text(
            caption + "\n\n" + t(lang, "download_failed_upload")
        )
        return

    await loading.delete()
    await inc_downloads(m.from_user.id, platform)

    extra_kb = build_extra_buttons(data)
    if extra_kb:
        await m.answer(t(lang, "extra_btns"), reply_markup=extra_kb)


# ══════════════════════════════════════════════════════════════════════
#  🔌 ALL 7 PLATFORM COMMANDS  (Routes 1-7)
# ══════════════════════════════════════════════════════════════════════

@dp.message(Command("auto"))
async def cmd_auto(m: Message):
    await _force_download(m, "auto")


@dp.message(Command("tiktok"))
async def cmd_tiktok(m: Message):
    await _force_download(m, "tiktok")


@dp.message(Command("twitter"))
async def cmd_twitter(m: Message):
    await _force_download(m, "twitter")


@dp.message(Command("facebook"))
async def cmd_facebook(m: Message):
    await _force_download(m, "facebook")


@dp.message(Command("instagram"))
async def cmd_instagram(m: Message):
    await _force_download(m, "instagram")


@dp.message(Command("pinterest"))
async def cmd_pinterest(m: Message):
    await _force_download(m, "pinterest")


@dp.message(Command("terabox"))
async def cmd_terabox(m: Message):
    await _force_download(m, "terabox")


# ══════════════════════════════════════════════════════════════════════
#  🎯 AUTO-DETECT MAIN DOWNLOAD HANDLER
# ══════════════════════════════════════════════════════════════════════

@dp.message(F.text.regexp(r"https?://\S+"))
async def handle_link(m: Message):
    """Auto-detect platform and download."""
    lang = await get_lang(m.from_user.id)
    link = m.text.strip()
    platform = detect_platform(link)
    loading = await m.answer(t(lang, "loading"))

    # Smart route: try specific route first
    data = await smart_download(link, forced_platform=platform)

    if not data.get("ok"):
        await loading.edit_text(
            t(lang, "download_failed", error=data.get("error", "Unknown"))
        )
        return

    plat = data.get("platform", platform)

    # ═══ TERABOX (multi-file) ═══
    if plat == "terabox":
        files = data.get("files", [])
        if not files:
            await loading.edit_text(t(lang, "terabox_empty"))
            return

        kb = InlineKeyboardBuilder()
        lines = [t(lang, "terabox_files") + "\n"]
        for i, f in enumerate(files[:10], 1):
            lines.append(f"<b>{i}.</b> <code>{f['filename']}</code>")
            kb.button(text=f"⬇️ {f['filename'][:30]}", url=f["downloadUrl"])

        # Stream quality buttons
        for f in files[:3]:
            for quality, stream_url in (f.get("streams") or {}).items():
                kb.button(text=f"🎬 {quality}", url=stream_url)

        kb.adjust(1)
        await loading.edit_text("\n".join(lines), reply_markup=kb.as_markup())
        await inc_downloads(m.from_user.id, "terabox")
        return

    # ═══ EXTRACT MAIN MEDIA ═══
    media_url, is_video = extract_main_media(data)

    if not media_url:
        await loading.edit_text(
            t(lang, "download_failed", error="No media found in response")
        )
        return

    # ═══ SEND ═══
    caption = build_caption(plat, data)
    sent = await send_media(m.chat.id, media_url, caption, is_video=is_video)

    if not sent:
        await loading.edit_text(
            caption + "\n\n" + t(lang, "download_failed_upload")
        )
        return

    await loading.delete()
    await inc_downloads(m.from_user.id, plat)

    # ═══ EXTRA BUTTONS ═══
    extra_kb = build_extra_buttons(data)
    if extra_kb:
        await m.answer(t(lang, "extra_btns"), reply_markup=extra_kb)


# ══════════════════════════════════════════════════════════════════════
#  ADMIN PANEL
# ══════════════════════════════════════════════════════════════════════

def admin_menu(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text=t(lang, "admin_stats"),     callback_data="adm_stats")
    kb.button(text=t(lang, "admin_broadcast"), callback_data="adm_broadcast")
    kb.button(text=t(lang, "admin_users"),     callback_data="adm_users")
    kb.button(text=t(lang, "admin_ban"),       callback_data="adm_ban")
    kb.button(text=t(lang, "admin_unban"),     callback_data="adm_unban")
    kb.button(text=t(lang, "admin_lookup"),    callback_data="adm_lookup")
    kb.button(text="📈 Daily Report",          callback_data="adm_daily")
    kb.button(text="📊 Dashboard",             callback_data="adm_dash")
    kb.adjust(2)
    return kb.as_markup()


def back_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "admin_back"), callback_data="adm_menu")]
    ])


@dp.message(Command("admin"), IsAdmin())
async def cmd_admin(m: Message):
    lang = await get_lang(m.from_user.id)
    text = (
        f"<b>╭━━━━━━━〔 {e('admin')} ADMIN PANEL {e('admin')} 〕━━━━━━━╮</b>\n\n"
        f"  {t(lang, 'admin_welcome')}\n\n"
        f"<b>╰━━━━━━━〔 🅢🅨🅝🅐🅧 🅑🅞🅣🅢 〕━━━━━━━╯</b>"
    )
    await m.answer(text, reply_markup=admin_menu(lang))


@dp.callback_query(F.data == "adm_menu", IsAdmin())
async def cb_adm_menu(c: CallbackQuery):
    lang = await get_lang(c.from_user.id)
    await c.message.edit_text(
        f"<b>🛠 ADMIN PANEL</b>\n\n{t(lang, 'admin_welcome')}",
        reply_markup=admin_menu(lang)
    )
    await c.answer()


@dp.callback_query(F.data == "adm_stats", IsAdmin())
async def cb_adm_stats(c: CallbackQuery):
    lang = await get_lang(c.from_user.id)
    s = await get_stats()
    daily = await get_daily()
    text = (
        f"<b>╭━━━━━━━〔 {e('stats')} ស្ថិតិ {e('stats')} 〕━━━━━━━╮</b>\n\n"
        f"  {e('user')} <b>Total Users:</b> <code>{s['total_users']}</code>\n"
        f"  🚫 <b>Banned:</b> <code>{s['banned']}</code>\n"
        f"  {e('download')} <b>Total Downloads:</b> <code>{s['total_downloads']}</code>\n"
        f"  🟢 <b>Active:</b> <code>{s['total_users'] - s['banned']}</code>\n\n"
        f"  ━━━━ <b>Today ({daily['day']})</b> ━━━━\n"
        f"  👤 New Users: <code>{daily['new_users']}</code>\n"
        f"  ⬇️ Downloads: <code>{daily['downloads']}</code>\n"
        f"  🟢 Active: <code>{daily['active']}</code>\n\n"
        f"<b>╰━━━━━━━〔 🅢🅨🅝🅐🅧 🅑🅞🅣🅢 〕━━━━━━━╯</b>"
    )
    await c.message.edit_text(text, reply_markup=back_kb(lang))
    await c.answer()


@dp.callback_query(F.data == "adm_daily", IsAdmin())
async def cb_adm_daily(c: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="📅 ថ្ងៃនេះ",  callback_data="daily_0")
    kb.button(text="📅 ម្សិលមិញ", callback_data="daily_1")
    kb.button(text="⬅️ ត្រឡប់",   callback_data="adm_menu")
    kb.adjust(2)
    await c.message.edit_text(
        "📈 <b>Daily Report</b>\n\nជ្រើសរើសថ្ងៃ:",
        reply_markup=kb.as_markup()
    )
    await c.answer()


@dp.callback_query(F.data.startswith("daily_"), IsAdmin())
async def cb_daily_send(c: CallbackQuery):
    days_ago = int(c.data.split("_")[1])
    day = (date.today() - timedelta(days=days_ago)).isoformat()
    await send_daily_report(c.message.chat.id, day)
    await c.answer("✅ បានផ្ញើរបាយការណ៍")


@dp.callback_query(F.data == "adm_dash", IsAdmin())
async def cb_adm_dash(c: CallbackQuery):
    await c.answer()
    await cmd_dashboard(c.message)


@dp.callback_query(F.data == "adm_broadcast", IsAdmin())
async def cb_adm_broadcast(c: CallbackQuery, state: FSMContext):
    lang = await get_lang(c.from_user.id)
    await state.set_state(AdminStates.waiting_broadcast)
    await state.update_data(lang=lang)
    await c.message.edit_text(t(lang, "broadcast_prompt"), reply_markup=back_kb(lang))
    await c.answer()


@dp.message(AdminStates.waiting_broadcast)
async def handle_broadcast(m: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "kh")
    await state.clear()

    users = await get_all_users()
    status = await m.answer(t(lang, "broadcast_sending", n=len(users)))

    ok = fail = 0
    for uid in users:
        try:
            await m.copy_to(uid)
            ok += 1
        except Exception:
            fail += 1
        await asyncio.sleep(0.05)

    await status.edit_text(t(lang, "broadcast_done", ok=ok, fail=fail))


@dp.callback_query(F.data == "adm_users", IsAdmin())
async def cb_adm_users(c: CallbackQuery):
    lang = await get_lang(c.from_user.id)
    s = await get_stats()
    text = (
        f"<b>👥 អ្នកប្រើប្រាស់</b>\n\n"
        f"  📊 Total: <code>{s['total_users']}</code>\n"
        f"  🟢 Active: <code>{s['total_users'] - s['banned']}</code>\n"
        f"  🚫 Banned: <code>{s['banned']}</code>\n\n"
        f"ប្រើ <code>/lookup ID</code>"
    )
    await c.message.edit_text(text, reply_markup=back_kb(lang))
    await c.answer()


@dp.callback_query(F.data == "adm_ban", IsAdmin())
async def cb_adm_ban(c: CallbackQuery, state: FSMContext):
    lang = await get_lang(c.from_user.id)
    await state.set_state(AdminStates.waiting_ban_id)
    await state.update_data(lang=lang)
    await c.message.edit_text(t(lang, "ban_prompt"), reply_markup=back_kb(lang))
    await c.answer()


@dp.message(AdminStates.waiting_ban_id, IsAdmin())
async def handle_ban(m: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "kh")
    await state.clear()
    try:
        uid = int(m.text.strip())
    except ValueError:
        await m.answer(t(lang, "invalid_id"))
        return
    await set_ban(uid, True)
    await m.answer(t(lang, "ban_done", uid=uid))


@dp.callback_query(F.data == "adm_unban", IsAdmin())
async def cb_adm_unban(c: CallbackQuery, state: FSMContext):
    lang = await get_lang(c.from_user.id)
    await state.set_state(AdminStates.waiting_unban_id)
    await state.update_data(lang=lang)
    await c.message.edit_text(t(lang, "unban_prompt"), reply_markup=back_kb(lang))
    await c.answer()


@dp.message(AdminStates.waiting_unban_id, IsAdmin())
async def handle_unban(m: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "kh")
    await state.clear()
    try:
        uid = int(m.text.strip())
    except ValueError:
        await m.answer(t(lang, "invalid_id"))
        return
    await set_ban(uid, False)
    await m.answer(t(lang, "unban_done", uid=uid))


@dp.callback_query(F.data == "adm_lookup", IsAdmin())
async def cb_adm_lookup(c: CallbackQuery, state: FSMContext):
    lang = await get_lang(c.from_user.id)
    await state.set_state(AdminStates.waiting_lookup_id)
    await state.update_data(lang=lang)
    await c.message.edit_text(t(lang, "lookup_prompt"), reply_markup=back_kb(lang))
    await c.answer()


@dp.message(AdminStates.waiting_lookup_id, IsAdmin())
async def handle_lookup(m: Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "kh")
    await state.clear()
    try:
        uid = int(m.text.strip())
    except ValueError:
        await m.answer(t(lang, "invalid_id"))
        return
    u = await get_user(uid)
    if not u:
        await m.answer(t(lang, "not_found"))
        return
    text = (
        f"<b>🔍 User Info</b>\n\n"
        f"  🆔 <b>ID:</b> <code>{u['user_id']}</code>\n"
        f"  👤 <b>Name:</b> {u['first_name'] or 'N/A'}\n"
        f"  🔗 <b>Username:</b> @{u['username'] or 'N/A'}\n"
        f"  🌐 <b>Lang:</b> <code>{u['lang']}</code>\n"
        f"  📅 <b>Joined:</b> <code>{u['joined_at']}</code>\n"
        f"  ⬇️ <b>Downloads:</b> <code>{u['downloads']}</code>\n"
        f"  🎁 <b>Bonus:</b> <code>{u['bonus_downloads']}</code>\n"
        f"  {'🚫 <b>BANNED</b>' if u['is_banned'] else '✅ <b>Active</b>'}"
    )
    await m.answer(text)


@dp.message(Command("cancel"), IsAdmin())
async def cmd_cancel(m: Message, state: FSMContext):
    lang = await get_lang(m.from_user.id)
    await state.clear()
    await m.answer(t(lang, "cancel"), reply_markup=admin_menu(lang))


# ══════════════════════════════════════════════════════════════════════
#  BRANDING COMMANDS
# ══════════════════════════════════════════════════════════════════════

@dp.message(Command("setbrand"), IsAdmin())
async def cmd_setbrand(m: Message):
    parts = m.text.split(maxsplit=2)
    if len(parts) < 3:
        keys = "\n".join(f"  • <code>{k}</code>" for k in BRAND_DEFAULTS.keys())
        await m.answer(
            f"<b>🎨 របៀបប្រើ:</b> <code>/setbrand KEY VALUE</code>\n\n"
            f"<b>Keys:</b>\n{keys}"
        )
        return
    key, value = parts[1], parts[2]
    try:
        await bset(key, value)
        await m.answer(f"✅ <b>បានកំណត់ <code>{key}</code> =</b> <code>{value}</code>")
    except ValueError as ex:
        await m.answer(f"❌ {ex}")


@dp.message(Command("brandinfo"), IsAdmin())
async def cmd_brandinfo(m: Message):
    lines = ["<b>🎨 Custom Branding (Current)</b>\n"]
    for k in BRAND_DEFAULTS.keys():
        v = bget(k)
        lines.append(f"  • <code>{k}</code> = <code>{str(v)[:60]}</code>")
    await m.answer("\n".join(lines))


@dp.message(Command("resetbrand"), IsAdmin())
async def cmd_resetbrand(m: Message):
    await breset()
    await m.answer("✅ <b>Branding ត្រូវបាន Reset ទៅ Default</b>")


# ══════════════════════════════════════════════════════════════════════
#  ANALYTICS DASHBOARD
# ══════════════════════════════════════════════════════════════════════

@dp.message(Command("dashboard"), IsAdmin())
async def cmd_dashboard(m: Message):
    loading = await m.answer("📊 <b>កំពុងបង្កើត Dashboard...</b>")
    data = await build_dashboard_data()
    days_data = data["days"]

    total_dl = sum(d["downloads"] for d in days_data)
    total_nu = sum(d["new_users"] for d in days_data)
    total_au = sum(d["active"] for d in days_data)

    summary = (
        f"{brand_header('📊 <i>ANALYTICS DASHBOARD</i> 📊')}\n"
        f"  📅 <b>Last {ANALYTICS_DAYS} days:</b>\n"
        f"  ├ ⬇️ Downloads: <code>{total_dl}</code>\n"
        f"  ├ 👤 New Users: <code>{total_nu}</code>\n"
        f"  └ 🟢 Active: <code>{total_au}</code>\n\n"
        f"  ━━━━━━━━━━━━━━━━━━\n"
        f"  🌐 <b>All-time Totals:</b>\n"
        f"  ├ 👥 Users: <code>{data['totals']['total_users']}</code>\n"
        f"  ├ ⬇️ Downloads: <code>{data['totals']['total_downloads']}</code>\n"
        f"  ├ 🚫 Banned: <code>{data['totals']['banned']}</code>\n"
        f"  └ 🎯 Referrals: <code>{data['referral_total']}</code>\n"
        f"{brand_footer()}"
    )
    await loading.edit_text(summary)

    try:
        await m.answer_photo(
            BufferedInputFile(make_downloads_chart(days_data), "downloads.png"),
            caption="📊 <b>Downloads per Day</b>"
        )
    except Exception as ex:
        await m.answer(f"⚠️ Chart 1 failed: {ex}")

    try:
        await m.answer_photo(
            BufferedInputFile(make_users_chart(days_data), "users.png"),
            caption="👥 <b>New Users per Day</b>"
        )
    except Exception as ex:
        await m.answer(f"⚠️ Chart 2 failed: {ex}")

    try:
        await m.answer_photo(
            BufferedInputFile(make_platform_chart(data["platforms"]), "platforms.png"),
            caption="🎯 <b>Platform Distribution</b>"
        )
    except Exception as ex:
        await m.answer(f"⚠️ Chart 3 failed: {ex}")

    if data["top_users"]:
        lines = [f"{brand_header('🏆 <i>TOP USERS</i> 🏆')}\n"]
        for i, u in enumerate(data["top_users"], 1):
            name = u["first_name"] or "Unknown"
            lines.append(
                f"  <b>{i}.</b> <code>{u['user_id']}</code> — {name} "
                f"⬇️ <code>{u['downloads']}</code>"
            )
        lines.append(brand_footer())
        await m.answer("\n".join(lines))


@dp.message(Command("dashmenu"), IsAdmin())
async def cmd_dashmenu(m: Message):
    kb = InlineKeyboardBuilder()
    kb.button(text="📈 Downloads Chart", callback_data="dash_downloads")
    kb.button(text="👥 Users Chart", callback_data="dash_users")
    kb.button(text="🎯 Platforms", callback_data="dash_platforms")
    kb.button(text="🏆 Top Users", callback_data="dash_top")
    kb.button(text="📊 Full Dashboard", callback_data="dash_full")
    kb.adjust(2)
    await m.answer(
        f"{brand_header('📊 <i>DASHBOARD MENU</i> 📊')}\n"
        f"  ជ្រើសរើសមុខងារខាងក្រោម:\n"
        f"{brand_footer()}",
        reply_markup=kb.as_markup()
    )


@dp.callback_query(F.data == "dash_downloads", IsAdmin())
async def cb_dash_downloads(c: CallbackQuery):
    loading = await c.message.answer("📊 កំពុងបង្កើត...")
    data = await build_dashboard_data()
    await loading.delete()
    await c.message.answer_photo(
        BufferedInputFile(make_downloads_chart(data["days"]), "downloads.png"),
        caption="📊 <b>Downloads per Day</b>"
    )
    await c.answer()


@dp.callback_query(F.data == "dash_users", IsAdmin())
async def cb_dash_users(c: CallbackQuery):
    loading = await c.message.answer("📊 កំពុងបង្កើត...")
    data = await build_dashboard_data()
    await loading.delete()
    await c.message.answer_photo(
        BufferedInputFile(make_users_chart(data["days"]), "users.png"),
        caption="👥 <b>New Users per Day</b>"
    )
    await c.answer()


@dp.callback_query(F.data == "dash_platforms", IsAdmin())
async def cb_dash_platforms(c: CallbackQuery):
    loading = await c.message.answer("📊 កំពុងបង្កើត...")
    data = await build_dashboard_data()
    await loading.delete()
    await c.message.answer_photo(
        BufferedInputFile(make_platform_chart(data["platforms"]), "platforms.png"),
        caption="🎯 <b>Platform Distribution</b>"
    )
    await c.answer()


@dp.callback_query(F.data == "dash_top", IsAdmin())
async def cb_dash_top(c: CallbackQuery):
    top = await get_top_users(limit=ANALYTICS_TOP_USERS)
    if not top:
        await c.answer("មិនទាន់មានទិន្នន័យ")
        return
    lines = [f"{brand_header('🏆 <i>TOP USERS</i> 🏆')}\n"]
    for i, u in enumerate(top, 1):
        name = u["first_name"] or "Unknown"
        lines.append(
            f"  <b>{i}.</b> <code>{u['user_id']}</code> — {name} "
            f"⬇️ <code>{u['downloads']}</code>"
        )
    lines.append(brand_footer())
    await c.message.answer("\n".join(lines))
    await c.answer()


@dp.callback_query(F.data == "dash_full", IsAdmin())
async def cb_dash_full(c: CallbackQuery):
    await c.answer()
    await cmd_dashboard(c.message)


# ══════════════════════════════════════════════════════════════════════
#  REFERRAL ADMIN
# ══════════════════════════════════════════════════════════════════════

@dp.message(Command("grantref"), IsAdmin())
async def cmd_grantref(m: Message):
    parts = m.text.split()
    if len(parts) < 3:
        await m.answer("Usage: <code>/grantref USER_ID COUNT</code>")
        return
    try:
        uid, cnt = int(parts[1]), int(parts[2])
    except ValueError:
        await m.answer("❌ Invalid arguments")
        return
    await add_bonus_downloads(uid, cnt * REFERRAL_BONUS_DOWNLOADS)
    await m.answer(
        f"✅ Granted <code>{cnt * REFERRAL_BONUS_DOWNLOADS}</code> bonus downloads "
        f"to <code>{uid}</code>"
    )


# ══════════════════════════════════════════════════════════════════════
#  ROUTES INFO COMMAND  (for admins)
# ══════════════════════════════════════════════════════════════════════

@dp.message(Command("routes"), IsAdmin())
async def cmd_routes(m: Message):
    lines = [f"{brand_header('🔌 <i>API ROUTES</i> 🔌')}\n"]
    for i, (key, cfg) in enumerate(ROUTES.items(), 1):
        icon = PLATFORM_ICON.get(key, "📦")
        lines.append(
            f"  <b>{i}.</b> {icon} <code>{cfg['path']:12s}</code> "
            f"param: <code>{cfg['param']}</code>"
        )
    lines.append(f"\n  🌐 <b>Base:</b> <code>{BASE_URL}</code>")
    lines.append(brand_footer())
    await m.answer("\n".join(lines))


# ══════════════════════════════════════════════════════════════════════
#  FALLBACK
# ══════════════════════════════════════════════════════════════════════

@dp.message()
async def fallback(m: Message):
    lang = await get_lang(m.from_user.id)
    await m.answer(t(lang, "send_link"))


# ══════════════════════════════════════════════════════════════════════
#  STARTUP / SHUTDOWN
# ══════════════════════════════════════════════════════════════════════

async def on_startup():
    logger.info("╔══════════════════════════════════════════╗")
    logger.info("║  🚀 Bot Starting...                      ║")
    logger.info("╚══════════════════════════════════════════╝")

    await init_db()
    logger.info("✅ Database initialized")

    await load_branding()
    logger.info(f"✅ Branding loaded (brand={bget('brand_name')})")

    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("✅ Webhook cleared")

    me = await bot.get_me()
    logger.info(f"🤖 Bot: @{me.username}")
    logger.info(f"👑 Admins: {ADMIN_IDS}")
    logger.info(f"📢 FSub channels: {len(FORCE_CHANNELS)}")
    logger.info(f"📊 Stats channel: {STATS_CHANNEL_ID}")
    logger.info(f"🎨 Premium emoji: {'ON' if USE_PREMIUM_EMOJI else 'OFF'}")
    logger.info(f"🌐 Default lang: {DEFAULT_LANG}")
    logger.info(f"🔌 API Base: {BASE_URL}")
    logger.info(f"📡 Routes: {len(ROUTES)} loaded")
    for i, (name, cfg) in enumerate(ROUTES.items(), 1):
        logger.info(f"   {i}. {name:10s} → {cfg['path']:12s} (param: {cfg['param']})")
    logger.info("═" * 46)


async def on_shutdown():
    logger.info("🛑 Bot shutting down...")
    await bot.session.close()
    logger.info("✅ Session closed")


async def main():
    await on_startup()
    scheduler_task = asyncio.create_task(daily_scheduler())
    logger.info("⏰ Daily scheduler started")
    try:
        await dp.start_polling(bot)
    finally:
        scheduler_task.cancel()
        await on_shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("👋 Bot stopped by user")
    except Exception as ex:
        logger.exception(f"💥 Fatal error: {ex}")
        raise