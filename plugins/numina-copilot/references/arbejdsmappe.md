# Arbejdsmappen og scriptet

Fælles regler for alle Numina Co-Pilot-skills. Læs denne fil, før en skill læser eller skriver i hukommelsen.

## To steder, holdt adskilt

- **Pluginnet** (skills, scripts, skabeloner). Det kan blive overskrevet ved en opdatering. Skriv aldrig data hertil.
- **Arbejdsmappen** (brugerens data). Den indeholder:
  - `CLAUDE.md`: routing-hjernen.
  - `memory/profil.md`: hvem brugeren er, adresser, værktøjer og stier.
  - `memory/befordring.md`: befordringsregnskabet. Skrives kun af scriptet.
  - `memory/beslutninger.md`: faste beslutninger og hvorfor.
  - `memory/skill-improvements.md`: friktionsloggen, som self-improvement og improve deler.
  - `memory/_backups/`: sikkerhedskopier.
  - `bilag/rejsekort/<Gmail-ID>.pdf` og `bilag/udligninger/<Nr> <kunde>.pdf`: arkiv.

## Find arbejdsmappen

1. Hvis den aktuelle mappe har `memory/profil.md`, er det arbejdsmappen.
2. Ellers se i de forbundne mapper (`get_device_info` → `connectedFolders`) efter en mappe med `memory/profil.md`. Den ligger typisk ved siden af plugin-repoet, fx `~/projects/numina-workspace`.
3. Findes den ikke, så spørg brugeren eller tilbyd setup. Gæt ikke.

Stien står også i `memory/profil.md` under **Arbejdsmappe**.

## Find scriptet

Brug den første, der findes:
1. `${CLAUDE_PLUGIN_ROOT}/scripts/befordring.py`, når pluginnet kører lokalt.
2. Stien under **Script** i `memory/profil.md` (udviklingskopien, fx `~/projects/numina-copilot/plugins/numina-copilot/scripts/befordring.py`).

Scriptet kræver `python3`, `pdftotext` og `reportlab`.

## Hvor kommandoerne køres

Kør scriptet dér, hvor arbejdsmappen ligger, så filerne ikke skal kopieres frem og tilbage:

- **Lokal shell** (Cowork på Macen, Claude Code): kør direkte.
- **Cloud-session forbundet til Macen**: kør med `device_bash`. Forbundne mapper ligger under `$HOME/mnt/<mappenavn>`. Find navnet med `ls $HOME/mnt`. Med `~/projects` forbundet er arbejdsmappen fx `$HOME/mnt/projects/numina-workspace`.

Filer, der hentes i sessionen (fx PDF'er fra Gmail), skal over i arbejdsmappen, før scriptet kan læse dem. I en cloud-session: læg dem i `/mnt/user-data/outputs/` og kald `device_commit_files` til `<arbejdsmappe>/bilag/rejsekort/<Gmail-ID>.pdf`.

Filer, der laves i arbejdsmappen og skal vises i chatten eller vedhæftes en mail, hentes ind med `device_stage_files` (cloud) eller bruges direkte (lokalt).

## Sikkerhedskopi før skrivning

Før en kommando, der ændrer `befordring.md` (`add`, `manual`, `kundedag`, `kunde`, `bekraeft`), kopieres filen:

```bash
W="<arbejdsmappe>"; cp "$W/memory/befordring.md" "$W/memory/_backups/befordring_$(date +%Y-%m-%d_%H%M%S).md"
```

Én kopi pr. opgave er nok, ikke én pr. kommando. Fejler kopien, så stop.

Før en skill ændrer `CLAUDE.md` eller andre filer i `memory/`, kopieres de på samme måde til `memory/_backups/<skill>_<tidspunkt>/`.

## Sig når du skriver

Efter en skrivning i hukommelsen siges det kort, hvad der kom ind og hvor, fx `Noteret i memory/beslutninger.md: udligning laves pr. måned.`
