"""Adapter Mediaset Infinity — CDN pubbliche stabili.

Catena di fallback (nessun token nel path):
  1. https://live2.msf.cdn.mediaset.net/content/hls_h0_clr_vos/live/channel({code})/index.m3u8
  2. https://live2-mediaset-it.akamaized.net/content/hls_h0_clr_vos/live/channel({code})/index.m3u8
  3. https://live02-seg.msf.cdn.mediaset.net/live/ch-{code}/{code}-clr.isml/index.m3u8
La playlist include `user-agent="Mozilla/5.0"` per i canali Mediaset:
alcuni CDN rifiutano player non riconosciuti (errore tipico in TiviMate:
"httpdatasourceexception" = 403/blocco a monte).
"""
from __future__ import annotations

import logging

from src.resolve.validator import validate_stream

log = logging.getLogger(__name__)

PRIMARY = "https://live2.msf.cdn.mediaset.net/content/hls_h0_clr_vos/live/channel({code})/index.m3u8"
FALLBACK_AKAMAI = "https://live2-mediaset-it.akamaized.net/content/hls_h0_clr_vos/live/channel({code})/index.m3u8"
FALLBACK_SEG = "https://live02-seg.msf.cdn.mediaset.net/live/ch-{code}/{code}-clr.isml/index.m3u8"

FALLBACKS = (FALLBACK_AKAMAI, FALLBACK_SEG)


def resolve_mediaset(code: str) -> dict:
    for template in (PRIMARY, *FALLBACKS):
        url = template.format(code=code)
        check = validate_stream(url)
        if check["ok"]:
            log.info("Mediaset %s -> OK (%s)", code, url)
            return {"stream_url": url, "validated": True, "detail": check}
        log.warning("Mediaset %s -> KO su %s (%s), provo fallback", code, url, check["reason"])
    # Se tutti falliscono (es. geo-blocco dal runner), teniamo il primario:
    # è l'URL ufficiale e funzionerà dal player in Italia.
    url = PRIMARY.format(code=code)
    return {"stream_url": url, "validated": False, "detail": {"reason": "geo-blocco o CDN irraggiungibile dal runner"}}
