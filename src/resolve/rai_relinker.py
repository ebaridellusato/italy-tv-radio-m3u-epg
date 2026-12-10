"""Adapter RaiPlay — relinker ufficiale.

Il relinker è l'entry-point STABILE: 
  https://mediapolis.rai.it/relinker/relinkerServlet.htm?cont={id}&output=7&forceUserAgent=raiplayappletv
risponde con un redirect verso il manifest HLS. Dal settembre 2026 il
relinker è gate per IP italiano e rifiuta User-Agent sconosciuti con 403:
per questo la playlist include `user-agent="raiplayappletv"` per ogni
canale Rai (attributo letto da TiviMate e dalla maggior parte dei player;
il pattern è verificato su TiviMate 5.x). Da PC fuori Italia il relinker
può comunque rifiutare: è geo-restrizione, non un link rotto.

Questo adapter:
 - costruisce l'URL relinker dal cont_id
 - lo valida seguendo il redirect fino al manifest HLS
 - NON salva mai il token effimero nei file del repo
"""
from __future__ import annotations

import logging

from src.resolve.validator import validate_stream

log = logging.getLogger(__name__)

RELINKER = "https://mediapolis.rai.it/relinker/relinkerServlet.htm"
RAI_USER_AGENT = "raiplayappletv"


def build_relinker_url(cont_id: str, output: str = "7") -> str:
    return f"{RELINKER}?cont={cont_id}&output={output}&forceUserAgent={RAI_USER_AGENT}"


def resolve_rai(cont_id: str) -> dict:
    url = build_relinker_url(cont_id)
    check = validate_stream(url)
    log.info("Rai cont=%s -> %s (%s)", cont_id, "OK" if check["ok"] else "KO", check["reason"])
    # Anche se la validazione fallisce (es. geo-blocco dal runner CI),
    # conserviamo l'URL relinker: dal player in Italia funzionerà.
    # La playlist non deve perdere canali per un controllo dal datacenter.
    return {"stream_url": url, "validated": check["ok"], "detail": check}
