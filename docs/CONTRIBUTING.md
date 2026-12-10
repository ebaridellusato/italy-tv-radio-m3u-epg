# Contribuire

## Aggiungere un canale

1. Apri `config/channels.yaml` e copia un blocco simile.
2. Imposta `lcn`, `name`, `tvg_id` (formato `Nome.it`, unico).
3. Imposta `publisher`, `adapter` e `source_id`:
   - Rai → `adapter: rai_relinker`, `source_id` = cont_id del relinker
   - Mediaset → `adapter: mediaset_cdn`, `source_id` = codice CDN (es. `c5`)
   - Radio → `adapter: radio`, `source_id` = URL Icecast ufficiale
   - Altri → `adapter: discovery`, `source_id` = pagina ufficiale della diretta
4. Esegui `python -m src.main --offline --out playlist/` e poi
   `python scripts/validate_streams.py`.
5. Apri una Pull Request descrivendo la fonte ufficiale del flusso.

## Aggiungere un editore

1. Crea `src/discover/<editore>.py` (scoperta) e/o `src/resolve/<editore>.py` (risoluzione).
2. Registra l'adapter in `src/main.py` (`resolve_channel`).
3. Aggiungi l'editore in `config/publishers.yaml`.
4. Aggiungi i test in `tests/`.

## Regole

- Solo flussi pubblici in chiaro degli editori. Niente DRM/paywall.
- Mai committare token, cookie o credenziali.
- Ogni PR deve passare `python -m pytest -q` e la validazione M3U/XMLTV.
