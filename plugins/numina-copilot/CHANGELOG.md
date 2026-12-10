# Changelog

Hvad der er ændret i hver version. Nyeste først.

## 0.2.0

- Ny hjælper **skat-overblik**: viser hvad der skal stå til side til moms og skat ud fra Numina, og hvor meget der kan hæves. Logger betalinger til Skattestyrelsen og hævninger i `memory/skat.md`, og kan beregne en skattesats ud fra løn, dagpenge og forventet overskud (`scripts/skat.py`).
- **befordring-overfoer** henter nu også DSB-billetter og læser betalingskortet. Bilag betalt med firmakortet registreres med `--firmabetalt`: de tæller i 60-dages-reglen, men udlignes ikke.
- Scriptet: `--firmabetalt` på `add` og `manual`, og `manual` kan registrere Gmail-ID, så mailen ikke overføres to gange.

## 0.1.0

- Første version, bygget efter samme principper som PM Co-Pilot: setup, first-run, improve og self-improvement, plus en hukommelse i din egen arbejdsmappe.
- Første hjælper: befordring, delt i to skills. **befordring-overfoer** sender nye Rejsekort-kvitteringer til Numina og registrerer turene. **befordring-udlign** laver udligningsbilag pr. kunde pr. dags dato og sender dem til Numina, når du siger ja.
- Scriptet har ingen personlige værdier indbygget længere. Navn og Numina-adresse står i din hukommelse.
