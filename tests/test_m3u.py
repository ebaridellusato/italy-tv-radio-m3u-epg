from src.build.m3u import build_m3u, display_name


def _ch(lcn, name, tid):
    return {"lcn": lcn, "name": name, "tvg_id": tid, "stream_url": "https://example.com/x.m3u8", "category": "Generale"}


def test_ordine_lcn_e_numerazione_nel_nome():
    m3u = build_m3u([_ch(5, "Canale 5", "Canale5.it"), _ch(1, "Rai 1", "Rai1.it"), _ch(4, "Rete 4", "Rete4.it")])
    assert m3u.startswith("#EXTM3U")
    assert m3u.index("001 - Rai 1") < m3u.index("004 - Rete 4") < m3u.index("005 - Canale 5")
    assert 'tvg-id="Rai1.it"' in m3u
    assert 'tvg-chno="1"' in m3u
    assert "url-tvg=" in m3u.splitlines()[0]


def test_display_name():
    assert display_name({"lcn": 7, "name": "La7"}) == "007 - La7"
    assert display_name({"lcn": 101, "name": "Rai Radio 1"}) == "101 - Rai Radio 1"
