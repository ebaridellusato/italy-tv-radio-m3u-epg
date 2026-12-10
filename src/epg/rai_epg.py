"""Grabber EPG RaiPlay — pagina guida ufficiale.

La pagina https://www.raiplay.it/guida-tv.html incorpora il palinsesto
in JSON (dati usati dalla web app ufficiale). Il grabber:
 1. scarica la pagina
 2. estrae i blocchi JSON con chiavi tipo start/end/title/channel
 3. li mappa sui tvg_id di channels.yaml (Rai1.it, Rai2.it, ...)
Se la struttura cambia, il grabber restituisce [] e la build tiene
l'ultima guida valida in cache: mai una guida vuota in produzione.
"""
from __future__ import annotations

import json
import logging
import re

from bs4 import BeautifulSoup

from src.utils import http

log = logging.getLogger(__name__)

GUIDA_URL = "https://www.raiplay.it/guida-tv.html"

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


def grab_rai_epg() -> list[dict]:
    r = http.get(GUIDA_URL)
    if r is None or r.status_code != 200:
        log.warning("RaiPlay EPG: pagina guida non raggiungibile")
        return []
    soup = BeautifulSoup(r.text, "lxml")
    programmes_raw: list = []
    for tag in soup.find_all("script"):
        text = (tag.string or "").strip()
        if not text or "title" not in text:
            continue
        # Prova JSON puro e JSON dentro assegnazioni JS (es. window.__DATA__ = {...})
        candidates = [text]
        m = re.search(r"=\s*(\{.*\})\s*;?\s*$", text, re.S)
        if m:
            candidates.append(m.group(1))
        for cand in candidates:
            try:
                _walk(json.loads(cand), programmes_raw)
            except Exception:
                continue
    log.info("RaiPlay EPG: %d oggetti programma grezzi", len(programmes_raw))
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
