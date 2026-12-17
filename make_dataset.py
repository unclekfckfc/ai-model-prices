#!/usr/bin/env python3
"""Fetch the public OpenRouter model list -> normalized CSV + JSON.

Schema (stable, additive only):
  id, name, vendor, input_usd_per_mtok, output_usd_per_mtok, context, modality
Prices are USD per 1M tokens. Metered / not-fixed-price models are empty in CSV, null in JSON.

Usage: python3 make_dataset.py   (optional env SRC=https://openrouter.ai/api/v1/models)
"""
import csv, json, os, sys, urllib.request
from datetime import datetime, timezone, timedelta

SRC = os.environ.get("SRC", "https://openrouter.ai/api/v1/models")
OUT = os.path.dirname(os.path.abspath(__file__))


def num(x):
    """Per-token price string -> USD per 1M tokens, or None when not fixed."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if v < 0:  # -1 is OpenRouter's "priced per request / metered" sentinel
        return None
    return round(v * 1_000_000, 6)


def main():
    req = urllib.request.Request(SRC, headers={"User-Agent": "ai-model-prices/1.0"})
    raw = json.load(urllib.request.urlopen(req, timeout=60))["data"]
    rows = []
    for m in raw:
        p = m.get("pricing") or {}
        rows.append({
            "id": m.get("id"),
            "name": m.get("name"),
            "vendor": (m.get("id") or "").split("/")[0],
            "input_usd_per_mtok": num(p.get("prompt")),
            "output_usd_per_mtok": num(p.get("completion")),
            "context": m.get("context_length"),
            "modality": (m.get("architecture") or {}).get("modality"),
        })
    rows.sort(key=lambda r: (r["input_usd_per_mtok"] is None,
                             r["input_usd_per_mtok"] or 0, r["id"] or ""))
    day = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d")
    os.makedirs(f"{OUT}/data", exist_ok=True)
    with open(f"{OUT}/data/models.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if v is None else v) for k, v in r.items()})
    json.dump({"generated_at": day, "count": len(rows), "currency": "USD",
               "unit": "per 1M tokens", "source": SRC, "models": rows},
              open(f"{OUT}/data/models.json", "w"), ensure_ascii=False)
    priced = [r["input_usd_per_mtok"] for r in rows if r["input_usd_per_mtok"]]
    print(f"{len(rows)} models, {len(priced)} with fixed input price, as_of {day}")


if __name__ == "__main__":
    main()
