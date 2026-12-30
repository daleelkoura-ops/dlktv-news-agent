"""DLKTV News Agent — one run. Scheduled every 15 minutes.

    python -m agent.main              normal run (collect, breaking news, batch if it is batch time)
    python -m agent.main --batch-now  force a batch now
    python -m agent.main --dry-run    do everything but don't send to Telegram and don't save memory
"""
import argparse
import json
import sys
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from . import collector, config, content_filter, dedupe, state as state_mod, writer

FAIL_ALERT_AFTER = 8  # consecutive failed runs (~2 hours) before alerting the team


def log(*a):
    print(datetime.now().strftime("%H:%M:%S"), *a, flush=True)


def due_batch_slot(now_local, last_batch):
    slots = [h for h in config.BATCH_HOURS if h <= now_local.hour]
    if not slots:
        return None
    key = now_local.strftime("%Y-%m-%d") + f"-{slots[-1]:02d}"
    if key != last_batch and now_local.hour - slots[-1] < 3:
        return key
    return None


def deliver(stories, st, args, tag, limit):
    from .designer import Designer
    from . import telegram
    safe = [s for s in stories if not content_filter.is_blocked_story(s)]
    if len(safe) < len(stories):
        log(f"Meta-safe filter: {len(stories) - len(safe)} written story(ies) dropped")
    fresh = dedupe.filter_new(safe, st["sent"])[:limit]
    if len(fresh) < len(stories):
        log(f"duplicate guard: {len(stories) - len(fresh)} story(ies) dropped or trimmed")
    stories = fresh
    if not stories:
        return []
    send = not args.dry_run and config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_CHAT_ID
    folder = config.OUTPUT_DIR / datetime.now().strftime("%Y-%m-%d")
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%H%M")
    with Designer() as d:
        for n, s in enumerate(stories, 1):
            img = folder / f"{stamp}_{tag}_{n}.png"
            s["ai_image"] = d.render(s, img, seed=abs(hash(s["title"])) % 100000, sent=st["sent"])
            (folder / f"{stamp}_{tag}_{n}.txt").write_text(
                telegram.post_text(s) + "\n\n---\n" + json.dumps(
                    {k: s[k] for k in ("outlets", "confirmed", "links", "source_images", "category", "image_prompt")},
                    ensure_ascii=False, indent=1), encoding="utf-8")
            if send:
                try:
                    telegram.send_story(s, img)
                except Exception as ex:
                    log("Telegram error:", ex)
                    continue
            st["sent"].append({"title": s["title"], "caption": s["caption"], "image": s["image"], "at": datetime.now(timezone.utc).isoformat()})
            if not args.dry_run:
                state_mod.save(st)  # remember immediately, so a crash later can never cause a re-send
            log(f"{'SENT' if send else 'SAVED'} [{tag}] {s['title']}  ->  {img.name}  (image: {s['image'] or 'no library match'})")
    return stories


def track_failures(st, errors, args):
    failed_now = {e.split(" (")[0] + " (" + e.split(" (")[1].split(")")[0] + ")" for e in errors if " (" in e}
    alerts = []
    for key in list(st["failures"].keys()):
        if key not in failed_now:
            del st["failures"][key]
    for key in failed_now:
        st["failures"][key] = st["failures"].get(key, 0) + 1
        if st["failures"][key] == FAIL_ALERT_AFTER:
            alerts.append(key)
    if alerts and not args.dry_run and config.TELEGRAM_BOT_TOKEN:
        from . import telegram
        try:
            telegram.send_text("⚙️ <b>تنبيه تقني</b>\nهذه المصادر لا تعمل منذ ساعتين تقريباً:\n" + "\n".join("• " + a for a in alerts))
        except Exception as ex:
            log("alert failed:", ex)


def run(args):
    if not args.dry_run and not (config.GEMINI_API_KEY and config.TELEGRAM_BOT_TOKEN and config.TELEGRAM_CHAT_ID):
        log("keys missing (GEMINI_API_KEY / TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID): nothing done")
        return
    st = state_mod.load()
    try:
        _run(args, st)
    finally:
        if args.dry_run:
            log("dry run: memory not saved")
        else:
            state_mod.save(st)


def _run(args, st):
    first_run = not st["seen"]
    items, errors = collector.collect()
    log(f"collected {len(items)} items from {len(config.RSS_SOURCES) + len(config.TELEGRAM_SOURCES)} sources; problems: {errors or 'none'}")
    track_failures(st, errors, args)

    now_utc = datetime.now(timezone.utc).isoformat()
    new = [it for it in items if it["id"] not in st["seen"]]
    for it in new:
        st["seen"][it["id"]] = now_utc
    blocked = [it for it in new if content_filter.is_blocked_item(it)]
    new = [it for it in new if not content_filter.is_blocked_item(it)]
    st["pool"].extend(new)
    log(f"{len(new)} new items ({len(blocked)} blocked by the Meta-safe filter); pool now {len(st['pool'])}")
    already = [s["title"] for s in st["sent"]]

    # 1) breaking news — sent right away
    breaking = [it for it in new if collector.is_breaking(it)]
    if breaking and not first_run and not args.batch_now:
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=3)).isoformat()
        context = [p for p in st["pool"] if p["published"] >= cutoff and p not in breaking]
        batch = breaking[:40] + context[-60:]
        try:
            stories = writer.write_stories(batch, "breaking", 3, already)
            if stories:
                stories = deliver(stories, st, args, "breaking", 3)
                used = {i for s in stories for i in s["item_ids_raw"]}
                st["pool"] = [p for p in st["pool"] if p["id"] not in used]
                already += [s["title"] for s in stories]
        except Exception as ex:
            log("breaking step failed:", ex)

    # 2) scheduled batch
    now_local = datetime.now(ZoneInfo(config.TIMEZONE))
    slot = due_batch_slot(now_local, st["last_batch"])
    if args.batch_now or slot:
        pool = sorted(st["pool"], key=lambda p: p["published"])[-150:]
        try:
            stories = writer.write_stories(pool, "batch", config.STORIES_PER_BATCH + 2, already)
            if stories:
                deliver(stories, st, args, "batch", config.STORIES_PER_BATCH)
            st["pool"] = []
            st["last_batch"] = slot or st["last_batch"]
        except Exception as ex:
            log("batch step failed (will retry next run):", ex)
        return

    # 3) continuous flow — every check, send the most important NEW stories (outside quiet hours)
    if not config.CONTINUOUS:
        return
    quiet_from, quiet_to = config.QUIET_HOURS
    if quiet_from <= now_local.hour < quiet_to:
        log(f"quiet hours ({quiet_from:02d}:00–{quiet_to:02d}:00 Beirut): only breaking news is sent")
        return
    today = now_local.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(timezone.utc).isoformat()
    sent_today = sum(1 for s in st["sent"] if s["at"] >= today)
    room = min(config.STORIES_PER_CHECK, config.DAILY_MAX - sent_today)
    if room <= 0:
        log(f"daily maximum reached ({sent_today}/{config.DAILY_MAX}): waiting for tomorrow")
        return
    if not new and not st.get("pending_retry"):
        log("no new news since the last check")
        return
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=config.FRESH_HOURS)).isoformat()
    pool = sorted([p for p in st["pool"] if p["published"] >= cutoff], key=lambda p: p["published"])[-150:]
    if not pool:
        return
    try:
        stories = writer.write_stories(pool, "continuous", room + 2, already)
        sent = deliver(stories, st, args, "news", room) if stories else []
        used = {i for s in sent for i in s["item_ids_raw"]}
        st["pool"] = [p for p in st["pool"] if p["id"] not in used]
        st["pending_retry"] = False
        st["last_error"] = ""
        log(f"sent {len(sent)} this check; {sent_today + len(sent)}/{config.DAILY_MAX} today")
    except Exception as ex:
        st["pending_retry"] = True
        st["last_error"] = datetime.now(timezone.utc).isoformat()[:16] + " " + str(ex)[:300]
        log("news step failed (will retry next check):", ex)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--batch-now", action="store_true")
    run(p.parse_args())


if __name__ == "__main__":
    main()
