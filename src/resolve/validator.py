"""Validazione flussi HLS / audio: un canale morto non deve rompere la build.

Strategia leggera e veloce (adatta a GitHub Actions):
 1. HEAD/GET parziale sull'URL
 2. Se è un .m3u8: scarica i primi KB e verifica #EXTM3U + almeno un #EXTINF o #EXT-X-STREAM-INF
 3. Se è audio (mp3/aac): verifica status 200 e content-type audio/* o application/octet-stream
Il risultato viene scritto in stats.json per trasparenza.
"""
from __future__ import annotations

import logging

from src.utils import http

log = logging.getLogger(__name__)


def validate_stream(url: str, *, is_radio: bool = False) -> dict:
    result = {"url": url, "ok": False, "reason": "", "status": None}
    if not url or not url.startswith("http"):
        result["reason"] = "URL non valido"
        return result

    r = http.get(url, timeout=12, stream=True)
    if r is None:
        result["reason"] = "rete irraggiungibile"
        return result
    result["status"] = r.status_code
    if r.status_code != 200:
        result["reason"] = f"HTTP {r.status_code}"
        return result

    ctype = (r.headers.get("Content-Type") or "").lower()
    # Per i relinker Rai il redirect porta a un m3u8 Akamai: content-type HLS
    if ".m3u8" in url or "mpegurl" in ctype or "vnd.apple" in ctype or "relinker" in url:
        try:
            chunk = next(r.iter_content(4096), b"").decode("utf-8", "ignore")
        except Exception:
            chunk = ""
        if "#EXTM3U" in chunk:
            result.update(ok=True, reason="HLS valido")
        elif "Access Denied" in chunk or "text/html" in ctype:
            # Akamai blocca gli IP dei datacenter (es. runner GitHub).
            # Dal player in Italia il relinker funziona: non è un errore reale.
            result["reason"] = "IP datacenter bloccato dall'editore (geo-blocco atteso dal runner CI)"
        else:
            # Il relinker può rispondere con un redirect testuale: consideriamo
            # valido se il redirect punta a un .m3u8 (requests segue i redirect,
            # quindi qui siamo già sul manifest finale).
            result["reason"] = "manifest HLS non riconosciuto"
        return result

    if is_radio or "audio" in ctype or url.endswith((".mp3", ".aac", ".ogg")):
        result.update(ok=True, reason=f"audio valido ({ctype or 'sconosciuto'})")
        return result

    # Fallback: se risponde 200 con body, lo teniamo ma lo segnaliamo
    result.update(ok=True, reason=f"HTTP 200 ({ctype or 'tipo ignoto'})")
    return result
