# Numina Co-Pilot

Holder styr på bilag til bogføringen i Numina. Bygget efter samme principper som PM Co-Pilot: en hukommelse i din egen mappe, en setup der lærer dig at kende, konkrete hjælpere, og et loop der forbedrer systemet ud fra, hvordan du bruger det.

## Opbygning

```
numina-copilot/
├── .claude-plugin/marketplace.json   # gør repoet til en plugin-markedsplads
├── plugins/numina-copilot/           # selve pluginnet
│   ├── .claude-plugin/plugin.json
│   ├── CHANGELOG.md
│   ├── skills/
│   │   ├── setup/                    # "sæt mig op"
│   │   ├── first-run/                # tør kørsel og kalibrering
│   │   ├── improve/                  # vurder en idé udefra
│   │   ├── self-improvement/         # lær af brugen, nye hjælpere
│   │   ├── befordring-overfoer/      # Rejsekort-bilag til Numina
│   │   └── befordring-udlign/        # udligningsbilag pr. dags dato
│   ├── references/                   # fælles regler (arbejdsmappe, befordring)
│   ├── scripts/befordring.py
│   ├── templates/                    # CLAUDE.md og memory/ til setup
│   └── hooks/                        # SessionStart: peg på hukommelsen
```

Dine data ligger **ikke** i dette repo, men i en separat arbejdsmappe, som setup opretter, fx:

```
numina-workspace/
├── CLAUDE.md
├── memory/  (profil, befordring, beslutninger, skill-improvements, _backups)
└── bilag/   (rejsekort, udligninger)
```

Pluginnet og dine data er adskilt. En opdatering af pluginnet rører aldrig arbejdsmappen, og bilag kan aldrig ende i git. Stien står i `memory/profil.md`.

## Hjælpere

- **befordring-overfoer**: "send mine Rejsekort-bilag til Numina". Videresender nye kvitteringer, registrerer turene pr. kunde og tæller 60-dages-reglen.
- **befordring-udlign**: "udlign befordring pr. dags dato". Ét bilag pr. kunde, vist til godkendelse, sendt til Numina på dit ja.

## Loops

- **setup** og **first-run**: kom i gang og kalibrér.
- **self-improvement**: afstemning mod Gmail, forslag til nye hjælpere (andre bilagstyper), huller i hukommelsen, og gennemførsel af friktionsloggen.
- **improve**: indsæt et link eller en idé, få Adopt/Adapt/Skip.

## Udvikling

- Ret skills og script her i `plugins/numina-copilot/`.
- Hæv versionen i `plugin.json` og skriv i `CHANGELOG.md`. Hooken meddeler opdateringen én gang.
- Test scriptet: `python3 plugins/numina-copilot/scripts/befordring.py status --md ../numina-workspace/memory/befordring.md`.
- Forbedringer fra self-improvement og improve rettes her, committes og pushes. Arbejdsmappen rører aldrig git.

## Installation (når det er klar)

Læg repoet på GitHub, og tilføj det i Cowork under **Customize > Plugins > Add marketplace**. Indtil da kan pluginnet installeres fra en `.plugin`-fil.
