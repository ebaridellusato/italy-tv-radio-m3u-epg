"""Discovery Mediaset Infinity: elenca le dirette dal sito ufficiale."""
from __future__ import annotations

import logging
import re

from bs4 import BeautifulSoup

from src.utils import http

log = logging.getLogger(__name__)

LIVE_PAGE = "https://www.mediasetplay.mediaset.it/dirette-tv"


def discover_mediaset_live() -> list[dict]:
    r = http.get(LIVE_PAGE)
    if r is None or r.status_code != 200:
        log.warning("Mediaset Infinity dirette non raggiungibile")
        return []
    soup = BeautifulSoup(r.text, "lxml")
    found = []
    for a in soup.select("a[href]"):
        href = a.get("href", "")
        text = a.get_text(" ", strip=True)
        if "dirette" in href.lower() or "canale" in href.lower():
            found.append({"name": text, "href": href})
    seen, out = set(), []
    for item in found:
        if item["href"] not in seen:
            seen.add(item["href"])
            out.append(item)
    log.info("Mediaset: trovate %d dirette nella pagina ufficiale", len(out))
    return out


def extract_channel_code(html: str) -> str | None:
    """Estrae il codice canale CDN (r4/c5/i1/...) da una pagina Mediaset."""
    m = re.search(r"channel\((\w+)\)", html or "")
    return m.group(1) if m else None
