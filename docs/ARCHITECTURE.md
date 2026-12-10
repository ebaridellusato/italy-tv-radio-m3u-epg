# Architettura del sistema

```
┌──────────────────────────────────────────────────────────────┐
│  SORGENTI UFFICIALI (solo domini degli editori)              │
│  raiplay.it · mediasetplay.mediaset.it · la7.it ·            │
│  discoveryplus.it · tv2000.it · icecast delle radio          │
└──────────────────┬───────────────────────────────────────────┘
                   │  HTTPS (pagine pubbliche, nessun login)
                   ▼
┌──────────────────────────────────────────────────────────────┐
│  DISCOVER  src/discover/                                     │
│  rai.py · mediaset.py · discovery.py · radio.py              │
│  Scopre dirette, nomi, loghi e candidati HLS dai player       │
│  ufficiali (JSON-LD, __NEXT_DATA__, <video>/<source>)        │
└──────────────────┬───────────────────────────────────────────┘
                   ▼
┌──────────────────────────────────────────────────────────────┐
│  RESOLVE  src/resolve/                                       │
│  rai_relinker.py   cont_id → URL relinker STABILE            │
│                    (mai il token Akamai effimero)            │
│  mediaset_cdn.py   codice → CDN pubblica stabile             │
│  validator.py      HEAD + controllo #EXTM3U / audio          │
└──────────────────┬───────────────────────────────────────────┘
                   ▼
┌──────────────────────────────────────────────────────────────┐
│  CONFIG  config/channels.yaml                                │
│  LCN classico · tvg_id · publisher · adapter · source_id     │
│  Ordine finale: LCN crescente, nome "001 - Rai 1"            │
└──────────────────┬───────────────────────────────────────────┘
                   ▼
┌──────────────────────────────────────────────────────────────┐
│  EPG  src/epg/                                               │
│  rai_epg.py · mediaset_epg.py  (pagine guida ufficiali)      │
│  normalizer.py  date Europe/Rome, dedup, no sovrapposizioni  │
│  xmltv.py       XMLTV standard (xmltv.dtd, offset esplicito) │
│  Resilienza: se una guida non risponde → ultima valida in    │
│  cache. Mai una guida vuota in produzione.                   │
└──────────────────┬───────────────────────────────────────────┘
                   ▼
┌──────────────────────────────────────────────────────────────┐
│  BUILD  src/build/  →  playlist/italy.m3u + italy.xmltv.xml  │
│  + stats.json (trasparenza: validati / non validati)         │
└──────────────────┬───────────────────────────────────────────┘
                   ▼
┌──────────────────────────────────────────────────────────────┐
│  GITHUB ACTIONS  .github/workflows/update.yml                │
│  Ogni 6 ore: build → valida → commit → GitHub Pages          │
│  URL: https://ebaridellusato.github.io/italy-tv-radio-       │
│       m3u-epg/italy.m3u  e  .../italy.xmltv.xml              │
└──────────────────────────────────────────────────────────────┘
```

## Perché questa architettura è "autonoma"

1. **Nessuna lista di terzi.** Ogni URL nasce da un `source_id` stabile
   dichiarato in `channels.yaml` e risolto contro il dominio ufficiale
   dell'editore. Se un progetto esterno sparisce, noi non ce ne accorgiamo.
2. **URL stabili, non token.** Rai usa il relinker (redirect), Mediaset
   una CDN senza token nel path. La playlist resta valida per mesi;
   il token effimero non viene mai scritto nel repo.
3. **Un adapter per editore.** Quando un player ufficiale cambia,
   si aggiorna un solo file in `src/discover/` o `src/resolve/`.
4. **La build non si rompe mai per un canale.** Un flusso giù viene
   segnalato in `stats.json`, non fa fallire l'intera playlist.
5. **EPG con cache.** Se oggi RaiPlay non risponde, i player continuano
   a mostrare la guida di ieri invece del vuoto.

## Flusso dati in una build

```
channels.yaml ──► per ogni canale: adapter.resolve(source_id)
                ──► validator.validate_stream(url)
                ──► build_m3u()        → playlist/italy.m3u
                ──► grab_rai_epg() + grab_mediaset_epg()
                ──► normalize_programmes()
                ──► build_xmltv()      → playlist/italy.xmltv.xml
                ──► build_stats()      → playlist/stats.json
```

## Sicurezza e legalità

- Solo flussi **pubblici in chiaro** degli editori. Nessun aggiramento
  di DRM, paywall o geo-blocco: se un flusso è geo-limitato, resta
  geo-limitato e la playlist lo segnala.
- Nessun token, cookie o credenziale nel repo (`.gitignore` + review).
- Loghi e marchi restano degli editori; la playlist li referenzia
  per identificare il canale, come fanno tutti i player EPG.
