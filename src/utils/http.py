"""Client HTTP condiviso: retry, timeout e User-Agent realistico.

Tutti gli adapter passano di qui: un solo punto per gestire
rate-limit, errori di rete e log. Mai bloccare la build per un
singolo canale: gli errori vengono registrati e si continua.
"""
from __future__ import annotations

import logging
import time

import requests

log = logging.getLogger(__name__)

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)

_session: requests.Session | None = None


def session() -> requests.Session:
    global _session
    if _session is None:
        _session = requests.Session()
        _session.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "it-IT,it;q=0.9"})
    return _session


def get(url: str, *, timeout: int = 15, retries: int = 3, stream: bool = False, **kw):
    """GET con retry esponenziale. Restituisce Response o None."""
    last = None
    for attempt in range(retries):
        try:
            r = session().get(url, timeout=timeout, stream=stream, **kw)
            if r.status_code < 500:
                return r
            last = r
            log.warning("HTTP %s su %s (tentativo %d)", r.status_code, url, attempt + 1)
        except requests.RequestException as exc:  # rete, DNS, timeout
            last = exc
            log.warning("Errore rete su %s: %s (tentativo %d)", url, exc, attempt + 1)
        if attempt < retries - 1:
            time.sleep(2 ** attempt)
    log.error("Fallito dopo %d tentativi: %s -> %r", retries, url, last)
    return None


def head(url: str, *, timeout: int = 10) -> requests.Response | None:
    try:
        return session().head(url, timeout=timeout, allow_redirects=True)
    except requests.RequestException as exc:
        log.warning("HEAD fallita su %s: %s", url, exc)
        return None
