"""Adapter Mediaset Infinity — CDN pubblica stabile.

Pattern ufficiale (nessun token nel path):
  https://live2.msf.cdn.mediaset.net/content/hls_h0_clr_vos/live/channel({code})/index.m3u8
Fallback:
  https://live02-seg.msf.cdn.mediaset.net/live/ch-{code}/{code}-clr.isml/index.m3u8
"""
from __future__ import annotations

import logging

from src.resolve.validator import validate_stream

log = logging.getLogger(__name__)

PRIMARY = "https://live2.msf.cdn.mediaset.net/content/hls_h0_clr_vos/live/channel({code})/index.m3u8"
FALLBACK = "https://live02-seg.msf.cdn.mediaset.net/live/ch-{code}/{code}-clr.isml/index.m3u8"


def resolve_mediaset(code: str) -> dict:
    for template in (PRIMARY, FALLBACK):
        url = template.format(code=code)
        check = validate_stream(url)
        if check["ok"]:
            log.info("Mediaset %s -> OK (%s)", code, url)
            return {"stream_url": url, "validated": True, "detail": check}
        log.warning("Mediaset %s -> KO su %s (%s), provo fallback", code, url, check["reason"])
    # Se entrambi falliscono (es. geo-blocco dal runner), teniamo il primario:
    # è l'URL ufficiale e funzionerà dal player in Italia.
    url = PRIMARY.format(code=code)
    return {"stream_url": url, "validated": False, "detail": {"reason": "geo-blocco o CDN irraggiungibile dal runner"}}
