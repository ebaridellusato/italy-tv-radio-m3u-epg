"""Adapter RaiPlay — relinker ufficiale.

Il relinker è l'entry-point STABILE: 
  https://mediapolis.rai.it/relinker/relinkerServlet.htm?cont={id}&output=45&forceUserAgent=raiplayappletv.m3u8
risponde con un redirect 302 verso un URL Akamai tokenizzato che scade
in poche ore. Per questo in playlist mettiamo l'URL del relinker (stabile),
non quello tokenizzato (effimero). Il player segue il redirect da solo.

Questo adapter:
 - costruisce l'URL relinker dal cont_id
 - lo valida seguendo il redirect fino al manifest HLS
 - NON salva mai il token Akamai nei file del repo
"""
from __future__ import annotations

import logging

from src.resolve.validator import validate_stream

log = logging.getLogger(__name__)

RELINKER = "https://mediapolis.rai.it/relinker/relinkerServlet.htm"


def build_relinker_url(cont_id: str, output: str = "45") -> str:
    return f"{RELINKER}?cont={cont_id}&output={output}&forceUserAgent=raiplayappletv.m3u8"


def resolve_rai(cont_id: str) -> dict:
    url = build_relinker_url(cont_id)
    check = validate_stream(url)
    log.info("Rai cont=%s -> %s (%s)", cont_id, "OK" if check["ok"] else "KO", check["reason"])
    # Anche se la validazione fallisce (es. geo-blocco dal runner CI),
    # conserviamo l'URL relinker: dal player in Italia funzionerà.
    # La playlist non deve perdere canali per un controllo dal datacenter.
    return {"stream_url": url, "validated": check["ok"], "detail": check}
