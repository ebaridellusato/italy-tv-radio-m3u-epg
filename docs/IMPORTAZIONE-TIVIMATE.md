# 📱 Configurazione TiviMate / OTT Navigator / Televizo

Guida specifica per caricare la playlist su Android TV / Fire TV / smartphone.
**URL corretti (copia-incolla, non riscriverli a mano):**

```
Playlist: https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.m3u
Guida TV: https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.xmltv.xml
```

> **Aggiornamento 10/12/2026 (sera):** la playlist ora include per ogni canale
> l'attributo `user-agent` corretto (Rai = `raiplayappletv`, Mediaset =
> `Mozilla/5.0`), che risolve gli errori **403** sui canali Rai e
> **httpdatasourceexception** sui Mediaset. I loghi Rai puntano agli asset
> ufficiali attivi dell'API RaiPlay. **Devi ricaricare la playlist** (passo 2).

---

## TiviMate

### 1. Rimuovi la playlist vecchia (se l'avevi già aggiunta)

```
TiviMate → Impostazioni → Playlist → (tieni premuto la vecchia) → Rimuovi
```

La vecchia versione conteneva una riga con il carattere `|` che TiviMate
interpreta come separatore di opzioni: poteva far fallire il caricamento
dell'intera playlist. La versione attuale (dal 10/12/2026 ore 14:15) è pulita.

### 2. Aggiungi la playlist

```
TiviMate → Aggiungi playlist → Inserisci URL
```

⚠️ **Trucco anti-errori di battitura** (causa n°1 di "URL non valido"):
1. Apri questa guida sul telefono o PC
2. Copia l'URL della playlist con un tocco lungo / doppio clic
3. Invialo a te stesso (WhatsApp "messaggi a te stesso", email, Google Keep)
4. Su Android TV: apri il messaggio nel browser della TV e copialo,
   oppure usa l'app "Send Files to TV"
5. Incolla in TiviMate → **Avanti**

TiviMate scaricherà e mostrerà i canali (46: 28 TV + 18 Radio).

### 3. Aggiungi la guida TV (EPG)

```
TiviMate → Impostazioni → Playlist → [tua playlist] → Guida TV
```

- Se vedi "italy.xmltv.xml" già selezionato: OK (TiviMate legge `url-tvg` dalla playlist)
- Altrimenti: **Inserisci URL** → incolla l'URL della guida TV → OK
- Poi: Impostazioni → Guida TV → **Aggiorna** 

### 4. Codec e user-agent (già inclusi nella playlist)

L'attributo `user-agent` è **già dentro la playlist** per ogni canale
(Rai → `raiplayappletv`, Mediaset → `Mozilla/5.0`): TiviMate lo applica
automaticamente, non devi impostare nulla a mano.

Se un canale ancora non parte:

```
Impostazioni → Riproduzione → Decoder → Prova in ordine:
  Hardware → Software → Auto
```

- **La7**: le varianti ufficiali usano FairPlay/SAMPLE-AES. Su TiviMate
  potrebbe non riprodursi: è una limitazione dell'editore, non della playlist.
- **Rai**: il relinker rifiuta player non riconosciuti (403) — la playlist
  lo risolve con l'attributo user-agent. Se persiste, in Impostazioni →
  Playlist → [playlist] → User-agent scrivi `raiplayappletv`.

---

## OTT Navigator

```
EPG/IPTV → Aggiungi provider → tipo "Xtream/M3U" → M3U URL → incolla playlist
EPG URL (se richiesto) → incolla guida TV
```

## Televizo

```
Sorgenti → + → Playlist M3U → URL → incolla playlist
Guida TV → + → URL XMLTV → incolla guida TV
```

---

## 🆘 Diagnosi rapida errori TiviMate

| Messaggio | Significato | Soluzione |
|---|---|---|
| `URL non valido` / `Playlist non valida` | URL sbagliato O vecchio file con `\|` in cache | Copia-incolla l'URL esatto; ricrea la playlist da zero (punto 1) |
| `Impossibile connettersi` | La TV non raggiunge github.io | Apri l'URL nel browser **della TV**: se non apre, cambia DNS della rete in `8.8.8.8` (Google) o `1.1.1.1` (Cloudflare) |
| Canali sì, guide no | Publisher bloccano i datacenter in quel momento | Normale e temporaneo: Impostazioni → Guida TV → Aggiorna più tardi |
| `Errore di rete` solo su alcuni canali | Geo-blocco o CDN momentaneamente giù | Riprova; i canali Rai/Mediaset funzionano dalle reti italiane residenziali |
| La playlist si carica ma i canali danno errore | Decoder | Cambia decoder (punto 4) |

## Verifica veloce "funziona tutto?"

1. Apri nel browser (PC o TV): `https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.m3u`
   → deve mostrare testo che inizia con `#EXTM3U`
2. TiviMate → Impostazioni → Playlist → la playlist mostra **46 canali**
3. I primi canali sono `001 - Rai 1`, `002 - Rai 2`, `003 - Rai 3`, `007 - La7`…
4. Impostazioni → Guida TV → Aggiorna → i loghi appaiono accanto ai canali
