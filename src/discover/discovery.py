"""Adapter 'discovery' generico per La7, Discovery+, TV2000, ecc.

Strategia autonoma (nessuna lista di terzi):
 1. Scarica la pagina ufficiale della diretta
 2. Cerca nel sorgente: JSON-LD, __NEXT_DATA__, attributi video/source,
    e qualsiasi URL .m3u8 / .mpd presente nel player ufficiale
 3. Valida il primo manifest trovato
 4. Se non trova nulla, restituisce l'URL della pagina stessa con
    validated=False: la build non si rompe e il canale resta in playlist
    come "da verificare" in stats.json (il maintainer aggiorna l'adapter
    quando il player ufficiale cambia struttura).

Questo è il punto di estensione: quando un editore cambia player,
si aggiorna SOLO questo file, non tutta l'architettura.
"""
from __future__ import annotations

import json
import logging
import re

from bs4 import BeautifulSoup

from src.resolve.validator import validate_stream
from src.utils import http

log = logging.getLogger(__name__)

HLS_RE = re.compile(r"https?://[^\s\"'<>]+\.(?:m3u8|mpd)(?:\?[^\s\"'<>]*)?")


def _candidates_from_html(html: str) -> list[str]:
    urls: list[str] = []
    # 1) JSON-LD
    soup = BeautifulSoup(html, "lxml")
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string or "")
        except Exception:
            continue
        urls += HLS_RE.findall(json.dumps(data))
    # 2) __NEXT_DATA__ / JSON incorporato
    for tag in soup.find_all("script"):
        if tag.string and ("m3u8" in tag.string or "contentUrl" in tag.string):
            urls += HLS_RE.findall(tag.string)
    # 3) <video>/<source> e attributi data-*
    for tag in soup.find_all(["video", "source"]):
        for attr in ("src", "data-src", "data-url", "data-hls"):
            if tag.get(attr):
                urls += HLS_RE.findall(tag[attr])
    # 4) Qualsiasi .m3u8 nel sorgente grezzo (ultimo tentativo)
    urls += HLS_RE.findall(html)
    # Deduplica
    seen, out = set(), []
    for u in urls:
        u = u.replace("\\/", "/").rstrip(".,;")
        if u not in seen:
            seen.add(u)
            out.append(u)
    return out


def resolve_discovery(page_url: str) -> dict:
    r = http.get(page_url)
    if r is None or r.status_code != 200:
        log.warning("Discovery: pagina non raggiungibile %s", page_url)
        return {"stream_url": page_url, "validated": False, "detail": {"reason": "pagina non raggiungibile"}}
    candidates = _candidates_from_html(r.text)
    log.info("Discovery %s: %d candidati HLS", page_url, len(candidates))
    for url in candidates:
        check = validate_stream(url)
        if check["ok"]:
            return {"stream_url": url, "validated": True, "detail": check}
    if candidates:
        # Teniamo il primo candidato anche se non validato dal runner
        return {"stream_url": candidates[0], "validated": False,
                "detail": {"reason": "candidato trovato, validazione dal runner non riuscita"}}
    return {"stream_url": page_url, "validated": False,
            "detail": {"reason": "nessun HLS trovato nella pagina ufficiale: aggiornare l'adapter"}}
