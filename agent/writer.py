"""Turns raw items into DLKTV stories (Arabic title, caption, hashtags, category) using Google Gemini."""
import json
import re
import time

import requests

from . import config, images

CATEGORIES = ["سياسة", "أمن", "اقتصاد", "محليات", "رياضة", "صحة", "طقس", "منوعات"]

PROMPT = """You are the news editor of DLKTV (Daleel Koura TV), a Lebanese news platform.
Below are raw news items collected in the last hours from several Lebanese outlets. Each has an index, the outlet, and its text.

YOUR TASK
1. Group items that report the SAME event (same story from different outlets) together. Developments of one event
   (e.g. protests + the government's statement about those protests) are ONE story: never publish two stories about the same event in one batch.
2. {selection}
3. For each chosen story write, in Modern Standard Arabic (فصحى) only:
   - "title": an engaging social-media headline, 6–12 words, accurate, no clickbait lies, no dialect.
   - "caption": 2–3 short lines (max ~45 words) explaining the news. Rewrite fully in your own words; never copy sentences from the sources.
   - "hashtags": 2–4 relevant Arabic hashtags (no spaces inside a hashtag, use _), not including #لبنان or #DLKTV.
   - "category": exactly one of: {categories}
   - "image_prompt": an ENGLISH prompt for an illustrative, symbolic background image (objects, places, atmosphere). NEVER depict real or identifiable people, faces, politicians, logos, text, flags of parties, weapons in use, blood or victims. Photojournalistic, natural light.
   - "abroad": true if the event happens outside Lebanon (another country, regional waters, world markets), even if it matters to Lebanon; otherwise false.
   - "images": 0 to 3 image ids from the IMAGE LIBRARY below, best first, that a careful photo editor would accept for this story.
     The photo must show the story's real subject or its place, not just share a word or a mood with it.
     The photos show LEBANON: for events in other countries never use Lebanese places, Lebanese forces or the Lebanese flag;
     use only neutral objects or generic scenes that fit (e.g. microphones, handshake, trophy, laptop, medicine), otherwise [].
     handshake only for a meeting or agreement that really took place (for talks that are only planned: the meeting table).
     For weather forecasts use a weather_ photo that matches the forecast.
     Be literal: no far-fetched symbols (e.g. a coffee cup for a museum, sea waves for a military threat, a village party for a concert hall).
     Never suggest guilt: handcuffs only when the story reports an arrest or wanted persons. Never use a calm or festive photo for a tragic story.
     If nothing truly fits, return [] (a neutral background is then used). A wrong photo is worse than none.
   - "item_ids": the indexes of ALL items that report this story.
   - "breaking": true only if it is urgent breaking news.

STRICT RULES
- Use ONLY facts present in the items. Do not add names, numbers, places or quotes that are not in the items.
- Neutral and balanced: no political opinion, no loaded words, attribute claims ("أعلن"، "قال"، "أفادت").
- If outlets disagree, reflect it carefully (e.g. "وفق ما أفادت مصادر").
- Skip ads, opinion columns, horoscopes, promos, video-only posts with no information, and foreign news with no Lebanese angle unless it is major regional news.
- Do NOT repeat stories already published recently (list below).
- META POLICY: never mention Hezbollah (حزب الله), Hamas, or any armed group, never use the words جريمة/جرائم, قتل/قتلى, شهيد, مقاومة, and skip stories about crimes, killings, graphic violence, suicide or sexual violence.
- Proofread: correct Arabic spelling and grammar (e.g. مكبّات not مكاب), Lebanese place names spelled as Lebanese media spell them.

ALREADY PUBLISHED (do not repeat):
{already}

IMAGE LIBRARY (id: what the photo shows):
{library}

ITEMS:
{items}

Return JSON only: {{"stories": [ {{...}}, ... ]}} ordered from most to least important."""


def _format_items(items):
    lines = []
    for i, it in enumerate(items):
        title, text = it["title"], it["text"] or ""
        extra = text[len(title):] if text.startswith(title) else text
        extra = extra.strip(" .-—\n")
        body = title + (" — " + extra[:350] if extra else "")
        lines.append(f"[{i}] ({it['outlet']}) {body}")
    return "\n".join(lines)


def _call_gemini(prompt):
    last_err = None
    for round_no in range(3):   # free models are busy at random moments: go round the list up to 3 times
        if round_no:
            time.sleep(20)
        result, last_err = _try_models(prompt, last_err)
        if result is not None:
            return result
    raise RuntimeError(f"Gemini failed (all models busy): {last_err}")


def _try_models(prompt, last_err):
    for model in config.GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        gen = {"responseMimeType": "application/json", "temperature": 0.4}
        if model.startswith("gemini-2.5"):
            gen["thinkingConfig"] = {"thinkingBudget": 0}   # faster; the task needs no long reasoning
        body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": gen}
        for attempt in range(2):
            try:
                r = requests.post(url, params={"key": config.GEMINI_API_KEY}, json=body, timeout=180)
                if r.status_code in (429, 500, 503):   # busy or out of free quota: go to the next model at once
                    last_err = f"{model}: HTTP {r.status_code}"
                    time.sleep(1)
                    break
                if r.status_code == 400 and "responseMimeType" in body["generationConfig"]:
                    body["generationConfig"].pop("responseMimeType")   # some models (Gemma) refuse JSON mode
                    body["generationConfig"].pop("thinkingConfig", None)
                    continue
                if r.status_code == 404:
                    last_err = f"{model}: not found"
                    break
                r.raise_for_status()
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                text = re.sub(r"^```(?:json)?|```$", "", text.strip()).strip()
                m = re.search(r"\{.*\}", text, re.S)   # tolerate extra words around the JSON
                return json.loads(m.group(0) if m else text), last_err
            except Exception as ex:
                last_err = f"{model}: {type(ex).__name__} {str(ex)[:150]}"
                time.sleep(3)
    return None, last_err


def _finish(story, items):
    ids = [i for i in story.get("item_ids", []) if isinstance(i, int) and 0 <= i < len(items)]
    if not ids:
        return None
    members = [items[i] for i in ids]
    outlets = list(dict.fromkeys(m["outlet"] for m in members))
    tags = [h if h.startswith("#") else "#" + h for h in story.get("hashtags", [])]
    tags = [re.sub(r"\s+", "_", h) for h in tags]
    hashtags = list(dict.fromkeys(config.DEFAULT_HASHTAGS + tags))[:6]
    cat = story.get("category") if story.get("category") in CATEGORIES else "منوعات"
    return {
        "title": story.get("title", "").strip(),
        "caption": story.get("caption", "").strip(),
        "hashtags": hashtags,
        "category": cat,
        "image_prompt": story.get("image_prompt", ""),
        "image_ids": images.clean_ids(story.get("images")),
        "abroad": story.get("abroad") is True,
        "breaking": bool(story.get("breaking")),
        "outlets": outlets,
        "confirmed": len(outlets) >= 2,
        "links": [m["url"] for m in members if m["url"]][:5],
        "source_images": [m["image"] for m in members if m.get("image")][:3],
        "item_ids_raw": [m["id"] for m in members],
    }


def write_stories(items, mode, limit, already_titles):
    """mode: 'batch' or 'breaking'."""
    if not items:
        return []
    if not config.GEMINI_API_KEY:
        return _fallback(items, mode, limit)
    if mode == "breaking":
        selection = (f"Choose ONLY urgent breaking stories among the items whose text contains a breaking marker (عاجل). "
                     f"Other items are context to count confirmations. Return at most {limit} stories; return an empty list if none is truly urgent.")
    elif mode == "continuous":
        selection = (f"Choose AT MOST {limit} stories that are genuinely newsworthy for a Lebanese audience, preferring the most recent items. "
                     f"Return fewer, or an empty list, if nothing new is worth publishing.")
    else:
        selection = (f"Choose the {limit} most important and newsworthy stories for a Lebanese audience, "
                     f"with a healthy mix of categories (politics, security, economy, daily life, local, sports, health, weather).")
    prompt = PROMPT.format(selection=selection, categories="، ".join(CATEGORIES),
                           already="\n".join("- " + t for t in already_titles[-40:]) or "- (none)",
                           library=images.prompt_list(), items=_format_items(items))
    data = _call_gemini(prompt)
    stories = data.get("stories", []) if isinstance(data, dict) else data
    out = [s for s in (_finish(s, items) for s in stories[:limit]) if s and s["title"]]
    for s in out:  # red template only for the breaking-news flow
        s["breaking"] = (mode == "breaking")
    return out


def _fallback(items, mode, limit):
    """Used only when no Gemini key is set: original headline, marked as a test."""
    pick = items[:limit]
    return [_finish({"item_ids": [items.index(it)], "title": it["title"][:110],
                     "caption": "(نسخة تجريبية بدون Gemini — النص الأصلي) " + it["text"][:200],
                     "hashtags": [], "category": "منوعات", "image_prompt": "Lebanon city skyline, morning light",
                     "breaking": mode == "breaking"}, items) for it in pick]
