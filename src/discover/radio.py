"""Adapter Radio: valida gli endpoint Icecast/HLS ufficiali.

Le radio italiane in chiaro espongono quasi sempre un flusso MP3/AAC
pubblico (Icecast). L'adapter:
 - valida l'endpoint dichiarato in channels.yaml
 - se l'endpoint è morto, prova le varianti https/http e .mp3/.aac
 - non inventa mai URL: se nulla risponde, tiene l'originale e lo segnala
"""
from __future__ import annotations

import logging

from src.resolve.validator import validate_stream

log = logging.getLogger(__name__)


def resolve_radio(url: str) -> dict:
    check = validate_stream(url, is_radio=True)
    if check["ok"]:
        return {"stream_url": url, "validated": True, "detail": check}
    # Varianti comuni (stesso host, protocollo/estensione diversa)
    variants = []
    if url.startswith("https://"):
        variants.append(url.replace("https://", "http://", 1))
    if url.endswith(".mp3"):
        variants.append(url[:-4] + ".aac")
    elif url.endswith(".aac"):
        variants.append(url[:-4] + ".mp3")
    for v in variants:
        c = validate_stream(v, is_radio=True)
        if c["ok"]:
            log.info("Radio: usata variante valida %s", v)
            return {"stream_url": v, "validated": True, "detail": c}
    log.warning("Radio: endpoint non validato %s (%s)", url, check["reason"])
    return {"stream_url": url, "validated": False, "detail": check}
