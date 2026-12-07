"""Small JSON memory: which items were seen, the pool waiting for the next batch, what was sent."""
import json
from datetime import datetime, timezone, timedelta

from . import config

EMPTY = {"seen": {}, "pool": [], "sent": [], "last_batch": "", "failures": {}, "pending_retry": False}


def load():
    try:
        data = json.loads(config.STATE_FILE.read_text(encoding="utf-8"))
        return {**EMPTY, **data}
    except Exception:
        return json.loads(json.dumps(EMPTY))


def save(state):
    now = datetime.now(timezone.utc)
    keep_seen = (now - timedelta(days=3)).isoformat()
    keep_sent = (now - timedelta(hours=48)).isoformat()
    keep_pool = (now - timedelta(hours=config.MAX_ITEM_AGE_HOURS)).isoformat()
    state["seen"] = {k: v for k, v in state["seen"].items() if v >= keep_seen}
    state["sent"] = [s for s in state["sent"] if s["at"] >= keep_sent]
    state["pool"] = [p for p in state["pool"] if p["published"] >= keep_pool][-300:]
    config.STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
