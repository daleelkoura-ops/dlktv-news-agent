"""Draws the 4:5 DLKTV post (1080x1350) from the HTML template, with an illustrative background image.
Two looks: the normal white template, and a red template for breaking news (عاجل)."""
import base64
import html
import random
import re
import time
import urllib.parse

import requests

from . import config

W, H = 1080, 1350

FALLBACK_COLORS = {
    "سياسة": ("#3a1418", "#7d1f27"), "أمن": ("#1b1d22", "#4a4f57"), "اقتصاد": ("#0f3d22", "#2f7a4a"),
    "محليات": ("#123247", "#2f6f8f"), "رياضة": ("#173d14", "#4f8f2a"), "صحة": ("#0e3b3b", "#2a8a85"),
    "طقس": ("#1b3552", "#5b8fc4"), "منوعات": ("#3b2a12", "#8a6a2a"),
}

CATEGORY_PHOTOS = {"سياسة": "politics", "أمن": "security", "اقتصاد": "economy", "محليات": "local",
                   "رياضة": "sports", "صحة": "health", "طقس": "weather", "منوعات": "misc"}


def team_photo(category):
    """Random image from the team's own folder for this category (assets/categories/<name>/), if any."""
    folder = config.ASSETS_DIR / "categories" / CATEGORY_PHOTOS.get(category, "misc")
    files = [p for p in folder.glob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")] if folder.is_dir() else []
    if not files:
        return None
    p = random.choice(files)
    mime = "image/png" if p.suffix.lower() == ".png" else "image/webp" if p.suffix.lower() == ".webp" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def category_photo(category):
    """Fixed illustrative photo per category (assets/categories), used when no AI image is available."""
    path = config.ASSETS_DIR / "categories" / (CATEGORY_PHOTOS.get(category, "misc") + ".jpg")
    if path.exists():
        return "data:image/jpeg;base64," + base64.b64encode(path.read_bytes()).decode()
    return None


# Colours per look:  page bg, headline, caption, accent line, footer bg, footer top line, logo box bg, logo box text, logo TV, tag bg, tag text
THEMES = {
    "normal":   dict(page="#ffffff", title_color="#141414", caption="#4a4a4a", accent="#a51c24", footer="#0f3d22",
                     footer_line="#a51c24", dlk_bg="#a51c24", dlk_fg="#ffffff", tv="#11612f", tag_bg="#a51c24", tag_fg="#ffffff"),
    "breaking": dict(page="linear-gradient(180deg,#b3121b 0%,#7a0c12 100%)", title_color="#ffffff", caption="rgba(255,255,255,.88)",
                     accent="#ffffff", footer="#3d0609", footer_line="#ffffff", dlk_bg="#ffffff", dlk_fg="#b3121b",
                     tv="#ffffff", tag_bg="#ffffff", tag_fg="#b3121b"),
}

TEMPLATE = """<!DOCTYPE html><html lang="ar"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@600;700;800;900&family=Poppins:wght@700;800&display=block" rel="stylesheet">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;background:{page};position:relative;overflow:hidden;font-family:'Cairo',sans-serif}}
.logo{{position:absolute;left:34px;top:30px;display:flex;align-items:center;font-family:'Poppins',sans-serif;font-weight:800}}
.logo .dlk{{background:{dlk_bg};color:{dlk_fg};font-size:34px;letter-spacing:1px;padding:8px 16px;line-height:44px}}
.logo .tv{{color:{tv};font-size:30px;margin-left:12px}}
.photo{{position:absolute;left:0;top:120px;width:{W}px;height:600px;background:{bg};background-size:cover;background-position:top center}}
.photo::after{{content:"";position:absolute;inset:auto 0 0 0;height:120px;background:linear-gradient(transparent,rgba(0,0,0,.28))}}
.stripes{{position:absolute;left:0;top:120px;height:600px;display:flex;z-index:2}}
.stripes i{{display:block;height:100%}}
.badge{{position:absolute;left:110px;bottom:16px;background:rgba(0,0,0,.45);color:#fff;font-size:17px;padding:2px 12px;border-radius:4px;z-index:2}}
.fallback-word{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:rgba(255,255,255,.12);font-size:230px;font-weight:900}}
.tag{{position:absolute;right:68px;top:690px;z-index:3;display:flex;align-items:center;gap:12px;background:{tag_bg};color:{tag_fg};
      font-weight:900;font-size:{tag_size}px;padding:2px 28px;line-height:58px;box-shadow:0 6px 18px rgba(0,0,0,.25)}}
.dot{{width:16px;height:16px;border-radius:50%;background:{tag_fg};box-shadow:0 0 0 6px {dot_ring}}}
.text{{position:absolute;right:68px;left:68px;top:780px;bottom:122px;direction:rtl;text-align:right;display:flex;flex-direction:column}}
.title{{color:{title_color};font-weight:900;font-size:{title_size}px;line-height:1.3}}
.accent{{width:90px;height:6px;background:{accent};margin:22px 0 18px auto;flex:none}}
.caption{{color:{caption};font-weight:600;font-size:33px;line-height:1.55;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.footer{{position:absolute;left:0;bottom:0;width:{W}px;height:96px;background:{footer};border-top:6px solid {footer_line};
         display:flex;align-items:center;justify-content:space-between;padding:0 48px;color:#fff}}
.footer .wa{{display:flex;align-items:center;gap:12px;font-family:'Poppins',sans-serif;font-weight:700;font-size:27px}}
.footer .site{{font-family:'Poppins',sans-serif;font-weight:800;font-size:29px}}
</style></head><body>
<div class="logo"><span class="dlk">DLK</span><span class="tv">TV</span></div>
<div class="photo">{fallback_word}</div>{badge}
<div class="stripes"><i style="width:13px;background:#111"></i><i style="width:25px;background:#11612f"></i><i style="width:26px;background:#fff"></i><i style="width:26px;background:#a51c24"></i></div>
<div class="tag">{dot}{tag}</div>
<div class="text">
 <div class="title">{title}</div>
 {caption_block}
</div>
<div class="footer">
 <div class="wa"><svg width="34" height="34" viewBox="0 0 24 24" fill="#fff"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.9 11.9 0 0 0 4.6 4c1.7.7 2.3.8 3.2.7a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.2-.2-.5-.3z"/></svg>{whatsapp}</div>
 <div class="site">{website}</div>
</div></body></html>"""


def ai_background(prompt, seed):
    """Free illustrative image. Returns a data URI, or None if the service doesn't answer."""
    if config.IMAGE_PROVIDER != "pollinations" or not prompt:
        return None
    full = prompt + ", no people, no text, no logos, editorial news background, high detail"
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(full)
    for attempt in range(3):  # the free service limits fast repeated requests: wait and retry
        try:
            r = requests.get(url, params={"width": 1080, "height": 700, "nologo": "true", "seed": seed, "model": "flux"},
                             headers={"User-Agent": config.USER_AGENT}, timeout=90)
            if r.ok and r.headers.get("content-type", "").startswith("image") and len(r.content) > 5000:
                return "data:image/jpeg;base64," + base64.b64encode(r.content).decode()
        except Exception:
            pass
        time.sleep(15)
    return None


def caption_line(caption):
    """First sentence of the caption, for the line under the headline."""
    text = re.sub(r"^\(.*?\)\s*", "", caption or "").strip()
    first = re.split(r"(?<=[.!؟?])\s", text)[0]
    return first[:170]


def build_html(story, bg_uri):
    theme = THEMES["breaking" if story["breaking"] else "normal"]
    title = story["title"]
    n = len(title)
    title_size = 68 if n <= 45 else 60 if n <= 65 else 52 if n <= 90 else 46
    if story["breaking"]:
        tag, dot = "عاجل", '<span class="dot"></span>'
    else:
        tag, dot = story["category"], ""
    if bg_uri:
        bg, fallback_word = f"url('{bg_uri}')", ""
        badge = '<div class="badge" style="top:672px;bottom:auto">صورة تعبيرية</div>'
    else:
        c1, c2 = FALLBACK_COLORS.get(story["category"], FALLBACK_COLORS["منوعات"])
        bg = f"linear-gradient(135deg,{c1},{c2})"
        fallback_word = f'<div class="fallback-word">{html.escape(story["category"])}</div>'
        badge = ""
    cap = caption_line(story.get("caption", ""))
    caption_block = f'<div class="accent"></div><div class="caption">{html.escape(cap)}</div>' if cap else ""
    return TEMPLATE.format(W=W, H=H, bg=bg, tag=html.escape(tag), dot=dot, tag_size=36,
                           dot_ring="rgba(179,18,27,.25)", title=html.escape(title), title_size=title_size,
                           fallback_word=fallback_word, badge=badge, caption_block=caption_block,
                           whatsapp=html.escape(config.WHATSAPP_NUMBER), website=html.escape(config.WEBSITE), **theme)


class Designer:
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        try:
            self._browser = self._pw.chromium.launch()
        except Exception:  # no bundled Chromium: use the installed Edge/Chrome
            try:
                self._browser = self._pw.chromium.launch(channel="msedge")
            except Exception:
                self._browser = self._pw.chromium.launch(channel="chrome")
        self._page = self._browser.new_page(viewport={"width": W, "height": H})
        return self

    def render(self, story, out_path, seed=1):
        # 1) the team's own images for this category  2) a free AI image  3) the backup category photo
        bg = team_photo(story.get("category")) or ai_background(story.get("image_prompt", ""), seed)
        page_bg = bg or category_photo(story.get("category"))
        self._page.set_content(build_html(story, page_bg), wait_until="networkidle", timeout=60000)
        self._page.evaluate("document.fonts.ready")
        self._page.wait_for_timeout(300)
        # fit the text block: shrink the headline, then drop the caption if still too long
        self._page.evaluate("""() => {
            const box = document.querySelector('.text'), t = document.querySelector('.title');
            const over = () => box.scrollHeight > box.clientHeight + 1;
            let s = parseFloat(getComputedStyle(t).fontSize);
            while (over() && s > 40) { s -= 2; t.style.fontSize = s + 'px'; }
            if (over()) { const c = document.querySelector('.caption'); if (c) c.style.webkitLineClamp = 1; }
            if (over()) { document.querySelectorAll('.caption,.accent').forEach(e => e.remove()); }
            while (over() && s > 30) { s -= 2; t.style.fontSize = s + 'px'; }
        }""")
        self._page.screenshot(path=str(out_path), type="png")
        return bool(bg)

    def __exit__(self, *a):
        self._browser.close()
        self._pw.stop()
