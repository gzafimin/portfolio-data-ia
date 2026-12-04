"""Send messages by batches with safe retries.

Rules: transient errors are retried; after MAX_TRIES the item becomes an anomaly;
an UNCERTAIN result (timeout after sending) is never resent; everything is journaled.
"""
import json, time

MAX_TRIES = 3


class Transient(Exception): pass
class Uncertain(Exception): pass


def send_batch(items, transport, journal, sleep=time.sleep, delay=0.0):
    """items: list of dicts with 'id'. Returns {id: status}."""
    result = {}
    for it in items:
        status = "anomaly"
        for attempt in range(1, MAX_TRIES + 1):
            try:
                transport(it)
                status = "sent"
            except Transient:
                journal.write(json.dumps({"id": it["id"], "attempt": attempt, "event": "retry"}) + "\n")
                continue
            except Uncertain:
                status = "uncertain"          # the message may have left: never resend automatically
            break
        journal.write(json.dumps({"id": it["id"], "event": status}) + "\n")
        result[it["id"]] = status
        sleep(delay)                           # spacing between messages
    return result


def chunks(items, size):
    return [items[i:i + size] for i in range(0, len(items), size)]
