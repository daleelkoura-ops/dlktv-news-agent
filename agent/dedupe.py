"""Hard duplicate guard: a story is dropped if it is about the same thing as one already sent (last 48 h)
or as another story in the same run. Works on Arabic words, independent of the AI."""
import re

_DIACRITICS = re.compile(r"[ً-ْـ]")
STOP = set("في من على الى إلى عن مع بعد قبل حول ضد عبر خلال بين التي الذي الذين هذا هذه ذلك تلك و او أو ثم قد لا لم لن ما كان كانت يكون".split())


def _norm(word):
    w = _DIACRITICS.sub("", word)
    w = re.sub("[أإآ]", "ا", w).replace("ة", "ه").replace("ى", "ي")
    w = re.sub(r"^(وال|بال|فال|كال|لل|ال|و)(?=..)", "", w)
    return w


def keywords(text):
    words = re.findall(r"[؀-ۿA-Za-z0-9]+", text or "")
    return {_norm(w) for w in words if len(w) > 2} - STOP


def _overlap(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def is_duplicate(story, previous):
    """previous: list of dicts with 'title' and optional 'caption'."""
    t1 = keywords(story["title"])
    c1 = keywords(story["title"] + " " + story.get("caption", ""))
    for p in previous:
        t2 = keywords(p["title"])
        c2 = keywords(p["title"] + " " + p.get("caption", ""))
        if _overlap(t1, t2) >= 0.6:
            return True
        shared = c1 & c2
        if len(shared) >= 5 and _overlap(c1, c2) >= 0.45:
            return True
    return False


def filter_new(stories, sent):
    out, previous = [], list(sent)
    for s in stories:
        if is_duplicate(s, previous):
            continue
        out.append(s)
        previous.append(s)
    return out
