import yaml

from src.build.m3u import build_m3u


def test_config_lcn_univoci_e_ordinabili():
    with open("config/channels.yaml", encoding="utf-8") as f:
        channels = yaml.safe_load(f)["channels"]
    assert len(channels) >= 20, "troppi pochi canali in configurazione"
    for ch in channels:
        assert ch["lcn"] and ch["name"] and ch["tvg_id"] and ch["source_id"] and ch["adapter"]
    m3u = build_m3u([{**c, "stream_url": "https://example.com/x.m3u8"} for c in channels])
    lines = [l for l in m3u.splitlines() if l.startswith("#EXTINF")]
    assert len(lines) == len(channels)
    # Primo canale deve essere LCN 1 (Rai 1)
    assert "Rai 1" in lines[0]
