"""Costruttore playlist M3U (extended).

Formato per ogni canale:
  #EXTINF:-1 tvg-id="Rai1.it" tvg-name="Rai 1" tvg-logo="..." tvg-chno="1" group-title="TV - Generale" user-agent="raiplayappletv",001 - Rai 1
  #EXTVLCOPT:http-user-agent=raiplayappletv
  https://...

- Ordinamento: LCN crescente, poi nome (ordine LCN classico richiesto)
- Nome visualizzato: "{lcn:03d} - {name}" (numerazione nel nome)
- Header con url-tvg verso il file XMLTV pubblicato su GitHub Pages
- `user-agent`: TiviMate e molti player lo leggono dall'attributo EXTINF;
  #EXTVLCOPT:http-user-agent copre VLC. Necessario per i CDN che
  rifiutano player sconosciuti (es. relinker Rai dal 2026).
"""
from __future__ import annotations

GITHUB_USER = "ebaridellusato"
REPO = "italy-tv-radio-m3u-epg"
EPG_URL = f"https://{GITHUB_USER}.github.io/{REPO}/italy.xmltv.xml"


def display_name(ch: dict) -> str:
    return f"{int(ch['lcn']):03d} - {ch['name']}"


def build_m3u(channels: list[dict], epg_url: str = EPG_URL) -> str:
    ordered = sorted(channels, key=lambda c: (int(c["lcn"]), c["name"].lower()))
    lines = [
        "#EXTM3U url-tvg=\"{}\" x-tvg-url=\"{}\"".format(epg_url, epg_url),
        f"#PLAYLIST: Italia TV e Radio in chiaro - {GITHUB_USER}/{REPO}",
        "",
    ]
    for ch in ordered:
        attrs = [
            f'tvg-id="{ch["tvg_id"]}"',
            f'tvg-name="{ch["name"]}"',
        ]
        if ch.get("logo"):
            attrs.append(f'tvg-logo="{ch["logo"]}"')
        attrs.append(f'tvg-chno="{ch["lcn"]}"')
        group = ch.get("category") or ("Radio" if int(ch["lcn"]) >= 100 else "TV")
        attrs.append(f'group-title="{group}"')
        ua = ch.get("user_agent")
        if ua:
            attrs.append(f'user-agent="{ua}"')
        lines.append(f"#EXTINF:-1 {' '.join(attrs)},{display_name(ch)}")
        if ua:
            lines.append(f"#EXTVLCOPT:http-user-agent={ua}")
        lines.append(ch["stream_url"])
        lines.append("")
    return "\n".join(lines)
