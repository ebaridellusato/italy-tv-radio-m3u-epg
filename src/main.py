"""Orchestratore: config -> resolve flussi -> valida -> M3U + XMLTV.

Uso:
  python -m src.main --config config/channels.yaml --out playlist/
  python -m src.main --offline          # usa solo gli URL stabili, nessuna rete
  python -m src.main --skip-epg         # solo playlist, niente guida

Architettura (ogni fase è indipendente e testabile):
  discover/  -> scopre cosa offre l'editore (pagine ufficiali)
  resolve/   -> trasforma source_id in URL HLS stabile + valida
  epg/       -> scarica i palinsesti ufficiali e li normalizza
  build/     -> scrive M3U (ordine LCN) e XMLTV standard
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

import yaml

from src.build.m3u import build_m3u
from src.build.stats import build_stats, write_stats
from src.discover.discovery import resolve_discovery
from src.discover.radio import resolve_radio
from src.epg.mediaset_epg import grab_mediaset_epg
from src.epg.normalizer import normalize_programmes
from src.epg.rai_epg import grab_rai_epg
from src.epg.xmltv import build_xmltv
from src.resolve.mediaset_cdn import resolve_mediaset
from src.resolve.rai_relinker import resolve_rai

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("main")


def load_channels(config_path: str) -> list[dict]:
    with open(config_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    channels = data.get("channels", [])
    disabled = [c["name"] for c in channels if not c.get("enabled", True)]
    if disabled:
        log.info("Canali disabilitati (flusso ufficiale non più pubblico): %s", ", ".join(disabled))
    return [c for c in channels if c.get("enabled", True)]


def resolve_channel(ch: dict, offline: bool) -> dict:
    adapter = ch.get("adapter")
    source_id = str(ch.get("source_id", ""))
    if offline:
        # Senza rete: costruiamo comunque gli URL stabili noti
        if adapter == "rai_relinker":
            from src.resolve.rai_relinker import build_relinker_url
            return {"stream_url": build_relinker_url(source_id), "validated": False, "detail": {"reason": "offline"}}
        if adapter == "mediaset_cdn":
            from src.resolve.mediaset_cdn import PRIMARY
            return {"stream_url": PRIMARY.format(code=source_id), "validated": False, "detail": {"reason": "offline"}}
        return {"stream_url": source_id, "validated": False, "detail": {"reason": "offline"}}

    if adapter == "rai_relinker":
        return resolve_rai(source_id)
    if adapter == "mediaset_cdn":
        return resolve_mediaset(source_id)
    if adapter == "radio":
        return resolve_radio(source_id)
    if adapter == "discovery":
        return resolve_discovery(source_id)
    log.warning("Adapter sconosciuto %s per %s", adapter, ch.get("name"))
    return {"stream_url": source_id, "validated": False, "detail": {"reason": f"adapter {adapter} sconosciuto"}}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Genera playlist M3U + XMLTV Italia")
    ap.add_argument("--config", default="config/channels.yaml")
    ap.add_argument("--out", default="playlist")
    ap.add_argument("--offline", action="store_true", help="Nessuna chiamata di rete")
    ap.add_argument("--skip-epg", action="store_true", help="Genera solo la playlist")
    ap.add_argument("--epg-url", default=None, help="URL EPG da scrivere nell'header M3U")
    args = ap.parse_args(argv)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    channels_cfg = load_channels(args.config)
    log.info("Canali in configurazione: %d", len(channels_cfg))

    resolved = []
    for ch in channels_cfg:
        res = resolve_channel(ch, offline=args.offline)
        resolved.append({**ch, **res})
        log.info("[%03d] %s -> %s", int(ch["lcn"]), ch["name"], "OK" if res["validated"] else "non validato")

    m3u_text = build_m3u(resolved, epg_url=args.epg_url) if args.epg_url else build_m3u(resolved)
    (out_dir / "italy.m3u").write_text(m3u_text, encoding="utf-8")
    log.info("Scritta %s", out_dir / "italy.m3u")

    programmes: list[dict] = []
    notes: list[str] = []
    if not args.skip_epg and not args.offline:
        raw = []
        try:
            raw += grab_rai_epg()
        except Exception as exc:
            notes.append(f"RaiPlay EPG: {exc}")
        try:
            raw += grab_mediaset_epg()
        except Exception as exc:
            notes.append(f"Mediaset EPG: {exc}")
        programmes = normalize_programmes(raw)
        log.info("Programmi EPG normalizzati: %d", len(programmes))

        # Resilienza: se oggi le guide non rispondono, tieni l'ultima valida
        xmltv_path = out_dir / "italy.xmltv.xml"
        if programmes:
            xmltv_path.write_text(build_xmltv(resolved, programmes), encoding="utf-8")
            log.info("Scritta %s", xmltv_path)
        elif xmltv_path.exists():
            notes.append("Guide ufficiali non raggiungibili: mantenuta l'ultima XMLTV valida in cache.")
            log.warning("Nessun programma oggi: mantenuta la cache esistente")
        else:
            # Prima build senza rete: genera una guida con i soli canali
            # (valida per struttura, senza programmi) così i player non si rompono.
            xmltv_path.write_text(build_xmltv(resolved, []), encoding="utf-8")
            notes.append("Prima build senza programmi EPG: XMLTV con soli canali.")
    elif args.offline:
        # In offline generiamo comunque un XMLTV strutturale per i test locali
        xmltv_path = out_dir / "italy.xmltv.xml"
        if not xmltv_path.exists():
            xmltv_path.write_text(build_xmltv(resolved, []), encoding="utf-8")

    stats = build_stats(resolved, programmes, notes=notes)
    write_stats(str(out_dir / "stats.json"), stats)
    log.info("Scritta %s (validati %d/%d)", out_dir / "stats.json", stats["channels_validated"], stats["channels_total"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
