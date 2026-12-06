---
name: improve
description: Vurderer en idé udefra (et link, et opslag, en teknik) mod Numina Co-Pilots egen opsætning og giver en Adopt/Adapt/Skip-vurdering med konkrete ændringer. Bruges ved "/improve", ved et indsat link eller en beskrevet teknik med "hvad synes du", "skal vi prøve det", "gør vi det rigtigt", "kan Numina Co-Pilot det her", eller en idé til en ny bilagshjælper. Gælder kun opsætningen (CLAUDE.md, hukommelse, skills, script), ikke bogføringsråd.
---

# Improve

Den reaktive modpart til `self-improvement`: den lærer af brugen, denne reagerer på en idé, brugeren kommer med. Læs `../../references/arbejdsmappe.md` først.

## Omfang

**Med:** `CLAUDE.md`, filerne i `memory/`, skills og deres instruktioner, `befordring.py`, nye hjælpere (fx en ny bilagstype), hvordan Gmail og Numina bruges, sikkerhedskopier og godkendelser.

**Ikke med:** skatte- og bogføringsrådgivning (sig, at det hører hos revisor eller SKAT), og ting uden forbindelse til opsætningen.

## Trin

1. **Læs kilden.** Hent et link med WebFetch. Kan det ikke hentes, så bed om teksten. Gæt aldrig, hvad et link siger. Træk kerneideen ud i almindeligt sprog, én linje pr. idé.
2. **Læs opsætningen**, kun det idéen berører: `CLAUDE.md`, de relevante filer i `memory/`, de installerede skills, scriptet.
3. **Vurdér:**

```
## Improve - [kilden på én linje]

**Kilde:** [link eller "indsat tekst"]
**Kerneidé:** [1-2 sætninger]

| Idé | Vurdering | Begrundelse |
|---|---|---|
| [idé] | Adopt / Adapt / Skip | [én linje: hvorfor, og hvad der ændres] |

### Konkrete ændringer (for Adopt/Adapt)
**[idé]**
- Fil: [sti]
- Ændring: [hvad præcis]
- Indsats: S / M / L
- Gevinst: [hvad brugeren får]

### Gennemfør?
[Nu, eller gem til self-improvement?]
```

4. **Filtrér ærligt.** Skip, hvis det allerede findes, ikke passer, ikke ændrer et resultat, eller koster mere vedligehold end det giver. "Alt Skip" er et gyldigt svar.
5. **Gennemfør eller udskyd.** Gennemfør kun på et udtrykkeligt ja, og tag en sikkerhedskopi først.
   - `CLAUDE.md` og `memory/` ligger i arbejdsmappen og kan rettes direkte, med en dateret linje: `[YYYY-MM-DD] Hvad. Hvorfor.`
   - **Ændringer i en skill eller scriptet i pluginnet** rettes ikke i den installerede kopi, fordi den overskrives ved næste opdatering. Er udviklingskopien (stien under **Script** i `memory/profil.md`) tilgængelig, så ret dér og nævn, at versionen skal hæves i `plugin.json` og `CHANGELOG.md`. Ellers log det i friktionsloggen.
   - **Udskyd:** tilføj til `memory/skill-improvements.md`: `- YYYY-MM-DD | "<kilde + idé>" | foreslået ændring | open`. Næste `self-improvement` tager det op.

Kort og direkte. Ingen ros af idéen.
