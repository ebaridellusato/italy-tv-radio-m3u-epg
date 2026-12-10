"""Grabber EPG Rai — API ufficiali RaiPlay.

Due fonti ufficiali, in ordine:
 1. /dirette/{canale}.json — API usata dal web component rai-tv-guide.js;
    quando include "events" contiene il palinsesto del giorno
 2. pagina /guidatv — JSON incorporato, quando Rai lo espone

Se nessuna fonte espone dati (il palinsesto Rai è caricato client-side),
il grabber restituisce [] e la build tiene l'ultima guida valida in cache.
"""
from __future__ import annotations

import json
import logging
import re
from datetime import datetime, timedelta

from bs4 import BeautifulSoup

from src.utils import http
from src.utils.timeutil import ROME

log = logging.getLogger(__name__)

GUIDA_URLS = [
    "https://www.raiplay.it/guidatv",        # URL attuale (giu 2026)
    "https://www.raiplay.it/guida-tv.html",  # URL storico, fallback
]

# API ufficiale per canale (scoperta in rai-tv-guide.js)
BASE_JSON = "https://www.raiplay.it/dirette/{slug}.json"
CHANNEL_SLUGS = {
    "Rai1.it": "rai1", "Rai2.it": "rai2", "Rai3.it": "rai3", "Rai4.it": "rai4",
    "Rai5.it": "rai5", "RaiMovie.it": "raimovie", "RaiPremium.it": "raipremium",
    "RaiGulp.it": "raigulp", "RaiYoyo.it": "raiyoyo", "RaiNews24.it": "rainews24",
    "RaiStoria.it": "raistoria", "RaiSport.it": "raisport",
}

# Alias nome pagina -> tvg_id (channels.yaml)
ALIASES = {
    "rai 1": "Rai1.it", "rai1": "Rai1.it", "rai uno": "Rai1.it",
    "rai 2": "Rai2.it", "rai2": "Rai2.it", "rai due": "Rai2.it",
    "rai 3": "Rai3.it", "rai3": "Rai3.it", "rai tre": "Rai3.it",
    "rai 4": "Rai4.it", "rai4": "Rai4.it",
    "rai 5": "Rai5.it", "rai5": "Rai5.it",
    "rai movie": "RaiMovie.it", "raimovie": "RaiMovie.it",
    "rai premium": "RaiPremium.it", "raipremium": "RaiPremium.it",
    "rai gulp": "RaiGulp.it", "raigulp": "RaiGulp.it",
    "rai yoyo": "RaiYoyo.it", "raiyoyo": "RaiYoyo.it",
    "rai news 24": "RaiNews24.it", "rainews24": "RaiNews24.it",
    "rai storia": "RaiStoria.it", "raistoria": "RaiStoria.it",
    "rai sport": "RaiSport.it", "raisport": "RaiSport.it",
}


def _map_channel(name: str) -> str | None:
    key = re.sub(r"\s+", " ", (name or "").strip().lower())
    return ALIASES.get(key)


def _grab_events_from_api() -> list[dict]:
    """Palinsesto giornaliero dall'API /dirette/{canale}.json (quando esposto)."""
    out = []
    today = datetime.now(ROME).date()
    for tvg_id, slug in CHANNEL_SLUGS.items():
        r = http.get(BASE_JSON.format(slug=slug), retries=1)
        if r is None or r.status_code != 200:
            continue
        try:
            data = r.json()
        except Exception:
            continue
        events = data.get("events") or []
        if not events:
            continue
        # events: lista con orari; costruiamo start/stop dall'orario del giorno
        parsed = []
        for ev in events:
            title = ev.get("title") or ev.get("name") or ev.get("programName")
            hour = ev.get("hour") or ev.get("time") or ev.get("start")
            if not title or not hour:
                continue
            dt = None
            for fmt in ("%H:%M", "%H:%M:%S"):
                try:
                    t = datetime.strptime(str(hour).strip()[:8], fmt)
                    dt = datetime.combine(today, t.time(), tzinfo=ROME)
                    break
                except ValueError:
                    continue
            if not dt:
                continue
            parsed.append({
                "channel_id": tvg_id,
                "title": str(title),
                "description": str(ev.get("description") or ev.get("desc") or ""),
                "category": str(ev.get("genre") or ev.get("category") or ""),
                "episode": "",
                "start": dt,
                "stop": dt + timedelta(minutes=30),
            })
        # stop del programma i = start del programma i+1 (stesso canale)
        parsed.sort(key=lambda x: x["start"])
        for i, p in enumerate(parsed):
            if i + 1 < len(parsed):
                p["stop"] = parsed[i + 1]["start"]
        out.extend(parsed)
        if parsed:
            log.info("Rai API %s: %d eventi", slug, len(parsed))
    return out


def _walk(obj, programmes: list):
    """Ricerca ricorsiva di oggetti programma in qualsiasi JSON annidato."""
    if isinstance(obj, dict):
        keys = {k.lower() for k in obj.keys()}
        if {"title", "start"} <= keys or {"title", "begin"} <= keys:
            programmes.append(obj)
        for v in obj.values():
            _walk(v, programmes)
    elif isinstance(obj, list):
        for v in obj:
            _walk(v, programmes)


def _grab_from_guidatv_page() -> list[dict]:
    for url in GUIDA_URLS:
        r = http.get(url)
        if r is not None and r.status_code == 200:
            break
    else:
        return []
    soup = BeautifulSoup(r.text, "lxml")
    programmes_raw: list = []
    for tag in soup.find_all("script"):
        text = (tag.string or "").strip()
        if not text or "title" not in text:
            continue
        candidates = [text]
        m = re.search(r"=\s*(\{.*\})\s*;?\s*$", text, re.S)
        if m:
            candidates.append(m.group(1))
        for cand in candidates:
            try:
                _walk(json.loads(cand), programmes_raw)
            except Exception:
                continue
    out = []
    for p in programmes_raw:
        cid = _map_channel(str(p.get("channel") or p.get("channelName") or p.get("network") or ""))
        if not cid:
            continue
        out.append({
            "channel_id": cid,
            "title": p.get("title") or p.get("name") or "Programma",
            "description": p.get("description") or p.get("desc") or "",
            "category": p.get("genre") or p.get("category") or "",
            "episode": p.get("episode") or "",
            "start": p.get("start") or p.get("begin") or p.get("startTime") or "",
            "stop": p.get("stop") or p.get("end") or p.get("endTime") or "",
        })
    return out


def grab_rai_epg() -> list[dict]:
    out = _grab_events_from_api()
    if not out:
        out = _grab_from_guidatv_page()
    log.info("RaiPlay EPG totale: %d programmi", len(out))
    return out
