"""Discovery RaiPlay: elenca le dirette dal sito ufficiale.

Non serve per generare la playlist (i cont_id sono in channels.yaml),
ma serve a:
 - verificare che un cont_id esista ancora
 - scoprire nuovi canali quando Rai ne aggiunge (log di avviso)
 - recuperare nome/logo ufficiali per la scheda canale
"""
from __future__ import annotations

import logging
import re

from bs4 import BeautifulSoup

from src.utils import http

log = logging.getLogger(__name__)

LIVE_PAGE = "https://www.raiplay.it/dirette-tv.html"


def discover_rai_live() -> list[dict]:
    """Scarica la pagina dirette e restituisce [{name, href}] trovati."""
    r = http.get(LIVE_PAGE)
    if r is None or r.status_code != 200:
        log.warning("RaiPlay dirette non raggiungibile")
        return []
    soup = BeautifulSoup(r.text, "lxml")
    found = []
    for a in soup.select("a[href]"):
        href = a.get("href", "")
        text = a.get_text(" ", strip=True)
        if "/dirette-tv/" in href or "/video/" in href:
            found.append({"name": text, "href": href})
    # Deduplica preservando l'ordine
    seen, out = set(), []
    for item in found:
        if item["href"] not in seen:
            seen.add(item["href"])
            out.append(item)
    log.info("RaiPlay: trovate %d dirette nella pagina ufficiale", len(out))
    return out


def extract_cont_id(html: str) -> str | None:
    """Estrae il cont_id del relinker da una pagina RaiPlay (se presente)."""
    m = re.search(r"relinkerServlet\.htm\?cont=(\d+)", html or "")
    return m.group(1) if m else None
