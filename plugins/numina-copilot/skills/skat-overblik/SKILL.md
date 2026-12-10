---
name: skat-overblik
description: Viser hvor meget der skal stå til side til moms og skat (B-skat/restskat), og hvor meget der kan hæves til privat, ud fra Numina og en log over betalinger til Skattestyrelsen. Bruges ved "hvor meget kan jeg hæve?", "hvad skal jeg sætte til side?", "har jeg råd til at hæve 20.000?", "jeg har betalt momsen", "jeg har betalt B-skat", "log en betaling til SKAT", "hvad bliver min skat?", "regn min skattesats ud".
---

# Skat-overblik: moms, skat og hvad der kan hæves

Læs først `../../references/arbejdsmappe.md` (relativt til denne fil). Hukommelsen er `<arbejdsmappe>/memory/skat.md`; den skrives kun af scriptet `../../scripts/skat.py`. Findes filen ikke, så opret den med `init --md <fil> --momsperiode kvartal --buffer <beløb>` efter at have spurgt om momsperiode og buffer.

Alle tal kommer fra Numina eller scriptet. Regn aldrig i hovedet.

## Trin: "hvor meget kan jeg hæve?"

1. **Hent fra Numina** (indkomståret er kalenderåret; brug regnskabsårets start, hvis det er senere):
   - `get_account_balances` fra årets start til i dag, `granularity: quarter` (ved kvartalsmoms). Moms pr. periode = minus summen af net_change på 6902, 6903, 6906 og 6907 i perioden (positiv = skyldig). Resultat = minus `PERIODENS RESULTAT` (4990) for året.
   - `get_bank_balances`: saldo for virksomhedens konto. Sig, hvis den er synkroniseret for mere end et døgn siden.
   - `list_invoices` med `payment_state: ["open"]`, `include_line_items: false`: nr., total.
   - `search_bank_transactions` siden sidste kørsel: find betalinger til Skattestyrelsen (tekst "Skattestyrelsen", "SKAT", "Skattekonto") og overførsler til privat ("Overført til privat").
2. **Nye betalinger.** For hver ny betaling til Skattestyrelsen: foreslå type og periode (moms for seneste afsluttede momsperiode, eller B-skat for indeværende år), og log den på brugerens ja med `betaling ... --kilde bank:<bank_transaction_id>`. Overførsler til privat logges med `haevning ... --kilde bank:<id>` uden at spørge (scriptet springer dubletter over).
3. **Beregn.** Skriv tallene til en JSON-fil i sessionen og kør `status --md <skat.md> --numina <json> --skriv`. Tag sikkerhedskopi af `skat.md` i `memory/_backups/` først.
4. **Svar kort:** "Kan hæves nu", hvad der står til side (moms og skat), og beløbet når åbne fakturaer er betalt. Gentag advarsler fra scriptet. Spørger brugeren om et konkret beløb, så sig ja/nej ud fra "Kan hæves nu".

## Trin: "jeg har betalt ..."

Log med `betaling --dato --type moms|B-skat|frivillig|restskat --periode 2026-Q4|2026 --beloeb`. Når en momsperiode er indberettet og betalt fuldt, eller en årsopgørelse er afsluttet, kør `afregnet --periode <periode>`. Sig: `Noteret i memory/skat.md: <betaling>.`

## Trin: skattesats

Satsen pr. indkomstår er andelen af overskuddet, der sættes til side (inkl. AM-bidrag). Beregn den med
`sats --aar <år> --loen <AM-indkomst fra lønsedler> --anden <dagpenge + fri bil m.m.> --overskud <forventet årsoverskud> --kommune <%> --kirke <%>`
og gem den med `indstil --aar <år> --sats <SATS> --grundlag "<kort forklaring>"`. Har brugeren en forskudsopgørelse med et konkret beløb (restskat eller samlet B-skat), så gem det med `indstil --aar <år> --fast <beløb> --grundlag "<kilde og dato>"`; et fast beløb vinder over satsen. B-skat fra forskudsopgørelsen gemmes med `indstil --aar <år> --brate <beløb> --brater 10`. Scriptets satser findes kun for de år, der står i `SATSER`; mangler året, så sig det og foreslå at tilføje dem.

## Grænser

- Det er et overslag til likviditetsstyring, ikke en skatteberegning. Henvis til revisor eller skat.dk ved tvivl.
- Momsen skyldes fra fakturadatoen, også når kunden ikke har betalt. Sig det, hvis "Kan hæves nu" er negativ på grund af ubetalte fakturaer.
- Intet betales eller indberettes herfra.

## Friktion

Retter brugeren et tal eller en antagelse (sats, periode, en betaling der blev logget forkert), så foreslå én linje til `memory/skill-improvements.md`. Skriv kun på et ja.
