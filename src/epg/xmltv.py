"""Costruttore XMLTV standard (DTD xmltv.dtd).

Struttura obbligatoria:
  <?xml version="1.0" encoding="UTF-8"?>
  <!DOCTYPE tv SYSTEM "xmltv.dtd">
  <tv generator-info-name="...">
    <channel id="Rai1.it">...</channel>   <- prima TUTTI i canali
    <programme start="..." stop="..." channel="Rai1.it">...</programme>
  </tv>
Gli orari sono sempre con offset esplicito (Europe/Rome).
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from xml.dom import minidom

from src.utils.timeutil import to_xmltv

GENERATOR = "italy-tv-radio-m3u-epg 1.0 (ebaridellusato)"


def build_xmltv(channels: list[dict], programmes: list[dict]) -> str:
    tv = ET.Element("tv", {"generator-info-name": GENERATOR, "source-info-name": "RaiPlay / Mediaset Infinity (ufficiali)"})
    for ch in channels:
        el = ET.SubElement(tv, "channel", {"id": ch["tvg_id"]})
        ET.SubElement(el, "display-name", {"lang": "it"}).text = ch["name"]
        if ch.get("logo"):
            ET.SubElement(el, "icon", {"src": ch["logo"]})
        ET.SubElement(el, "url").text = ch.get("official_url", "")

    for p in programmes:
        el = ET.SubElement(tv, "programme", {
            "start": to_xmltv(p["start"]),
            "stop": to_xmltv(p["stop"]),
            "channel": p["channel_id"],
        })
        ET.SubElement(el, "title", {"lang": "it"}).text = p["title"]
        if p.get("description"):
            ET.SubElement(el, "desc", {"lang": "it"}).text = p["description"]
        if p.get("category"):
            ET.SubElement(el, "category", {"lang": "it"}).text = p["category"]
        if p.get("episode"):
            ep = ET.SubElement(el, "episode-num", {"system": "onscreen"})
            ep.text = p["episode"]

    rough = ET.tostring(tv, encoding="utf-8")
    pretty = minidom.parseString(rough).toprettyxml(indent="  ", encoding="UTF-8")
    text = pretty.decode("utf-8")
    # Inserisce il DOCTYPE subito dopo la dichiarazione XML
    text = text.replace(
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE tv SYSTEM "xmltv.dtd">',
        1,
    )
    return text
