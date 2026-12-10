---
name: self-improvement
description: Loopet hvor Numina Co-Pilot lærer af sin egen brug. Afstemmer Gmail mod hukommelsen (bilag sendt til Numina men ikke registreret, eller omvendt), finder gentagne bilagstyper der kunne blive nye hjælpere, tjekker hukommelsen for huller og 60-dages-advarsler, og gennemfører godkendte forbedringer fra friktionsloggen. Gennemgås del for del, skrivninger samles til sidst. Bruges ved "self-improvement", "forbedr dig selv", "ugentlig gennemgang", "hvad kan du blive bedre til".
---

# Self-improvement

## Én del ad gangen (altid)

Gå igennem delene som separate svar i rækkefølgen nedenfor. Hver del starter med én linje om, hvad den er, og slutter med et spørgsmål. Stop og vent. Saml alle skrivninger til sidst, og skriv kun det, brugeren godkender. Lister, aldrig lange afsnit.

Læs `../../references/arbejdsmappe.md`, `memory/profil.md` og `memory/skill-improvements.md` først. Vindue: siden sidste kørsel (står nederst i friktionsloggen), ellers de seneste 30 dage. Hver del er uafhængig: fejler en, så notér det og fortsæt.

## Del 1: Afstemning (bilag der er faldet igennem)

Kør `status` og sammenlign med Gmail:
- Rejsekort-mails i vinduet, hvis Gmail-ID ikke står i `befordring.md` (ikke overført).
- Mails sendt til Numina-adressen, som ikke står i `befordring.md` (sendt men ikke registreret, fx en manuel videresendelse).
- Udligninger i `befordring.md` uden en sendt mail med samme nummer.
- Ture ældre end 45 dage, der ikke er udlignet.
- Skat (`skat-overblik`): betalinger til Skattestyrelsen og overførsler til privat i banken, der ikke står i `memory/skat.md`.

Foreslå handlingen for hver (overfør, `manual`, gensend, udlign).

## Del 2: Nye hjælpere

Søg i Gmail i vinduet efter gentagne bilag, som brugeren selv har videresendt til Numina, eller som ligner bilag (kvitteringer, fakturaer, ordrebekræftelser): fx DSB, parkering, abonnementer, hardware. For hver kandidat:
- navn og afsender,
- hvor ofte den optræder,
- hvad en hjælper ville gøre (bare videresende, eller også registrere og udligne som befordring).

Tre skarpe kandidater er bedre end syv vage. En godkendt kandidat bygges som en ny skill i udviklingskopien (se `improve` trin 5) eller logges som `open`.

## Del 3: Hukommelsen

- 60 dage: kunder med 10 dage eller færre tilbage, eller over grænsen. Nævn, at perioden starter forfra efter 60 arbejdsdage i træk uden besøg.
- Huller: manglende CVR, manglende tidligere dage hos en kunde, en kunde der ikke har haft ture i 3 måneder (skal den stadig være primær?).
- Skat: mangler en sats eller et fast beløb for indeværende indkomstår i `skat.md`, er en momsfrist inden for 3 uger, eller er "Kan hæves nu" negativ?
- Drift: står der noget i `profil.md`, der ikke længere passer (ny Gmail-adresse, ny Numina-adresse, ny afsender)?
- Rettelser i sessioner siden sidst (ture flyttet til en anden kunde, udkast lavet om): er der et mønster, der bør blive en regel i `memory/beslutninger.md`?

Foreslå en kort før/efter-ændring pr. punkt.

## Del 4: Klar til at gennemføre

Læs alle `open`-linjer i `memory/skill-improvements.md`, inklusiv dem fra denne kørsel og dem `improve` har gemt. Foreslå en konkret ændring for hver (skill, script, `CLAUDE.md`, hukommelse). Ved godkendelse:
- tag en sikkerhedskopi,
- gennemfør (ændringer i pluginnet laves i udviklingskopien, se `improve` trin 5),
- sæt linjen til `applied` eller `wontfix`,
- tilføj en dateret linje i den ændrede fil.

## Afslutning

```
Self-improvement - [dato]
Afstemning [ok/fejl] · Nye hjælpere [ok/fejl] · Hukommelse [ok/fejl] · Gennemført [n]
```
Tilføj nederst i `memory/skill-improvements.md`: `Sidste self-improvement: YYYY-MM-DD`.
