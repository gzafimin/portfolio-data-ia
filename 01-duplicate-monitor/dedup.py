"""Detect duplicate companies across several contact bases (read-only).

Usage: python dedup.py data/*.csv > report.csv
Each CSV is one "base"; columns: company, contact, email, owner.
"""
import csv, re, sys, unicodedata
from collections import defaultdict

LEGAL = {"sas", "sarl", "sa", "ltd", "inc", "gmbh", "llc", "eurl", "sasu"}


def normalize(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    words = [w for w in re.findall(r"[a-z0-9]+", s) if w not in LEGAL]
    return " ".join(words)


def find_duplicates(bases: dict[str, list[dict]]) -> list[dict]:
    """Group rows by normalized company; keep groups with several owners or several bases."""
    groups = defaultdict(list)
    for base, rows in bases.items():
        for r in rows:
            key = normalize(r["company"])
            if key:
                groups[key].append({**r, "base": base})
    out = []
    for key, rows in sorted(groups.items()):
        owners = {r["owner"] for r in rows}
        base_names = {r["base"] for r in rows}
        if len(base_names) > 1 or len(owners) > 1:
            kind = "cross-base" if len(base_names) > 1 else "owner-conflict"
            out.append({"company": key, "kind": kind, "bases": sorted(base_names),
                        "owners": sorted(owners), "contacts": len(rows)})
    return out


def load(paths):
    bases = {}
    for p in paths:
        with open(p, newline="", encoding="utf-8") as f:
            bases[p.rsplit("/", 1)[-1].removesuffix(".csv")] = list(csv.DictReader(f))
    return bases


if __name__ == "__main__":
    dups = find_duplicates(load(sys.argv[1:]))
    w = csv.writer(sys.stdout)
    w.writerow(["company", "kind", "bases", "owners", "contacts"])
    for d in dups:
        w.writerow([d["company"], d["kind"], "|".join(d["bases"]), "|".join(d["owners"]), d["contacts"]])
