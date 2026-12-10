# 🇮🇹 italy-tv-radio-m3u-epg

**Playlist M3U dei canali TV e Radio italiani in chiaro + guida TV XMLTV auto-aggiornante.**

100% originale e autonomo: nessuna lista mantenuta da terzi. Il sistema estrae i
dati direttamente dai siti ufficiali degli editori (RaiPlay, Mediaset Infinity,
La7, Discovery+, TV2000, radio ufficiali) e integra solo flussi HLS pubblici in
chiaro. La playlist segue l'**ordine LCN classico** italiano con la numerazione
nel nome del canale (`001 - Rai 1`).

---

## 📺 URL pronti all'uso (dopo la pubblicazione su GitHub Pages)

| File | URL |
|---|---|
| Playlist M3U | `https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.m3u` |
| Guida TV XMLTV | `https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.xmltv.xml` |
| Statistiche build | [`playlist/stats.json`](playlist/stats.json) |

## 📱 Come usarla nel tuo player

Nel tuo player preferito (TiviMate, OTT Navigator, Televizo, VLC, IPTVnator…)

1. **Aggiungi playlist da URL** → incolla l'URL della playlist M3U.
2. **Guida TV (EPG)** → incolla l'URL XMLTV.
3. Fatto: i canali arrivano già in ordine LCN con numerazione nel nome.

## 🚀 Perché questo progetto è diverso

| Approccio comune | Questo progetto |
|---|---|
| Copia liste di terzi che spariscono | **Zero dipendenze esterne**: solo domini ufficiali Rai/Mediaset/Discovery/La7/TV2000 |
| URL Akamai tokenizzati che scadono in poche ore | **Relinker Rai** (entry-point stabile) e CDN Mediaset senza token |
| Guide TV da aggregatori non ufficiali | EPG preso dalle **pagine guida ufficiali** RaiPlay e Mediaset Infinity |
| Build che si rompe se un canale è giù | Un canale non valido finisce in `stats.json`, la build continua |
| Guida vuota quando un editore è offline | **Cache**: resta l'ultima XMLTV valida |

## 🏗️ Architettura

```
config/channels.yaml ─► src/resolve (adapter per editore)
                       ─► src/discover (scoperta dai player ufficiali)
                       ─► src/epg (palinsesti ufficiali → XMLTV)
                       ─► src/build (M3U ordine LCN + XMLTV)
                       ─► GitHub Actions ogni 6 ore ─► GitHub Pages
```

Dettagli completi in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## 📥 Importare il progetto sul tuo account GitHub

Procedura illustrata passo-passo: **[`docs/IMPORTAZIONE-GITHUB.md`](docs/IMPORTAZIONE-GITHUB.md)**

## 🖥️ Uso da riga di comando

```bash
pip install -r requirements.txt

# build completa (rete + EPG)
python -m src.main --config config/channels.yaml --out playlist/

# build offline (solo URL stabili, per test)
python -m src.main --offline --out playlist/

# validazione struttura M3U + XMLTV
python scripts/validate_streams.py

# test
python -m pytest -q
```

## 📋 Canali inclusi

**TV attivi (LCN 1–58):** Rai 1, Rai 2, Rai 3, La7, Rete 4, Canale 5, Italia 1,
Rai 4, Rai 5, Rai Movie, Rai Premium, TV2000, Mediaset 20, Iris, Twentyseven,
La5, Cine34, Top Crime, Boing, Cartoonito, Rai Gulp, Rai Yoyo, Rai News 24,
Rai Storia, Rai Cultura, Rai Sport, TGCOM24, Mediaset Extra.

**Radio (LCN 101+):** Rai Radio 1/2/3/Live/Classica, Radio 105, R101,
Virgin Radio, Radio Monte Carlo, Radio Norba, Radio Deejay, Radio Capital,
m2o, Radio Italia, RTL 102.5, Radio Kiss Kiss, RDS, Radio 24…

> **Nota trasparenza:** i canali Discovery+ (TV8, Nove, Cielo, Real Time,
> Food Network, Giallo, Focus, DMAX) richiedono ora un **account
> discoveryplus.it**: l'editore non pubblica più flussi HLS aperti.
> Sono presenti in `config/channels.yaml` con `enabled: false` e verranno
> riattivati automaticamente al primo aggiornamento quando l'editore
> ripubblicherà stream pubblici. La7 usa l'unico HLS ufficiale disponibile
> (FairPlay: pieno su Safari/iOS; su VLC/Android può non riprodursi).

Catalogo completo: [`config/channels.yaml`](config/channels.yaml).

## ⚖️ Note legali

- Solo flussi **pubblici in chiaro**: nessun DRM, paywall o aggiramento geo-blocco.
- Marchi, loghi e contenuti appartengono ai rispettivi editori (Rai, Mediaset, …);
  questo progetto si limita a referenziarli per l'identificazione dei canali.
- Licenza MIT per il codice — vedi [`LICENSE`](LICENSE).

## 🤝 Contribuire

Vedi [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md). Problemi comuni:
[`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md).
