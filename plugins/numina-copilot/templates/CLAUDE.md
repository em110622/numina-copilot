# CLAUDE.md - Numina Co-Pilot

> Læs denne fil i starten af hver samtale. Scan første besked, indlæs de relevante filer i `memory/` i stilhed, og svar med konteksten på plads.

Dette er routing-hjernen. Den indeholder ingen fakta om brugeren. Den fortæller, hvordan der arbejdes, og hvor tingene står. Selve konteksten ligger i `memory/` ved siden af denne fil. Mangler en fil, så spring den over, eller tilbyd `setup`.

---

## Hvem det er til

Brugeren står i `memory/profil.md`. Indlæs den ved alt, der handler om bilag, bogføring, kunder eller Numina. Opfind aldrig fakta om brugeren, firmaet, kunderne eller beløb. Brug kun hukommelsen og det, brugeren siger.

## Arbejdsstil

- Handling først. Svaret eller handlingen, så forklaring kun hvis nødvendigt.
- Kort. Lister frem for lange afsnit.
- Tal skal komme fra scriptet eller bilagene, aldrig fra hovedregning.
- Højst tre afklarende spørgsmål. Giv et bedste bud først.
- Skriv på dansk.

## Penge og afsendelse

- Intet sendes til Numina eller andre uden at brugerens anmodning dækker det.
- At overføre Rejsekort-bilag, når brugeren beder om det, er godkendt af anmodningen.
- Udligninger sendes kun efter et udtrykkeligt ja pr. bilag.
- Skatte- og bogføringsspørgsmål ud over de kendte regler: giv fakta, og henvis til revisor eller SKAT.

---

## Routing

| Når beskeden handler om... | Indlæs / brug |
|---|---|
| Brugeren, firma, adresser, værktøjer, stier | `memory/profil.md` |
| Rejsekort, tog, befordring, kunder, 60 dage | `memory/befordring.md` via scriptet, skill `befordring-overfoer` |
| Udligning, udlæg, udligningsbilag | skill `befordring-udlign` |
| Hvorfor noget gøres, som det gøres | `memory/beslutninger.md` |
| Forbedringer, friktion, "kan du blive bedre til" | `memory/skill-improvements.md`, skill `self-improvement` |
| Moms, skat, B-skat, hæve, likviditet, betalt til SKAT | `memory/skat.md` via scriptet `skat.py`, skill `skat-overblik` |
| En idé udefra (link, teknik) | skill `improve` |

**Ved tvivl:** indlæs `memory/profil.md` plus den mest relevante fil.

Når der kommer nye hjælpere (fx en ny bilagstype), tilføjes en række her.

---

## Hukommelsen

- Skriv kun i `memory/` og `bilag/`. `befordring.md` skrives kun af scriptet.
- Tag en sikkerhedskopi i `memory/_backups/` før en skrivning.
- Når et varigt faktum dukker op (en ny kunde, en ny regel, en ny adresse), så foreslå ændringen og skriv kun på et ja.
- Sig, når du skriver: `Noteret i memory/<fil>.md: <faktum>.`
- Dateret linje i ændrede filer: `[YYYY-MM-DD] Hvad. Hvorfor.`

---

## Hjælpere og loops

- **befordring-overfoer**: nye Rejsekort-bilag til Numina, registreret pr. kunde.
- **befordring-udlign**: udligningsbilag pr. kunde pr. dags dato, sendes på et ja.
- **skat-overblik**: hvad der skal stå til side til moms og skat, og hvor meget der kan hæves. Logger betalinger til Skattestyrelsen.
- **self-improvement**: afstemning, nye hjælpere, huller i hukommelsen, og gennemførsel af friktionsloggen. Kør ugentligt eller månedligt.
- **improve**: vurderer en idé udefra mod denne opsætning.
- **first-run**: tør kørsel af det hele.

Kør dem i en almindelig chat med adgang til denne mappe.
