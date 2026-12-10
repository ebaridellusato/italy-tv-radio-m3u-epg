"""Normalizzazione programmi EPG in un formato unico interno.

Ogni grabber (Rai, Mediaset, ...) restituisce una lista di dict:
  {channel_id, title, description, start, stop, category, episode}
Il normalizer:
 - converte le date in Europe/Rome
 - scarta programmi senza inizio/fine o con fine <= inizio
 - ordina per canale e inizio
 - rimuove sovrapposizioni sullo stesso canale
"""
from __future__ import annotations

from datetime import datetime

from src.utils.timeutil import parse_any


def normalize_programmes(raw: list[dict]) -> list[dict]:
    out = []
    for p in raw:
        start = p.get("start") if isinstance(p.get("start"), datetime) else parse_any(str(p.get("start", "")))
        stop = p.get("stop") if isinstance(p.get("stop"), datetime) else parse_any(str(p.get("stop", "")))
        if not start or not stop or stop <= start:
            continue
        out.append({
            "channel_id": str(p.get("channel_id", "")).strip(),
            "title": str(p.get("title", "Programma")).strip() or "Programma",
            "description": str(p.get("description", "")).strip(),
            "category": str(p.get("category", "")).strip(),
            "episode": str(p.get("episode", "")).strip(),
            "start": start,
            "stop": stop,
        })
    out.sort(key=lambda x: (x["channel_id"], x["start"]))
    # Rimozione sovrapposizioni per canale
    cleaned, last_stop = [], {}
    for p in out:
        cid = p["channel_id"]
        if cid in last_stop and p["start"] < last_stop[cid]:
            continue
        cleaned.append(p)
        last_stop[cid] = p["stop"]
    return cleaned
