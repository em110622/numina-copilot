---
name: first-run
description: Kører alle Numina Co-Pilots hjælpere én gang som prøve, uden at sende noget til Numina, så brugeren kan se rigtigt output og rette det, der er forkert (adresser, kunder, perioder), før han stoler på dem. Bruges ved "first-run", "prøv det hele", "kalibrér", eller lige efter setup.
---

# First-run: kalibrering

Brugeren har lige kørt setup, men intet har kørt endnu. Kør hver hjælper én gang som **tør kørsel**, vis output, og ret til. Læs `../../references/arbejdsmappe.md` og `memory/profil.md` først.

**Intet sendes og intet markeres.** Ingen `forward`, ingen `send_message`, ingen `add` eller `bekraeft` under first-run, medmindre brugeren udtrykkeligt beder om det undervejs.

## Rækkefølge

1. **Status.** Kør `status`. Tjek: stemmer kunderne, kundedagene og den seneste overførsel?
2. **Overførsel (tør).** Søg i Gmail som i `befordring-overfoer` trin 3-4. Vis listen over mails, der *ville* blive sendt, med dato og beløb fra emnet. Tjek: er det de rigtige mails, og er der nogen, der mangler?
3. **Udligning (tør).** Lav udkast pr. kunde til og med i dag som i `befordring-udlign` trin 2, og vis PDF'erne. Tjek: står navn, periode og beløb rigtigt?
4. **Skat-overblik.** Kør "hvor meget kan jeg hæve?" som i `skat-overblik`, men log intet. Tjek: stemmer banksaldo, momsperiode, sats eller fast beløb og buffer?
5. **Self-improvement (let).** Nævn tydelige huller i hukommelsen (fx manglende tidligere dage hos en kunde, manglende CVR) og første kandidater til forbedringer.

## Kalibreringsspørgsmål efter hvert trin

- "Ser adresser, kunder og perioder rigtige ud?" Hvis ikke, ret `memory/profil.md` eller kør `kunde`/`kundedag` på brugerens ja.
- "Er niveauet af detaljer rigtigt?" Notér præferencer i `memory/beslutninger.md`.

Ret kun det, brugeren bekræfter, og kun i hukommelsen.

## Afslutning

Opsummér, hvad der så rigtigt ud, og hvad der blev rettet. Sig, at systemet er kalibreret, og at hjælperne nu kan bruges for alvor: "send mine Rejsekort-bilag til Numina", "udlign befordring pr. dags dato". Kør dem i en almindelig chat med adgang til arbejdsmappen.
