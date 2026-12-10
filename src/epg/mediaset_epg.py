"""Grabber EPG Mediaset Infinity — pagina guida ufficiale.

Stessa filosofia del grabber Rai: parsing del JSON incorporato nella
pagina https://www.mediasetplay.mediaset.it/guida-tv, mapping sui
tvg_id di channels.yaml, fallback silenzioso su cache precedente.
"""
from __future__ import annotations

import json
import logging
import re

from bs4 import BeautifulSoup

from src.utils import http

log = logging.getLogger(__name__)

GUIDA_URL = "https://www.mediasetplay.mediaset.it/guida-tv"

ALIASES = {
    "rete 4": "Rete4.it", "rete4": "Rete4.it", "r4": "Rete4.it",
    "canale 5": "Canale5.it", "canale5": "Canale5.it", "c5": "Canale5.it",
    "italia 1": "Italia1.it", "italia1": "Italia1.it", "i1": "Italia1.it",
    "mediaset 20": "Mediaset20.it", "20 mediaset": "Mediaset20.it",
    "iris": "Iris.it",
    "27 twentyseven": "Twentyseven.it", "twentyseven": "Twentyseven.it",
    "la5": "La5.it", "la 5": "La5.it",
    "cine34": "Cine34.it", "cine 34": "Cine34.it",
    "top crime": "TopCrime.it", "topcrime": "TopCrime.it",
    "boing": "Boing.it",
    "cartoonito": "Cartoonito.it",
    "tgcom24": "Tgcom24.it", "tgcom 24": "Tgcom24.it",
    "mediaset extra": "MediasetExtra.it", "mediasetextra": "MediasetExtra.it",
}


def _map_channel(name: str) -> str | None:
    key = re.sub(r"\s+", " ", (name or "").strip().lower())
    return ALIASES.get(key)


def _walk(obj, programmes: list):
    if isinstance(obj, dict):
        keys = {k.lower() for k in obj.keys()}
        if {"title", "start"} <= keys or {"title", "begin"} <= keys:
            programmes.append(obj)
        for v in obj.values():
            _walk(v, programmes)
    elif isinstance(obj, list):
        for v in obj:
            _walk(v, programmes)


def grab_mediaset_epg() -> list[dict]:
    r = http.get(GUIDA_URL)
    if r is None or r.status_code != 200:
        log.warning("Mediaset EPG: pagina guida non raggiungibile")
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
    log.info("Mediaset EPG: %d oggetti programma grezzi", len(programmes_raw))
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
