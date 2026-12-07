"""Meta-safe filter: drops any news item (and any written story) that mentions a blocked word.
Edit the two lists below to add or remove words. Matching ignores Arabic diacritics (تشكيل),
hamza/alef forms (أ إ آ ا), ة/ه and ى/ي, and upper/lower case in English."""
import re

# Blocked anywhere inside the text (also catches forms like «لحزب الله», «الجرائم», «مقتله»)
BLOCKED_ANYWHERE = [
    # Hezbollah and its figures / wording (Meta: Dangerous Organizations policy)
    "حزب الله", "حزبالله", "hezbollah", "hizbollah", "hizbullah", "hizballah",
    "المقاومة الإسلامية", "نصرالله", "نصر الله", "نعيم قاسم",
    # Other organizations Meta restricts
    "الجهاد الإسلامي", "داعش", "isis", "تنظيم الدولة", "تنظيم القاعدة", "جبهة النصرة", "هيئة تحرير الشام",
    "الحوثي", "أنصار الله", "الحرس الثوري", "irgc", "hamas",
    # Crime and graphic violence (Meta: violent & graphic content)
    "جريم", "جرائم", "crime", "قتل", "قتيل", "قتلى", "مجزر", "ذبح", "جثة", "جثث", "اغتصاب", "تحرش", "انتحار",
    "murder", "massacre",
]

# Blocked only as a whole word (to avoid hitting other words, e.g. «حماسة» = enthusiasm)
BLOCKED_WORDS = [
    "حماس", "المقاومة", "مقاومة", "شهيد", "شهداء", "الشهيد", "الشهداء", "استشهاد", "استشهد",
]

_DIAC = re.compile(r"[ً-ْٰـ]")
_AR_PREFIX = r"(?:و|ف|ب|ل|ك|ال|وال|بال|فال|لل)?"


def _norm(text):
    t = _DIAC.sub("", text or "").lower()
    t = re.sub("[أإآٱ]", "ا", t)
    return t.replace("ة", "ه").replace("ى", "ي")


_ANY = [_norm(w) for w in BLOCKED_ANYWHERE]
_WORD_RE = re.compile(
    r"(?<![؀-ۿ])" + _AR_PREFIX + "(?:" + "|".join(re.escape(_norm(w)) for w in BLOCKED_WORDS) + r")(?![؀-ۿ])")


def blocked_reason(text):
    """Returns the blocked word found, or None."""
    t = _norm(text)
    for w in _ANY:
        if w in t:
            return w
    m = _WORD_RE.search(t)
    return m.group(0) if m else None


def is_blocked_item(item):
    return blocked_reason(item.get("title", "") + " " + item.get("text", "")) is not None


def is_blocked_story(story):
    return blocked_reason(" ".join([story.get("title", ""), story.get("caption", "")] + story.get("hashtags", []))) is not None
