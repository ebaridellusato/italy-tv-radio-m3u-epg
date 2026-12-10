"""Statistiche di build: trasparenza su cosa è validato e cosa no."""
from __future__ import annotations

import json

from src.utils.timeutil import utc_now_iso


def build_stats(channels: list[dict], programmes: list[dict], notes: list[str] | None = None) -> dict:
    validated = sum(1 for c in channels if c.get("validated"))
    return {
        "generated_at_utc": utc_now_iso(),
        "channels_total": len(channels),
        "channels_validated": validated,
        "channels_unvalidated": len(channels) - validated,
        "programmes_total": len(programmes),
        "channels": [
            {
                "lcn": c["lcn"], "name": c["name"], "tvg_id": c["tvg_id"],
                "publisher": c.get("publisher"), "validated": bool(c.get("validated")),
                "detail": (c.get("detail") or {}).get("reason", ""),
            }
            for c in sorted(channels, key=lambda x: int(x["lcn"]))
        ],
        "notes": notes or [],
    }


def write_stats(path: str, stats: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
