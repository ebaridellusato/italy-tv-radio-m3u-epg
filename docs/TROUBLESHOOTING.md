# Risoluzione problemi

| Sintomo | Causa probabile | Soluzione |
|---|---|---|
| Un canale Rai non parte in VLC | Il relinker ha cambiato `output` | In `src/resolve/rai_relinker.py` prova `output=54` o `62`; rigenera e verifica con `scripts/validate_streams.py` |
| Mediaset: 403 dal runner CI | Geo-blocco del datacenter GitHub | Normale: l'URL è corretto, dal player in Italia funziona. Controlla `stats.json` → `channels_unvalidated` |
| Guida TV vuota su un canale | Il grabber non ha trovato programmi per quel `tvg_id` | Verifica che `tvg-id` in M3U = `<channel id>` in XMLTV; controlla gli alias in `src/epg/rai_epg.py` / `mediaset_epg.py` |
| Orari sballati di 1 ora | Fuso orario del player | Imposta `tvg-shift="-1"` nel player, oppure `tvg_shift` in `config/epg_sources.yaml` |
| GitHub Pages 404 | Pages non abilitato o workflow non eseguito | Settings → Pages → Source: *GitHub Actions*; poi Actions → *Aggiorna playlist* → Run workflow |
| Actions fallisce su `git push` | Permessi insufficienti | Settings → Actions → General → *Read and write permissions* |
| Un canale Discovery/La7 non si apre | Il player ufficiale ha cambiato struttura | Aggiorna `_candidates_from_html()` in `src/discover/discovery.py` guardando il sorgente della pagina ufficiale |
| Radio non parte | Endpoint Icecast cambiato | Aggiorna `source_id` in `config/channels.yaml` con l'URL ufficiale dal sito della radio |

## Comandi utili

```bash
# Build completa (con rete)
python -m src.main --config config/channels.yaml --out playlist/

# Build senza rete (URL stabili noti)
python -m src.main --offline --out playlist/

# Validazione struttura
python scripts/validate_streams.py

# Test locali
python scripts/test_local.py
python -m pytest -q
```
