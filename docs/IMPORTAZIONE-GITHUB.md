# 📥 Importare il progetto sul tuo account GitHub — `ebaridellusato`

Procedura completa, passo-passo, per pubblicare il progetto e attivare
l'aggiornamento automatico. **Tempo necessario: ~10 minuti.** Al termine avrai:

```
https://github.com/ebaridellusato/italy-tv-radio-m3u-epg      ← il repository
https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.m3u        ← playlist
https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.xmltv.xml  ← guida TV
```

---

## 🗺️ Panoramica del percorso

```
 [1] Scarica il progetto      [2] Crea il repository      [3] Carica i file
        su PC  ─────────────────►  su ebaridellusato  ─────►  (GitHub Desktop
                                                                      o git CLI)
                                                                        │
 [6] Verifica Pages e  ◄───── [5] Prima esecuzione  ◄───── [4] Attiva permessi
     playlist finale              del workflow                Actions + Pages
```

---

## Passo 1 — Scarica il progetto sul tuo PC

1. Scarica la cartella `italy-tv-radio-m3u-epg` dal workspace (o il file ZIP che
   contiene questo documento).
2. Decomprimi lo ZIP (se necessario) in una cartella sul PC, per esempio
   `Documenti\italy-tv-radio-m3u-epg`.
3. Verifica che ci siano questi elementi (**attenzione**: i file che iniziano
   con il punto sono invisibili in Windows/Finder — servono!):

```
italy-tv-radio-m3u-epg/
├── .github/                ← INVISIBILE ma fondamentale (il workflow Actions)
│   └── workflows/update.yml
├── .gitignore              ← INVISIBILE
├── LICENSE · Makefile · README.md · pyproject.toml · requirements.txt
├── config/    (channels.yaml · publishers.yaml · epg_sources.yaml)
├── src/       (main.py + discover/ · resolve/ · epg/ · build/ · utils/)
├── scripts/   (build_all.py · validate_streams.py · test_local.py)
├── tests/     (test_m3u.py · test_xmltv.py · test_lcn_order.py)
├── docs/      (ARCHITECTURE.md · IMPORTAZIONE-GITHUB.md · …)
└── playlist/  (italy.m3u · italy.xmltv.xml · stats.json — già generati)
```

> 💡 **Windows**: per vedere le cartelle nascoste → Esplora file → scheda
> **Visualizza** → spunta **Elementi nascosti**.
> **macOS**: nel Finder premi `Cmd+Maiusc+.`

---

## Passo 2 — Crea il repository su GitHub

1. Apri il browser e vai su **https://github.com/new** (assicurati di aver
   effettuato l'accesso con l'account **ebaridellusato**).
2. Compila la schermata esattamente così:

```
┌─ Create a new repository ──────────────────────────────────────────────┐
│                                                                        │
│  Repository name *  [ italy-tv-radio-m3u-epg             ]             │
│                                                                        │
│  Description        [ Playlist M3U TV/Radio Italia + XMLTV auto-agg. ] │
│                                                                        │
│  ⦿ Public   ← OBBLIGATORIO (GitHub Actions e Pages gratuiti richiedono │
│  ○ Private      un repository pubblico)                                │
│                                                                        │
│  ☐ Add a README … NON spuntare nulla:                                  │
│  ☐ Add .gitignore     il progetto ha GIÀ tutti questi file.            │
│  ☐ Choose a license      (eviti conflitti al primo push)               │
│                                                                        │
│                                        [ Create repository ]  ← clic   │
└────────────────────────────────────────────────────────────────────────┘
```

3. Clicca **Create repository**: ti trovi su una pagina "Quick setup".
   **Non aggiungere ancora nulla** (se hai cliccato per errore su un README,
   non preoccuparti: al Passo 3 usa il metodo B).

---

## Passo 3 — Carica i file sul repository

### Metodo A (consigliato): GitHub Desktop

1. Scarica **GitHub Desktop** da `https://desktop.github.com` e installalo.
2. Accedi con l'account `ebaridellusato`.
3. Menu **File → Add local repository** → **Choose…** → seleziona la cartella
   `italy-tv-radio-m3u-epg`.
4. Apparirà *"This directory does not appear to be a Git repository"* → clicca
   **create a repository here** → lascia tutto vuoto → **Create repository**.
5. In alto a sinistra seleziona il repository; vedrai **tutti i file in elenco**.
   Scrivi un messaggio, ad esempio `Primo import del progetto`, e clicca
   **Commit to main**.
6. Clicca **Publish repository** → lascia "Keep this code private" **NON
   spuntato** → **Publish**.

```
 GitHub Desktop
┌──────────────────────────────────────────────────────────┐
│ Current repository: italy-tv-radio-m3u-epg  ▾            │
│ Current branch: main  ▾                                  │
│                                                          │
│ ☑ .github/workflows/update.yml   ← DEVE comparire!       │
│ ☑ config/channels.yaml                                   │
│ ☑ src/main.py        …(tutti gli altri file)…            │
│                                                          │
│ Summary [ Primo import del progetto                ]     │
│                             [ Commit to main ]           │
│                                    [ Publish repository ]│
└──────────────────────────────────────────────────────────┘
```

### Metodo B: riga di comando (git)

```bash
cd /percorsodove/hai/italy-tv-radio-m3u-epg

git init
git add .
git commit -m "Primo import del progetto"
git branch -M main
git remote add origin https://github.com/ebaridellusato/italy-tv-radio-m3u-epg.git
git push -u origin main
```

> Al primo `git push` GitHub chiede l'accesso: scegli **Sign in with your
> browser** (o usa un Personal Access Token come password da
> `Settings → Developer settings → Tokens`).

### Metodo C: solo upload web (senza installare nulla)

1. Apri la pagina del repository vuoto → **Add file → Upload files**.
2. Trascina **tutte le cartelle e i file** del progetto (compresa `.github`!).
3. ⚠️ Se il tuo sistema non trascina le cartelle nascoste: clicca
   **Add file → Create new file**, digita il percorso
   `.github/workflows/update.yml` e incolla il contenuto del file dal progetto.
   Ripeti per `.gitignore`.
4. **Commit changes** in fondo alla pagina.

---

## Passo 4 — Attiva i permessi per le Actions

GitHub Actions deve poter **committare** i file aggiornati (playlist + guida).

1. Nel repository: **Settings → Actions → General**.
2. Scorri fino a **Workflow permissions**:

```
┌─ Actions → General ─────────────────────────────────────────────────┐
│  Workflow permissions                                               │
│  ○ Read repository contents and packages permissions                │
│  ⦿ Read and write permissions   ← SELEZIONA QUESTO                  │
│      Workflow can create and approve pull requests  ☐ (lascia vuoto)│
│                                                      [ Save ]       │
└─────────────────────────────────────────────────────────────────────┘
```

3. Clicca **Save**. Compare un avviso: conferma con **I understand…**.

## Passo 5 — Attiva GitHub Pages

1. **Settings → Pages** (menu laterale, sezione *Code and automation*).
2. In **Build and deployment → Source** seleziona:

```
  Source:  [ GitHub Actions ▾ ]   ← NON "Deploy from a branch"
```

3. Fatto: il workflow pubblicherà automaticamente `italy.m3u` e
   `italy.xmltv.xml` a ogni aggiornamento.

## Passo 6 — Prima esecuzione e verifica

1. Scheda **Actions** del repository → a sinistra clicca il workflow
   **"Aggiorna playlist M3U e Guida TV (XMLTV)"**.
2. A destra: pulsante **Run workflow ▾** → **Run workflow** (branch `main`).

```
 Actions  ● All workflows
┌───────────────────────────────────────────────────────────────┐
│ "Aggiorna playlist M3U e Guida TV (XMLTV)"                    │
│  This workflow has a workflow_dispatch event trigger.         │
│                                                               │
│  Use workflow from   [ Branch: main ▾ ]                       │
│                                            [ Run workflow ]   │
└───────────────────────────────────────────────────────────────┘
```

3. Dopo **2–4 minuti** la run diventa verde ✅. Entrando nella run vedi i job
   `Genera M3U + XMLTV` → `Pubblica su GitHub Pages`.
4. Verifica (attendi ~1 minuto dopo il deploy):
   - `https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.m3u`
   - `https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/italy.xmltv.xml`
5. Nel repo, il commit automatico del bot
   `chore: aggiornamento automatico playlist + guida TV …` conferma che
   l'aggiornamento autonomo funziona.

## Passo 7 — Aggiungi la playlist al tuo player

```
┌─ Esempio: TiviMate / OTT Navigator ────────────────────────────┐
│  Playlist  →  Aggiungi playlist da URL                         │
│  https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/      │
│         italy.m3u                                              │
│                                                                │
│  Guida TV  →  Aggiorna EPG / URL EPG                           │
│  https://ebaridellusato.github.io/italy-tv-radio-m3u-epg/      │
│         italy.xmltv.xml                                        │
└────────────────────────────────────────────────────────────────┘
```

I canali compaiono già in **ordine LCN classico** (`001 - Rai 1`,
`004 - Rete 4`, `005 - Canale 5`, …) con logo, raggruppamento per categoria
e numerazione nel nome.

---

## ✅ Checklist finale

| # | Controllo | Come |
|---|---|---|
| 1 | Il repo è **Public** | Nome repo senza lucchetto 🔓 |
| 2 | Il file `.github/workflows/update.yml` esiste nel repo | Vista principale del repo |
| 3 | Workflow permissions = Read and write | Settings → Actions → General |
| 4 | Pages source = GitHub Actions | Settings → Pages |
| 5 | Run verde ✅ in Actions | Scheda Actions |
| 6 | URL .m3u risponde | Apri l'URL nel browser |
| 7 | URL .xmltv.xml risponde | Apri l'URL nel browser |

## 🆘 Problemi frequenti

| Problema | Soluzione |
|---|---|
| Il workflow non compare in Actions | Manca `.github/workflows/update.yml` nel repo → rifai Passo 3 metodo C punto 3 |
| Run fallita su `git push` (403) | Permesso di scrittura mancante → Passo 4 |
| Pages mostra 404 | Source non impostata → Passo 5; poi rilancia il workflow |
| `error: failed to push some refs` con metodo B | Avevi creato un README in Passo 2 → `git pull origin main --rebase` e riprova il push |
| Playlist scaricata ma EPG vuoto | URL EPG errato nel player → copia esattamente l'URL del Passo 7 |

---

*Repository di destinazione: `github.com/ebaridellusato/italy-tv-radio-m3u-epg`*
