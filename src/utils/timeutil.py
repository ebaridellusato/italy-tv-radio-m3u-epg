"""Gestione fusi orari per XMLTV (sempre con offset esplicito)."""
from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

ROME = ZoneInfo("Europe/Rome")


def to_xmltv(dt: datetime) -> str:
    """20261210120000 +0100 — formato XMLTV con offset, mai ambiguo."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ROME)
    dt = dt.astimezone(ROME)
    return dt.strftime("%Y%m%d%H%M%S %z")


def now_rome() -> datetime:
    return datetime.now(ROME)


def parse_any(value: str) -> datetime | None:
    """Prova a interpretare i formati data più comuni delle guide ufficiali."""
    if not value:
        return None
    value = value.strip()
    for fmt in (
        "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M",
        "%H:%M", "%Y%m%d%H%M%S %z", "%Y%m%d%H%M%S",
    ):
        try:
            dt = datetime.strptime(value.replace("Z", "+0000"), fmt)
            return dt if dt.tzinfo else dt.replace(tzinfo=ROME)
        except ValueError:
            continue
    # ISO con offset tipo +01:00
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
