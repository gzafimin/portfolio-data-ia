"""Separate human clicks from automated ones (link scanners) in e-mail campaign events.

An event: {"contact","ip","ua","delay_s" (seconds after delivery),"link"}.
A click is flagged as a bot if any rule matches.
"""
from collections import defaultdict

BOT_UA = ("bot", "scanner", "headless", "python-requests", "curl")
MIN_HUMAN_DELAY_S = 3
MAX_CONTACTS_PER_IP = 5


def classify(events):
    per_ip = defaultdict(set)
    per_contact_fast = defaultdict(int)
    for e in events:
        per_ip[e["ip"]].add(e["contact"])
        if e["delay_s"] < MIN_HUMAN_DELAY_S:
            per_contact_fast[e["contact"]] += 1
    out = []
    for e in events:
        reasons = []
        if any(t in e["ua"].lower() for t in BOT_UA): reasons.append("user-agent")
        if e["delay_s"] < MIN_HUMAN_DELAY_S: reasons.append("too-fast")
        if len(per_ip[e["ip"]]) > MAX_CONTACTS_PER_IP: reasons.append("shared-ip")
        if per_contact_fast[e["contact"]] >= 3: reasons.append("burst")
        out.append({**e, "bot": bool(reasons), "reasons": reasons})
    return out


def summary(classified):
    total = len(classified)
    bots = sum(e["bot"] for e in classified)
    humans = {e["contact"] for e in classified if not e["bot"]}
    return {"raw_clicks": total, "bot_clicks": bots, "bot_share": bots / total if total else 0,
            "real_readers": len(humans)}
