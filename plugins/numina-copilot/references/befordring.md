# Befordring: fælles regler

Bruges af `befordring-overfoer` og `befordring-udlign`. Læs også `arbejdsmappe.md`.

Brugeren betaler sine togrejser privat med Rejsekort-appen. Kvitteringerne kommer på mail, og de skal:
1. videresendes til Numina (bogføringens bilagsindbakke),
2. registreres tur for tur i `memory/befordring.md` og knyttes til den rigtige kunde,
3. tælles pr. kunde efter 60-dages-reglen,
4. udlignes som udlæg pr. kunde, når brugeren beder om det, med et detaljeret bilag.

Undtagelse: ture betalt med firmaets kort (**Firmakort** i `profil.md`, og DSB-billetter) er ikke udlæg. De videresendes og registreres med `--firmabetalt`, tæller i 60-dages-reglen, men udlignes aldrig.

## Oplysninger fra hukommelsen

Hent disse fra `memory/profil.md` og toppen af `memory/befordring.md`. Skriv dem aldrig fast i en skill.
- **Numina-adresse** (bilagsindbakke, fx `xxx@bilag.numina.app`)
- **Gmail-konto** og **Rejsekort-afsender** (standard `noreply@rejsekort.dk`, emne "Rejsekort faktura – <dato>", én PDF pr. mail)
- **Udlagt af** (navnet på udligningsbilaget)
- **Kunder**: tabellen Kunder i `befordring.md`

`befordring.md` er den eneste kilde til, hvad der er overført, hvilken kunde hver tur hører til, og hvad der er udlignet. Ret den aldrig i hånden, når scriptet kan gøre det.

## Kunder

- **Alle ture hører til den primære kunde**, medmindre brugeren udtrykkeligt siger, at han var hos en anden kunde på bestemte dage. Gæt aldrig kunden ud fra stationer eller tidspunkter.
- Når han siger det, fx "den 13. november var jeg hos Kunde B", så kør `kundedag --kunde "Kunde B" --dato 2026-11-13[,...]` **før** nye ture tilføjes. Datoen huskes i tabellen Kundedage. Senere ture får automatisk den rigtige kunde, og registrerede ture rettes. Udlignede ture rettes ikke. Scriptet advarer om det, og det skal siges til brugeren.
- Ny kunde: `kunde --navn X --type sekundær`. Skift primær kunde: `--type primær`.

## 60-dages-reglen (SKAT)

- Skattefri godtgørelse for befordring mellem hjem og samme arbejdsplads gælder højst 60 dage inden for en rullende periode på 12 måneder. Kun dage med rejse fra eller til hjemmet tæller.
- Perioden starter forfra, hvis der går 60 arbejdsdage i træk uden besøg hos kunden. Scriptet regner ikke afbrydelsen ud. Nævn den, når en kunde nærmer sig 60 dage.
- Scriptet tæller unikke rejsedage pr. kunde i de forudgående 12 måneder. Dage før de registrerede data lægges ind med `kunde --navn X --tidligere-dage N`.
- Sig det altid, når en kunde har 10 dage eller færre tilbage, eller når grænsen er overskredet.

## Scriptets kommandoer

`python3 <script> <kommando> --md <arbejdsmappe>/memory/befordring.md ...`

| Kommando | Bruges til |
|---|---|
| `status [--dato]` | Overblik: seneste overførsel, kundedage, registrerede Gmail-ID'er, dage brugt pr. kunde |
| `add --pdf --gmail-id --overfort [--firmabetalt]` | Tilføj en Rejsekort-faktura. Kontrollerer at turene summer til "I alt" |
| `manual --dato --fra --til --beloeb [--kunde --afgang --ankomst --ref --gmail-id --overfort --firmabetalt]` | Tur uden Rejsekort-PDF (fx DSB-billet). Med `--gmail-id` registreres mailen også som overført |
| `kundedag --kunde --dato` | Dage hos en anden kunde end den primære |
| `kunde --navn [--type] [--tidligere-dage]` | Opret eller ret kunde |
| `udlign --kunde --til [--fra] [--nr-offset] --pdf-out` | Udkast til udligningsbilag. Ændrer ikke filen |
| `bekraeft --kunde --til [--fra] --nr --sendt` | Markér turene som udlignet |
| `init --navn --numina [--kunde]` | Opret en tom `befordring.md` (kun setup) |

## Andre ønsker

- **"Hvad mangler?" / "hvor mange dage har jeg brugt?":** kør `status` (`--dato` for en anden dato end i dag) og svar kort pr. kunde.
- **DSB-billet:** fanges af `befordring-overfoer` (afsender dsb@service.dsb.dk) og registreres med `manual ... --gmail-id --firmabetalt`.
- **Anden tur uden PDF:** `manual`, når brugeren beder om det. Videresend også mailen til Numina, hvis den findes.

- [2026-12-10] Firmabetalte ture (`--firmabetalt`) og DSB tilføjet (self-improvement).
