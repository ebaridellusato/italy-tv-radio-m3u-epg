#!/usr/bin/env python3
"""Valida struttura M3U e XMLTV generati (usato anche in CI).

Controlli:
 - M3U: inizia con #EXTM3U, ogni #EXTINF è seguito da un URL http(s),
   tvg-id presenti e univoci, ordinamento LCN crescente.
 - XMLTV: XML ben formato, <channel> prima dei <programme>,
   ogni programme ha start/stop/channel validi e channel esistente.
"""
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET


def validate_m3u(path: str) -> list[str]:
    errors = []
    lines = open(path, encoding="utf-8").read().splitlines()
    if not lines or not lines[0].startswith("#EXTM3U"):
        errors.append("M3U: manca l'header #EXTM3U")
    ids, lcn = set(), []
    for i, line in enumerate(lines):
        if line.startswith("#EXTINF"):
            if 'tvg-id="' not in line:
                errors.append(f"M3U riga {i+1}: manca tvg-id")
            for token in line.split():
                if token.startswith('tvg-id="'):
                    tid = token.split('"')[1]
                    if tid in ids:
                        errors.append(f"M3U riga {i+1}: tvg-id duplicato {tid}")
                    ids.add(tid)
                if token.startswith('tvg-chno="'):
                    lcn.append(int(token.split('"')[1]))
            # Il URL segue EXTINF, ignorando direttive interne (#EXTVLCOPT, #KODIPROP...)
            j = i + 1
            while j < len(lines) and lines[j].startswith("#"):
                j += 1
            nxt = lines[j] if j < len(lines) else ""
            if not nxt.startswith("http"):
                errors.append(f"M3U riga {i+1}: URL mancante o non http dopo #EXTINF")
    if lcn != sorted(lcn):
        errors.append("M3U: i canali non sono in ordine LCN crescente")
    return errors


def validate_xmltv(path: str) -> list[str]:
    errors = []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        return [f"XMLTV: XML non valido: {exc}"]
    if root.tag != "tv":
        errors.append("XMLTV: elemento radice deve essere <tv>")
    channel_ids = {c.get("id") for c in root.findall("channel")}
    if not channel_ids:
        errors.append("XMLTV: nessun <channel>")
    # Tutti i channel devono precedere i programme
    seen_programme = False
    for child in root:
        if child.tag == "programme":
            seen_programme = True
            if not child.get("start") or not child.get("stop") or not child.get("channel"):
                errors.append("XMLTV: programme senza start/stop/channel")
            if child.get("channel") not in channel_ids:
                errors.append(f"XMLTV: programme per canale sconosciuto {child.get('channel')}")
        elif child.tag == "channel" and seen_programme:
            errors.append("XMLTV: <channel> dopo <programme> (ordine non standard)")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--playlist", default="playlist/italy.m3u")
    ap.add_argument("--xmltv", default="playlist/italy.xmltv.xml")
    args = ap.parse_args()
    errors = validate_m3u(args.playlist) + validate_xmltv(args.xmltv)
    if errors:
        print("ERRORI:")
        for e in errors:
            print(" -", e)
        return 1
    print("OK: M3U e XMLTV validi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
