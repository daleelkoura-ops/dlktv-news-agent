"""DLKTV News Agent — settings. Edit this file to add/remove sources or change the schedule."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent
STATE_FILE = ROOT / "state" / "state.json"
OUTPUT_DIR = ROOT / "output"
ASSETS_DIR = ROOT / "assets"

# ---- Sources ---------------------------------------------------------------
# "outlet" is the name shown to the team; two items from the same outlet count as ONE source.
RSS_SOURCES = [
    {"outlet": "LBCI", "url": "https://www.lbcgroup.tv/Rss/latest-news/ar"},
    {"outlet": "النهار", "url": "https://www.annahar.com/rss"},
    {"outlet": "المنار", "url": "https://www.almanar.com.lb/rss"},
    {"outlet": "IMLebanon", "url": "https://www.imlebanon.org/feed/"},
    {"outlet": "جنوبية", "url": "https://janoubia.com/feed/"},
]
TELEGRAM_SOURCES = [
    {"outlet": "الوكالة الوطنية", "channel": "nna_leb"},
    {"outlet": "LBCI", "channel": "LBCI_News"},
    {"outlet": "MTV", "channel": "mtvlebanonnews"},
    {"outlet": "الجديد", "channel": "aljadeed_news"},
    {"outlet": "الأخبار", "channel": "alakhbar_news"},
    {"outlet": "ليبانون ديبايت", "channel": "lebanondebate"},
    {"outlet": "المنار", "channel": "almanarnews"},
]

# ---- Schedule (Beirut time) -----------------------------------------------
TIMEZONE = "Asia/Beirut"
BATCH_HOURS = []                   # e.g. [8, 13, 19] for morning/noon/evening roundups; [] = off
STORIES_PER_BATCH = 6              # used by roundups and by "Send a batch now"
CONTINUOUS = True                  # every 15-minute check: send the most important NEW stories
STORIES_PER_CHECK = 2              # at most this many per check
DAILY_MAX = 60                     # at most this many per day (breaking news is always sent)
QUIET_HOURS = (0, 7)               # 00:00–07:00 Beirut: only breaking news
FRESH_HOURS = 6                    # only consider news from the last 6 hours
MAX_ITEM_AGE_HOURS = 12            # ignore items older than this
BREAKING_MARKERS = ["عاجل", "🔴", "⭕", "‼️"]

# ---- Branding ----------------------------------------------------------------
WHATSAPP_NUMBER = "71 897 339"
WEBSITE = "www.dlktv.org"
DEFAULT_HASHTAGS = ["#لبنان", "#DLKTV"]
SHOW_SOURCE_LINE = False           # True = add «المصدر: ...» under the caption

# ---- Services (keys come from .env locally, or GitHub Secrets online) -------
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODELS = [m for m in [os.getenv("GEMINI_MODEL", "").strip(),
                             "gemini-2.5-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-3-flash-preview",
                             "gemini-3.5-flash-lite", "gemini-flash-lite-latest", "gemini-flash-latest",
                             "gemini-3.7-flash", "gemini-3.8-flash", "gemma-4-31b-it"] if m]
# Free Gemini models are often "busy"; the agent tries them in this order and moves on at once.
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()
# The team group «Dlktv - غرفة الأخبار». When set, news goes here instead of the TELEGRAM_CHAT_ID secret.
# Set it to "" to send to the secret's chat again (e.g. a private test chat).
TEAM_CHAT_ID = "-5528471379"
if TEAM_CHAT_ID:
    TELEGRAM_CHAT_ID = TEAM_CHAT_ID
IMAGE_PROVIDER = os.getenv("IMAGE_PROVIDER", "pollinations").strip()   # pollinations | none

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36"
