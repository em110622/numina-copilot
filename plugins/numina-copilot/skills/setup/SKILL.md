---
name: setup
description: Sætter Numina Co-Pilot op for en ny bruger. Stiller nogle få spørgsmål (navn, Numina-bilagsadresse, Gmail, kunder), foreslår svar ud fra forbundne værktøjer, og skriver routing-hjernen CLAUDE.md og hukommelsen i en arbejdsmappe. Bruges ved "sæt mig op", "kom i gang", "setup numina", "set me up", eller første gang nogen vil bruge Numina Co-Pilot. Køres én gang, først.
---

# Setup

Formålet er at gøre systemet til brugerens eget: en arbejdsmappe med `CLAUDE.md` og `memory/`, udfyldt med rigtige svar. Læs `../../references/arbejdsmappe.md` (relativt til denne fil) først.

## Grundregler

- Spørg i små runder med AskUserQuestion, ikke én stor formular.
- Hvert spørgsmål har en fornuftig standard. Brugeren kan springe over og rette senere.
- **Foreslå, forhør ikke.** Hvor et værktøj er forbundet, så find svaret og bed om bekræftelse.
- Skriv kun i den valgte arbejdsmappe. Vis, hvad der skrives, før der skrives. Opfind aldrig fakta.

## Trin 1: Arbejdsmappen

Bekræft, hvor `CLAUDE.md` og `memory/` skal ligge. Foreslå en tom mappe, fx `~/Documents/Numina` eller `~/projects/numina-workspace`. Den må aldrig ligge inde i pluginnet eller i et git-repo, så bilag og regnskab ikke kan blive committet eller ryddet væk af `git clean`.

Findes der allerede `CLAUDE.md` eller `memory/` i mappen, så stop og giv to valg:
- brug en ny, tom mappe, eller
- gennemgå den eksisterende sammen og flet Numina Co-Pilot ind, så intet går tabt.
Overskriv aldrig en eksisterende routing-hjerne.

Hvis mappen allerede har `memory/befordring.md` (fx fra en tidligere version), så behold den og byg resten op omkring den.

## Trin 2: Forbundne værktøjer

Tjek hvad der er forbundet:
- **Gmail** (krævet til befordring: læse Rejsekort-mails, videresende, sende udligninger).
- **Adgang til arbejdsmappen** (lokal shell, eller en forbundet mappe i en cloud-session).
- **Python med `pdftotext` og `reportlab`** dér, hvor arbejdsmappen ligger. Kør `python3 -c "import reportlab"` og `which pdftotext`. Mangler noget, så sig hvad og hvordan det installeres (`pip install reportlab`, `brew install poppler`).

Mangler Gmail, så forklar, at befordring ikke kan køre, før det er forbundet.

## Trin 3: Spørgsmål (foreslå først)

**Dig**
- Navn (som det skal stå på udligningsbilag)? Foreslå fra kontoen.
- Firma og CVR? [valgfrit]
- Gmail-konto, hvor bilag kommer ind? Foreslå den forbundne.

**Numina**
- Numina-bilagsadresse (`xxx@bilag.numina.app`)? Søg i Gmail efter `bilag.numina.app` og foreslå den adresse, brugeren har sendt til.

**Befordring** (spring over, hvis brugeren ikke bruger det)
- Rejsekort-afsender? [`noreply@rejsekort.dk`]. Foreslå ud fra Gmail.
- Primær kunde (hvor de fleste ture går hen)?
- Andre kunder?
- Dage hos hver kunde inden for de seneste 12 måneder, som ikke kommer med i data? [0]

**Rytme** [valgfrit]
- Hvor ofte overføres bilag? [ugentligt]
- Hvornår udlignes? [ved månedsskifte]

## Trin 4: Skriv filerne

Vis en kort opsummering pr. fil, og skriv på et ja:
- `CLAUDE.md` fra `../../templates/CLAUDE.md`.
- `memory/profil.md` fra `../../templates/memory/profil.md`, udfyldt. Udfyld **Arbejdsmappe** og **Script** med de faktiske stier.
- `memory/beslutninger.md` og `memory/skill-improvements.md` fra skabelonerne.
- `memory/befordring.md` med scriptet, hvis befordring bruges og filen ikke findes:
  `python3 <script> init --md <arbejdsmappe>/memory/befordring.md --navn "<navn>" --numina <adresse> --kunde "<primær kunde>"`
  Derefter `kunde --navn X --type sekundær [--tidligere-dage N]` for de øvrige.
- Opret tomme mapper: `memory/_backups/`, `bilag/rejsekort/`, `bilag/udligninger/udkast/`.
- `memory/.numina-version` med pluginnets version fra `../../.claude-plugin/plugin.json`.

## Trin 5: Vis hukommelsen og næste skridt

Vis en kort opsummering, så hukommelsen føles synlig:
```
Det her ved jeg nu. Det ligger i din mappe og vokser, mens vi arbejder.
- Dig: [navn], [firma]
- Numina: [adresse]
- Bilag kommer fra: [Gmail-konto]
- Kunder: [primær] (primær), [øvrige]
- Rytme: overfør [x], udlign [y]
```
Vis tomme felter som "ikke sat endnu".

Sig derefter:
- Kør `first-run` for at prøve alt én gang uden at sende noget.
- Hjælperne bruges ved at sige det: "send mine Rejsekort-bilag til Numina", "udlign befordring pr. dags dato".
- `self-improvement` en gang om ugen eller måneden lærer af brugen og foreslår forbedringer og nye hjælpere.
- `improve` vurderer en idé udefra mod opsætningen.
