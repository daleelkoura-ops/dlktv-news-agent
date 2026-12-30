"""Chooses the library image that fits a story.

The library is assets/categories/<folder>/ and its list is assets/categories/index.csv.
1) Gemini, while writing the story, proposes up to 3 fitting images (or none).
2) If it gave no answer at all, the Arabic keywords of index.csv are compared with the story.
3) If nothing fits, no library image is used: a wrong photo is worse than a neutral background."""
import csv
import functools

from . import config
from .dedupe import keywords as words_of

LIBRARY = config.ASSETS_DIR / "categories"
FOLDERS = {"سياسة": "politics", "أمن": "security", "اقتصاد": "economy", "محليات": "local",
           "رياضة": "sports", "صحة": "health", "طقس": "weather", "منوعات": "misc"}

# Too general to choose an image on their own (used only by the keyword backup).
WEAK = words_of("أسعار بيروت طريق طرقات حادث أمن سير مباراة بطولة زيارة لقاء بيان كلمة قرار اجتماع لجنة قرى جبل بحر "
                "صيف شتاء سياحة رياضة طوارئ تحقيق أخبار إعلام عاجل منوعات صباح شباب طلاب عائلة وطن حدود سوق ساحل "
                "قلب علاج فحص وقاية تجارة أعياد موسم فوز نهائي لقب بطل سباق رحلات خدمة تطبيقات أهالي احتفال صيانة حفر رؤية "
                "كأس صندوق حوار اتفاق قانون صحة مسؤولين")

# The only images allowed for news outside Lebanon: nothing in them shows a Lebanese place, force or flag.
NEUTRAL = {"politics_05_meeting-table", "politics_06_microphones", "politics_08_handshake", "politics_10_documents",
           "economy_01_money-exchange", "health_03_doctor", "health_05_medicine", "health_06_laboratory", "health_07_vaccine",
           "health_08_blood-pressure", "sports_01_basketball", "sports_06_volleyball", "sports_07_swimming",
           "sports_09_trophy", "misc_05_technology", "misc_06_smartphone"}


@functools.lru_cache(maxsize=1)
def library():
    """{image id: row of index.csv + 'path'}, only for files that really exist."""
    index = LIBRARY / "index.csv"
    if not index.exists():
        return {}
    out = {}
    with open(index, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            path = LIBRARY / (row.get("folder") or "") / (row.get("filename") or "")
            if row.get("filename") and path.is_file():
                out[path.stem] = {**row, "path": path}
    return out


def prompt_list():
    """The library as text for Gemini."""
    return "\n".join(f"{i}: {r['description']}" for i, r in library().items()) or "(no images)"


def clean_ids(value):
    """What Gemini answered -> valid ids. None = it did not answer; [] = it said that nothing fits."""
    if isinstance(value, str):
        value = [value] if value.strip() else []
    if not isinstance(value, list):
        return None
    ids = [str(v).strip().removesuffix(".jpg") for v in value]
    valid = [i for i in dict.fromkeys(ids) if i in library()][:3]
    return None if ids and not valid else valid


def by_keywords(story):
    """Backup: same category, and at least one specific keyword of the image in the headline."""
    folder = FOLDERS.get(story.get("category"))
    title, text = words_of(story["title"]), words_of(story["title"] + " " + story.get("caption", ""))
    scored = []
    for i, row in library().items():
        if row["folder"] != folder:
            continue
        score = 0
        for phrase in row["keywords_ar"].split("،"):
            w = words_of(phrase)
            if w and not w <= WEAK and w <= text:
                score += (3 if w <= title else 1) * len(w)
        if score >= 3:
            scored.append((score, i))
    return [i for _, i in sorted(scored, key=lambda s: -s[0])[:3]]


def choose(story, sent=()):
    """Image id for this story, or None. Among the fitting ones, avoids those used recently."""
    ids = story.get("image_ids")
    if ids is None:
        ids = by_keywords(story)
    ids = [i for i in ids if i in library() and (not story.get("abroad") or i in NEUTRAL)]
    if not ids:
        return None
    last_used = {s["image"]: n for n, s in enumerate(sent) if s.get("image")}
    return min(ids, key=lambda i: last_used.get(i, -1))   # first never-used one, else the one used longest ago


def path_of(image_id):
    return library()[image_id]["path"]
