---
name: befordring-overfoer
description: Overfører nye Rejsekort-kvitteringer fra Gmail til Numina-bilagsindbakken, registrerer turene pr. kunde i befordring.md og viser status på 60-dages-reglen. Bruges ved "send mine Rejsekort-bilag til Numina", "overfør bilag", "jeg var hos en anden kunde den 13.", "hvad mangler?", "hvor mange dage har jeg brugt", eller når en DSB-billet eller anden tur skal registreres.
---

# Befordring: overfør bilag til Numina

Læs først `../../references/arbejdsmappe.md` og `../../references/befordring.md` (relativt til denne fil). De beskriver, hvor filerne ligger, hvordan scriptet køres, og reglerne for kunder og 60 dage. Hent Numina-adresse, Gmail-konto og Rejsekort-afsender fra `memory/profil.md`.

Brugerens anmodning er godkendelsen til at videresende Rejsekort-mails til Numina. Alt andet (andre afsendere, et andet tidsrum end bedt om) vises først og afventer et ja.

## Trin

1. **Status.** Kør `status`. Notér seneste rejsedato, kundedage og de registrerede Gmail-ID'er.
2. **Kundedage.** Hvis brugeren nævner dage hos en anden kunde, så tag en sikkerhedskopi og kør `kundedag` nu, før nye ture tilføjes.
3. **Søg.** I Gmail: `from:<Rejsekort-afsender> after:<YYYY/MM/DD>`, hvor datoen er seneste rejsedato minus 7 dage, så sent ankomne mails fanges. Nævner brugeren en periode, så brug den. Hent alle sider.
4. **Frasortér** mails, hvis Gmail-ID allerede står i `befordring.md`. Er der ingen tilbage, så sig det og stop.
5. **Videresend** hver ny mail med `forward` (`messageId`, `to: [<Numina-adresse>]`) uden ekstra tekst.
6. **Hent PDF'en** med `download_gmail_attachment` (`messageId`, `attachmentIndex: 0`), og læg den i arbejdsmappen som `bilag/rejsekort/<Gmail-ID>.pdf` (se arbejdsmappe.md for cloud-sessioner).
7. **Registrér.** Tag én sikkerhedskopi af `befordring.md`, og kør for hver PDF:
   `add --pdf <arbejdsmappe>/bilag/rejsekort/<Gmail-ID>.pdf --gmail-id <Gmail-ID> --overfort <dagens dato>`
   Scriptet kontrollerer, at turene summer til fakturaens "I alt", og skriver kunden. Fejler en PDF, så nævn den og fortsæt. Mailen er sendt, så den skal ind med `manual` ud fra PDF'en, så tallene passer.
8. **Status igen**, og svar kort:
   - antal mails sendt og perioden,
   - pr. kunde: nye ture og beløb, beløb ikke udlignet, dage brugt og tilbage af de 60,
   - advarsel hvis en kunde har 10 dage eller færre tilbage.

Emnets dato er afsendelsesdatoen. En faktura kan dække flere rejsedage. Scriptet giver hver tur sin egen dato ud fra PDF'en.

## Friktion

Hvis noget gik skævt (en PDF scriptet ikke kunne læse, en kunde der blev rettet bagefter, en mail der manglede), så foreslå én linje til `memory/skill-improvements.md`:
`- YYYY-MM-DD | "<hvad skete>" | foreslået ændring i én linje | open`
Skriv kun på et ja.
