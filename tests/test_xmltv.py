import xml.etree.ElementTree as ET
from datetime import datetime
from zoneinfo import ZoneInfo

from src.epg.normalizer import normalize_programmes
from src.epg.xmltv import build_xmltv

ROME = ZoneInfo("Europe/Rome")


def test_xmltv_struttura_standard():
    channels = [{"tvg_id": "Rai1.it", "name": "Rai 1", "logo": "https://example.com/r1.png"}]
    programmes = [{
        "channel_id": "Rai1.it", "title": "TG1", "description": "Notizie",
        "category": "News", "episode": "",
        "start": datetime(2026, 12, 10, 20, 0, tzinfo=ROME),
        "stop": datetime(2026, 12, 10, 20, 30, tzinfo=ROME),
    }]
    xml = build_xmltv(channels, programmes)
    assert '<!DOCTYPE tv SYSTEM "xmltv.dtd">' in xml
    root = ET.fromstring(xml.split("\n", 2)[-1] if xml.startswith("<?xml") else xml)
    assert root.tag == "tv"
    assert root.find("channel").get("id") == "Rai1.it"
    prog = root.find("programme")
    assert prog.get("channel") == "Rai1.it"
    assert prog.get("start").endswith("+0100") or prog.get("start").endswith("+0200")


def test_normalizer_scarti_e_ordina():
    raw = [
        {"channel_id": "Rai1.it", "title": "B", "start": "2026-12-10 21:00:00", "stop": "2026-12-10 22:00:00"},
        {"channel_id": "Rai1.it", "title": "A", "start": "2026-12-10 20:00:00", "stop": "2026-12-10 21:00:00"},
        {"channel_id": "Rai1.it", "title": "Sovrapposto", "start": "2026-12-10 20:30:00", "stop": "2026-12-10 21:30:00"},
        {"channel_id": "Rai1.it", "title": "Senza fine", "start": "2026-12-10 22:00:00", "stop": ""},
    ]
    out = normalize_programmes(raw)
    assert [p["title"] for p in out] == ["A", "B"]
