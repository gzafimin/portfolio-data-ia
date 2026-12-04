"""Derived KPI tables from raw activity rows, rebuilt on a schedule, rendered as a static HTML dashboard.

Usage: python kpi.py data/activity.csv data/targets.csv > dashboard.html
activity.csv: owner,meetings,calls,hours ; targets.csv: owner,target_meetings
"""
import csv, html, sys

ALERT_BELOW = 0.5


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def derive(activity, targets):
    tgt = {r["owner"]: int(r["target_meetings"]) for r in targets}
    agg = {}
    for r in activity:
        a = agg.setdefault(r["owner"], {"meetings": 0, "calls": 0, "hours": 0.0})
        a["meetings"] += int(r["meetings"]); a["calls"] += int(r["calls"]); a["hours"] += float(r["hours"])
    rows = []
    for owner, a in sorted(agg.items()):
        t = tgt.get(owner, 0)
        rate = a["meetings"] / t if t else None
        rows.append({"owner": owner, **a, "target": t,
                     "rate": rate,
                     "calls_per_meeting": a["calls"] / a["meetings"] if a["meetings"] else None,
                     "alert": rate is not None and rate < ALERT_BELOW})
    return rows


def render(rows):
    def fmt(x): return "-" if x is None else (f"{x:.0%}" if x <= 1.5 else f"{x:.1f}")
    body = "".join(f"<tr{' class=alert' if r['alert'] else ''}><td>{html.escape(r['owner'])}</td>"
                   f"<td>{r['meetings']}/{r['target']}</td><td>{fmt(r['rate'])}</td>"
                   f"<td>{r['calls']}</td><td>{fmt(r['calls_per_meeting'])}</td></tr>" for r in rows)
    return ("<style>.alert{background:#fde2e2}td,th{padding:4px 10px}</style><table><tr><th>Owner</th>"
            f"<th>Meetings/target</th><th>Rate</th><th>Calls</th><th>Calls per meeting</th></tr>{body}</table>")


if __name__ == "__main__":
    print(render(derive(load(sys.argv[1]), load(sys.argv[2]))))
