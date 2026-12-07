"""Collects news items from RSS feeds and public Telegram channels."""
import hashlib
import re
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

import feedparser
import requests
from bs4 import BeautifulSoup

from . import config

HEADERS = {"User-Agent": config.USER_AGENT}


def _id(*parts):
    return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:16]


def _clean(text, limit=600):
    text = BeautifulSoup(text or "", "html.parser").get_text(" ")
    text = re.sub(r"https?://\S+", "", text)
    # IFTTT-style timestamps ("December 7, 2026 at 07:57AM") and channel hashtags (#LBCI)
    text = re.sub(r"[A-Z][a-z]+ \d{1,2}, \d{4} at \d{1,2}:\d{2}\s?[AP]M", "", text)
    text = re.sub(r"#[A-Za-z_]+\w*", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit]


def _parse_date(entry):
    for key in ("published", "updated"):
        val = entry.get(key)
        if not val:
            continue
        try:
            d = parsedate_to_datetime(val)
        except Exception:
            try:
                d = datetime.fromisoformat(val)
            except Exception:
                continue
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc)


def _rss_image(entry):
    for m in entry.get("media_content", []) or []:
        if m.get("url"):
            return m["url"]
    for e in entry.get("enclosures", []) or []:
        if (e.get("type") or "").startswith("image") and e.get("href"):
            return e["href"]
    img = BeautifulSoup(entry.get("summary", "") or "", "html.parser").find("img")
    return img.get("src") if img else ""


def fetch_rss(src):
    r = requests.get(src["url"], headers=HEADERS, timeout=20)
    r.raise_for_status()
    items = []
    for e in feedparser.parse(r.content).entries:
        title = _clean(e.get("title", ""), 300)
        if not title:
            continue
        items.append({
            "id": _id(src["outlet"], e.get("link", ""), title),
            "outlet": src["outlet"],
            "title": title,
            "text": _clean(e.get("summary", "")),
            "url": e.get("link", ""),
            "image": _rss_image(e),
            "published": _parse_date(e).astimezone(timezone.utc).isoformat(),
        })
    return items


def fetch_telegram(src):
    r = requests.get(f"https://t.me/s/{src['channel']}", headers=HEADERS, timeout=20)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    items = []
    for msg in soup.select(".tgme_widget_message"):
        body = msg.select_one(".tgme_widget_message_text")
        if not body:
            continue
        text = _clean(body.get_text("\n"), 800)
        if len(text) < 25:
            continue
        post = msg.get("data-post", "")
        t = msg.select_one("time")
        try:
            published = datetime.fromisoformat(t.get("datetime")).astimezone(timezone.utc).isoformat()
        except Exception:
            published = datetime.now(timezone.utc).isoformat()
        image = ""
        photo = msg.select_one(".tgme_widget_message_photo_wrap")
        if photo:
            m = re.search(r"url\('([^']+)'\)", photo.get("style", ""))
            image = m.group(1) if m else ""
        first_line = text.split(". ")[0][:200]
        items.append({
            "id": _id(src["outlet"], post),
            "outlet": src["outlet"],
            "title": first_line,
            "text": text,
            "url": f"https://t.me/{post}" if post else "",
            "image": image,
            "published": published,
        })
    return items


def collect():
    """Returns (items, errors). Items newer than MAX_ITEM_AGE_HOURS only."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=config.MAX_ITEM_AGE_HOURS)
    items, errors = [], []
    jobs = [(fetch_rss, s, s["url"]) for s in config.RSS_SOURCES] + \
           [(fetch_telegram, s, "t.me/" + s["channel"]) for s in config.TELEGRAM_SOURCES]
    for fn, src, label in jobs:
        try:
            got = fn(src)
            if not got:
                errors.append(f"{src['outlet']} ({label}): لا أخبار")
            items.extend(got)
        except Exception as ex:
            errors.append(f"{src['outlet']} ({label}): {type(ex).__name__}")
    fresh = []
    for it in items:
        try:
            if datetime.fromisoformat(it["published"]) >= cutoff:
                fresh.append(it)
        except Exception:
            fresh.append(it)
    return fresh, errors


def is_breaking(item):
    head = (item["title"] + " " + item["text"][:80])
    return any(m in head for m in config.BREAKING_MARKERS)
