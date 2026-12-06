---
name: befordring-udlign
description: Laver udligningsbilag for befordringsudlæg pr. kunde til og med en dato (standard i dag), viser dem til godkendelse, og sender de godkendte til Numina og markerer turene som udlignet. Bruges ved "udlign befordring", "udlign til 30. november", "lav udligningsbilag", "udlign <kunde> pr. dags dato".
---

# Befordring: udligning af udlæg pr. dags dato

Læs først `../../references/arbejdsmappe.md` og `../../references/befordring.md` (relativt til denne fil).

**Ét bilag pr. kunde.** Nævner brugeren en kunde, laves kun bilaget for den. Ellers laves et bilag for hver kunde, der har ture, som ikke er udlignet i perioden. Uden en dato bruges dagens dato som `--til`.

## Trin

1. **Komplet grundlag.** Kør `status`. Hvis der kan være nye Rejsekort-fakturaer i perioden, som ikke er overført, så søg i Gmail som i `befordring-overfoer` trin 3-4. Er der nye, så sig det og tilbyd at overføre dem først, så udligningen bliver komplet.
2. **Udkast pr. kunde.** Gem udkast i `<arbejdsmappe>/bilag/udligninger/udkast/`:
   `udlign --kunde "<kunde>" --til YYYY-MM-DD [--fra YYYY-MM-DD] [--nr-offset N] --pdf-out "<arbejdsmappe>/bilag/udligninger/udkast/udkast-<kunde>.pdf"`
   Første kunde får `--nr-offset 0`, den næste `1` osv. Uden `--fra` tages alle ikke-udlignede ture til og med `--til`. Udkastet ændrer ikke `befordring.md`. Outputtet giver `NR`, `KUNDE`, `PERIODE`, ture, dage, beløb og dagnumre. `OVER 60` viser dage over grænsen.
   Omdøb derefter filen til `Udligning <NR> <kunde>.pdf`.
3. **Vis.** Hent PDF'erne ind i sessionen (cloud: `device_stage_files`), og vis dem med `SendUserFile` (display `render`). Skriv pr. kunde: nummer, periode, ture, dage, beløb, og dage brugt af de 60. Nævn tydeligt dage over 60 og ture, der skiller sig ud (usædvanlig strækning eller beløb). Gentag ikke tabellen.
4. **Spørg:** "Skal jeg godkende udligningen og sende den til Numina?" Send intet før et ja. Brugeren kan godkende én kunde og ikke en anden.
5. **For hvert godkendt bilag:**
   - Send PDF'en med `send_message` til Numina-adressen. Emne: `Udligning af udlæg – befordring <NR> – <kunde>`. Brødtekst: kunde, periode, antal ture, antal dage, beløb. Vedhæft som filreference: `content: "sha256:<hex>:<absolut sti i sessionen>"`, `filename`, `mimeType: application/pdf` (hex fra `sha256sum`).
   - Tag en sikkerhedskopi af `befordring.md`, og kør `bekraeft --kunde "<kunde>" --til <samme> [--fra <samme>] --nr <NR> --sendt <dagens dato>`.
   - Flyt PDF'en fra `udkast/` til `bilag/udligninger/`.
   - Bekræft kort: nummer, kunde, beløb, sendt, og hvad der nu står som ikke udlignet.
6. **Ændringer.** Vil brugeren have en anden periode eller udelade ture, så flyt `--til`/`--fra` og lav et nyt udkast. Forkert kunde rettes med `kundedag`. Scriptet sletter ikke ture.

Numre har formen `U-<år>-<løbenummer>` og er fælles for alle kunder. En tur kan kun udlignes én gang. Afviste udkast bliver liggende i `udkast/` og kan ryddes op af brugeren.

## Friktion

Retter brugeren i udkastet (periode, ture, tekst på bilaget), så foreslå én linje til `memory/skill-improvements.md`, så self-improvement kan tage det op. Skriv kun på et ja.
