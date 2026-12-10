# Risoluzione problemi

| Sintomo | Causa probabile | Soluzione |
|---|---|---|
| La7 non parte su VLC/Android | Le varianti HLS ufficiali usano FairPlay (SAMPLE-AES) | Riproducibile con Safari/iOS/player FairPlay. Nessun flusso in chiaro è più pubblicato dall'editore |
| TV8/Nove/Cielo/DMAX assenti dalla playlist | Disabilitati (`enabled: false`): le dirette Discovery+ richiedono account dal 2026 | Riattivare solo quando l'editore ripubblica un HLS pubblico |
| Un canale Rai non parte in VLC | Il relinker ha cambiato `output` | In `src/resolve/rai_relinker.py` prova `output=54` o `62`; rigenera e verifica con `scripts/validate_streams.py` |
| Mediaset: 403 dal runner CI | Geo-blocco del datacenter GitHub | Normale: l'URL è corretto, dal player in Italia funziona. Controlla `stats.json` → `channels_unvalidated` |
| Guida TV con soli canali e nessun programma | Rai carica il palinsesto client-side (web component); Mediaset blocca gli IP datacenter (403) | La build mantiene l'ultima XMLTV valida. `stats.json` → `notes` riporta il motivo. La guida si popola quando le pagine ufficiali rispondono al runner |
| Orari sballati di 1 ora | Fuso orario del player | Imposta `tvg-shift="-1"` nel player, oppure `tvg_shift` in `config/epg_sources.yaml` |
| GitHub Pages 404 | Pages non abilitato o workflow non eseguito | Settings → Pages → Source: *GitHub Actions*; poi Actions → *Aggiorna playlist* → Run workflow |
| Actions fallisce su `git push` | Permessi insufficienti | Settings → Actions → General → *Read and write permissions* |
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
