#!/usr/bin/env python3
"""Skat-overblik: hvor meget skal staa til moms og skat, og hvor meget kan haeves.

skat.md er hukommelsen. Scriptet laeser og skriver dens tabeller (kolonner findes
ud fra overskriftsraekken). Tal fra Numina gives som JSON (se `status`).

Kommandoer:
  init       --md FIL [--momsperiode kvartal|halvaar|maaned] [--buffer 10000]
             Opretter en tom skat.md. Fejler, hvis filen findes.
  indstil    --md FIL [--momsperiode P] [--buffer N] [--aar AAAA --sats 45 --grundlag TEKST]
             [--aar AAAA --brate N --brater 10] [--aar AAAA --fast BELØB]
             --fast: kendt beløb fra SKAT (fx restskat på forskudsopgørelsen); vinder over satsen.
             Retter indstillinger, skattesats pr. indkomstaar eller B-skat-plan.
  betaling   --md FIL --dato YYYY-MM-DD --type moms|B-skat|frivillig|restskat
             --periode 2026-Q4|2026 --beloeb 1.234,56 [--kilde TEKST] [--note TEKST]
             Logger en betaling til Skattestyrelsen. Springer over, hvis kilden findes.
  afregnet   --md FIL --periode 2026-Q4|2026 [--nej]
             Markerer en moms- eller skatteperiode som helt afregnet (eller aaben igen).
  haevning   --md FIL --dato YYYY-MM-DD --beloeb N [--kilde TEKST]
             Logger en overfoersel til privat. Springer over, hvis kilden findes.
  status     --md FIL --numina JSON-FIL [--skriv]
             JSON: {"dato": "YYYY-MM-DD", "bank": 40000.00,
                    "moms": {"2026-Q4": 25000.00},      # skyldig moms pr. periode (positiv)
                    "resultat": {"2026": 100000.00},    # overskud pr. indkomstaar (positiv)
                    "aabne_fakturaer": [{"nr": 2, "total": 62500.00, "moms": 12500.00}]}
             Med --skriv opdateres afsnittet Seneste status i skat.md.
  sats       --aar 2026 --overskud N [--loen N] [--anden N] [--kommune 25.0] [--kirke 0.0]
             --loen er AM-indkomst; --anden er personlig indkomst uden AM (dagpenge, fri bil).
             Beregner skatten af overskuddet oven i loennen (forenklet, se SATSER).

Alle beloeb er DKK. Positive tal = noget, der skal betales eller er betalt.
"""
import argparse
import datetime as dt
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

# Personskat. Kilde: themis.dk, Oversigt over beloebsgraenser 2026 (hentet 2026-12-10).
SATSER = {
    2026: dict(am=Decimal("0.08"), personfradrag=Decimal(54100), bund=Decimal("0.1201"),
               mellem=Decimal("0.075"), mellem_graense=Decimal(641200),
               top=Decimal("0.075"), top_graense=Decimal(777900),
               toptop=Decimal("0.05"), toptop_graense=Decimal(2592500),
               loft=Decimal("0.4457"),
               besk=Decimal("0.1275"), besk_maks=Decimal(63300),
               job=Decimal("0.045"), job_graense=Decimal(235200), job_maks=Decimal(3100)),
}

PERIODE_COLS = ["Indkomstår", "Sats", "Fast beløb", "Grundlag", "B-skat pr. rate", "Antal rater"]
BET_COLS = ["Dato", "Type", "Periode", "Beløb", "Kilde", "Note"]
HAEV_COLS = ["Dato", "Beløb", "Kilde"]
AFR_COLS = ["Periode", "Afregnet"]
SECTIONS = {"skattesats": PERIODE_COLS, "betalinger": BET_COLS, "hævninger": HAEV_COLS,
            "afregnede": AFR_COLS}
TYPER = {"moms", "B-skat", "frivillig", "restskat"}


# ---------- tal ----------
def dkk(s):
    if isinstance(s, (int, float, Decimal)):
        return Decimal(str(s))
    s = str(s).replace("DKK", "").replace("kr.", "").replace(" ", "").replace("%", "").strip()
    if not s or s == "-":
        return Decimal(0)
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    return Decimal(s)


def r2(d):
    return Decimal(d).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def fmt(d):
    s = f"{r2(d):,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pct(d):
    return f"{Decimal(d):.2f}".replace(".", ",").rstrip("0").rstrip(",") + " %"


def kvartal(dato):
    return f"{dato.year}-Q{(dato.month - 1) // 3 + 1}"


def momsfrist(periode, momsperiode):
    """Frist for indberetning og betaling (skat.dk). Kun kvartal og halvaar."""
    m = re.match(r"(\d{4})-Q([1-4])$", periode)
    if m:
        aar, q = int(m.group(1)), int(m.group(2))
        return {1: dt.date(aar, 6, 1), 2: dt.date(aar, 9, 1), 3: dt.date(aar, 12, 1),
                4: dt.date(aar + 1, 3, 1)}[q]
    m = re.match(r"(\d{4})-H([12])$", periode)
    if m:
        aar, h = int(m.group(1)), int(m.group(2))
        return dt.date(aar, 9, 1) if h == 1 else dt.date(aar + 1, 3, 1)
    return None


# ---------- markdown ----------
def blank():
    return {"meta": {}, **{k: [] for k in SECTIONS}}


def section_of(heading):
    h = heading.lower()
    for k in SECTIONS:
        if k in h:
            return k
    return None


def read_md(path):
    data = blank()
    cur, header, i_top = None, None, True
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            cur, header, i_top = section_of(ln[3:]), None, False
            continue
        m = re.match(r"^- \*\*(.+?):\*\* (.*)$", ln)
        if m and i_top:
            data["meta"][m.group(1)] = m.group(2).strip()
            continue
        if cur and ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if header is None:
                header = cells
            elif set("".join(cells)) <= set("-: "):
                continue
            else:
                data[cur].append(dict(zip(header, cells)))
    return data


def table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(out)


def write_md(path, data, status_txt=None):
    old = Path(path).read_text(encoding="utf-8") if Path(path).exists() else ""
    if status_txt is None:
        m = re.search(r"## Seneste status\n(.*?)(?=\n## |\Z)", old, re.S)
        status_txt = m.group(1).strip() if m else "Ingen endnu. Spørg \"hvor meget kan jeg hæve?\"."
    m = re.search(r"## Changelog\n(.*)\Z", old, re.S)
    changelog = m.group(1).strip() if m else ""
    meta = data["meta"]
    meta["Opdateret"] = dt.date.today().isoformat()
    order = ["Opdateret", "Momsperiode", "Buffer"]
    meta_lines = [f"- **{k}:** {meta[k]}" for k in order if k in meta] + \
                 [f"- **{k}:** {v}" for k, v in meta.items() if k not in order]
    bet = sorted(data["betalinger"], key=lambda r: r["Dato"])
    haev = sorted(data["hævninger"], key=lambda r: r["Dato"])
    txt = f"""# Skat og moms

Hukommelse for `skat-overblik` i Numina Co-Pilot. Redigeres af scriptet; ret i hånden kun hvis nødvendigt.

{chr(10).join(meta_lines)}

## Seneste status

{status_txt}

## Skattesats og B-skat pr. indkomstår

Sats er den andel af årets overskud, der sættes til side til skat (inkl. AM-bidrag). B-skat pr. rate står på forskudsopgørelsen.

{table(PERIODE_COLS, sorted(data["skattesats"], key=lambda r: r["Indkomstår"]))}

## Betalinger til Skattestyrelsen

Type: moms, B-skat, frivillig (frivillig indbetaling) eller restskat. Periode: momsperiode (fx 2026-Q4) eller indkomstår (fx 2026).

{table(BET_COLS, bet)}

## Afregnede perioder

En periode står her, når den er helt afregnet. Så regnes der ikke længere en reserve for den.

{table(AFR_COLS, sorted(data["afregnede"], key=lambda r: r["Periode"]))}

## Hævninger til privat

{table(HAEV_COLS, haev)}

## Changelog

{changelog}
"""
    Path(path).write_text(txt, encoding="utf-8")


def log(data_path, linje):
    p = Path(data_path)
    txt = p.read_text(encoding="utf-8")
    if "## Changelog" not in txt:
        txt += "\n## Changelog\n"
    txt = txt.rstrip() + f"\n- [{dt.date.today().isoformat()}] {linje}\n"
    p.write_text(txt, encoding="utf-8")


# ---------- sats ----------
def skat_af(aar, am_indkomst, kommune, kirke, anden=Decimal(0)):
    s = SATSER.get(aar)
    if s is None:
        s = SATSER[max(SATSER)]
    am = am_indkomst * s["am"]
    p = am_indkomst - am + anden               # personlig indkomst
    besk = min(am_indkomst * s["besk"], s["besk_maks"])
    job = min(max(am_indkomst - s["job_graense"], 0) * s["job"], s["job_maks"])
    skattepligtig = max(p - besk - job, 0)
    kom = (kommune + kirke) / 100
    bund = max(p - s["personfradrag"], 0) * s["bund"]
    kommuneskat = max(skattepligtig - s["personfradrag"], 0) * kom
    mellem_sats = max(s["mellem"] - max(s["bund"] + s["mellem"] + kommune / 100 - s["loft"], 0), 0)
    mellem = max(p - s["mellem_graense"], 0) * mellem_sats
    top = max(p - s["top_graense"], 0) * s["top"]
    toptop = max(p - s["toptop_graense"], 0) * s["toptop"]
    return dict(am=am, bund=bund, kommune=kommuneskat, mellem=mellem, top=top, toptop=toptop,
                total=am + bund + kommuneskat + mellem + top + toptop)


def cmd_sats(a):
    aar = int(a.aar)
    if aar not in SATSER:
        print(f"ADVARSEL: ingen satser for {aar} i scriptet; bruger {max(SATSER)}.")
    loen, ov = dkk(a.loen), dkk(a.overskud)
    k, kirke = dkk(a.kommune), dkk(a.kirke)
    anden = dkk(a.anden)
    uden = skat_af(aar, loen, k, kirke, anden)
    med = skat_af(aar, loen + ov, k, kirke, anden)
    ekstra = med["total"] - uden["total"]
    andel = (ekstra / ov * 100) if ov else Decimal(0)
    print(f"INDKOMSTÅR {aar}  løn (AM-indkomst) {fmt(loen)}  anden indkomst {fmt(anden)}  overskud {fmt(ov)}")
    print(f"PERSONLIG INDKOMST I ALT {fmt(loen + ov - (loen + ov) * SATSER.get(aar, SATSER[max(SATSER)])['am'] + anden)}")
    print(f"KOMMUNESKAT {pct(k)}  KIRKESKAT {pct(kirke)}")
    for key, navn in [("am", "AM-bidrag"), ("bund", "Bundskat"), ("kommune", "Kommune- og kirkeskat"),
                      ("mellem", "Mellemskat"), ("top", "Topskat"), ("toptop", "Toptopskat")]:
        d = med[key] - uden[key]
        if d:
            print(f"  {navn}: {fmt(d)}")
    print(f"SKAT AF OVERSKUD {fmt(ekstra)}")
    print(f"SATS {pct(r2(andel))}")
    print("Forenklet: ingen pension, renter, rejsefradrag eller andre fradrag. "
          "Forudsætter at A-skatten af lønnen dækker lønnens skat.")


# ---------- status ----------
def sats_for(data, aar):
    """(sats, fast beloeb, grundlag). Et fast beloeb (fx restskat fra SKAT) vinder over satsen."""
    for r in data["skattesats"]:
        if r["Indkomstår"] == str(aar) and (r.get("Sats") or r.get("Fast beløb")):
            fast = dkk(r["Fast beløb"]) if r.get("Fast beløb") else None
            sats = dkk(r["Sats"]) / 100 if r.get("Sats") else None
            return sats, fast, r.get("Grundlag", "")
    return None, None, ""


def cmd_status(a):
    data = read_md(a.md)
    n = json.loads(Path(a.numina).read_text(encoding="utf-8"))
    dato = dt.date.fromisoformat(n.get("dato") or dt.date.today().isoformat())
    bank = dkk(n["bank"])
    buffer = dkk(data["meta"].get("Buffer", "0"))
    momsperiode = data["meta"].get("Momsperiode", "kvartal")
    afregnet = {r["Periode"] for r in data["afregnede"] if r.get("Afregnet")}
    betalt = {}
    for b in data["betalinger"]:
        betalt[b["Periode"]] = betalt.get(b["Periode"], Decimal(0)) + dkk(b["Beløb"])

    linjer, adv = [], []
    moms_res = Decimal(0)
    for per, beloeb in sorted(n.get("moms", {}).items()):
        if per in afregnet:
            continue
        rest = dkk(beloeb) - betalt.get(per, Decimal(0))
        frist = momsfrist(per, momsperiode)
        fristtxt = f", frist {frist.strftime('%d-%m-%Y')}" if frist else ""
        linjer.append(f"| Moms {per} | {fmt(beloeb)} | {fmt(betalt.get(per, 0))} | {fmt(rest)} | skyldig{fristtxt} |")
        moms_res += max(rest, 0)
        if frist and 0 <= (frist - dato).days <= 21 and rest > 0:
            adv.append(f"Momsen for {per} skal betales senest {frist.strftime('%d-%m-%Y')}.")

    skat_res = Decimal(0)
    for aar, res in sorted(n.get("resultat", {}).items()):
        if aar in afregnet:
            continue
        sats, fast, grundlag = sats_for(data, aar)
        if fast is not None:
            rest = fast - betalt.get(aar, Decimal(0))
            note = f"fast beløb" + (f" ({grundlag})" if grundlag else "")
            linjer.append(f"| Skat {aar} | {fmt(fast)} | {fmt(betalt.get(aar, 0))} | {fmt(rest)} | {note} |")
            skat_res += max(rest, 0)
            continue
        if sats is None:
            adv.append(f"Ingen skattesats for {aar}. Sæt den med `indstil --aar {aar} --sats N`.")
            continue
        est = r2(max(dkk(res), 0) * sats)
        rest = est - betalt.get(aar, Decimal(0))
        note = f"{pct(sats * 100)} af {fmt(res)}" + (f" ({grundlag})" if grundlag else "")
        linjer.append(f"| Skat {aar} | {fmt(est)} | {fmt(betalt.get(aar, 0))} | {fmt(rest)} | {note} |")
        skat_res += max(rest, 0)

    reserve = moms_res + skat_res
    frit = bank - reserve - buffer
    fakt = n.get("aabne_fakturaer", [])
    fakt_total = sum((dkk(f["total"]) for f in fakt), Decimal(0))
    frit_efter = frit + fakt_total

    aar_nu = str(dato.year)
    haevet = sum((dkk(h["Beløb"]) for h in data["hævninger"] if h["Dato"].startswith(aar_nu)), Decimal(0))

    out = [f"Beregnet {dato.isoformat()} ud fra Numina.", "",
           "| Post | Skyldig | Betalt | Rest | Note |", "|---|---|---|---|---|", *linjer, "",
           f"- **Bank:** {fmt(bank)} kr.",
           f"- **Til side i alt:** {fmt(reserve)} kr. (moms {fmt(moms_res)}, skat {fmt(skat_res)})",
           f"- **Buffer:** {fmt(buffer)} kr.",
           f"- **Kan hæves nu:** {fmt(frit)} kr."]
    if fakt:
        nrs = ", ".join(str(f.get("nr")) for f in fakt)
        out.append(f"- **Når åbne fakturaer er betalt ({nrs}, {fmt(fakt_total)} kr.):** {fmt(frit_efter)} kr.")
    out.append(f"- **Hævet til privat i {aar_nu}:** {fmt(haevet)} kr.")
    if frit < 0:
        adv.append("Der står mindre i banken end det, der skal til side. Hæv ikke mere nu.")
    if adv:
        out += ["", *[f"Advarsel: {x}" for x in adv]]
    txt = "\n".join(out)
    print(txt)
    print()
    print(f"RESERVE {fmt(reserve)}")
    print(f"FRIT {fmt(frit)}")
    if fakt:
        print(f"FRIT_EFTER_FAKTURAER {fmt(frit_efter)}")
    if a.skriv:
        write_md(a.md, data, status_txt=txt)


# ---------- skriv ----------
def cmd_init(a):
    p = Path(a.md)
    if p.exists():
        sys.exit(f"{p} findes allerede")
    data = blank()
    data["meta"] = {"Momsperiode": a.momsperiode, "Buffer": fmt(dkk(a.buffer))}
    write_md(p, data)
    log(p, "Oprettet.")
    print(f"Oprettet {p}")


def find_aar(data, aar):
    for r in data["skattesats"]:
        if r["Indkomstår"] == str(aar):
            return r
    r = {c: "" for c in PERIODE_COLS}
    r["Indkomstår"] = str(aar)
    data["skattesats"].append(r)
    return r


def cmd_indstil(a):
    data = read_md(a.md)
    aend = []
    if a.momsperiode:
        data["meta"]["Momsperiode"] = a.momsperiode
        aend.append(f"momsperiode {a.momsperiode}")
    if a.buffer is not None:
        data["meta"]["Buffer"] = fmt(dkk(a.buffer))
        aend.append(f"buffer {fmt(dkk(a.buffer))}")
    if a.sats is not None or a.brate is not None or a.fast is not None:
        if not a.aar:
            sys.exit("--aar kræves sammen med --sats eller --brate")
        r = find_aar(data, a.aar)
        if a.fast is not None:
            r["Fast beløb"] = fmt(dkk(a.fast)) if a.fast else ""
            r["Grundlag"] = a.grundlag or r.get("Grundlag", "")
            aend.append(f"fast beløb {a.aar} {r['Fast beløb'] or 'fjernet'}")
        if a.sats is not None:
            r["Sats"] = pct(dkk(a.sats))
            r["Grundlag"] = a.grundlag or ""
            aend.append(f"sats {a.aar} {pct(dkk(a.sats))}")
        if a.brate is not None:
            r["B-skat pr. rate"] = fmt(dkk(a.brate))
            r["Antal rater"] = str(a.brater)
            aend.append(f"B-skat {a.aar} {fmt(dkk(a.brate))} x {a.brater}")
    write_md(a.md, data)
    log(a.md, "Indstillet: " + ", ".join(aend) + ".")
    print("OK " + ", ".join(aend))


def cmd_betaling(a):
    if a.type not in TYPER:
        sys.exit(f"--type skal være en af {sorted(TYPER)}")
    data = read_md(a.md)
    if a.kilde and any(b.get("Kilde") == a.kilde for b in data["betalinger"]):
        print(f"FINDES {a.kilde}")
        return
    data["betalinger"].append({"Dato": a.dato, "Type": a.type, "Periode": a.periode,
                               "Beløb": fmt(abs(dkk(a.beloeb))), "Kilde": a.kilde or "brugeren",
                               "Note": a.note or ""})
    write_md(a.md, data)
    log(a.md, f"Betaling {a.type} {a.periode} {fmt(dkk(a.beloeb))} kr. ({a.dato}).")
    print(f"LOGGET {a.type} {a.periode} {fmt(dkk(a.beloeb))}")


def cmd_afregnet(a):
    data = read_md(a.md)
    data["afregnede"] = [r for r in data["afregnede"] if r["Periode"] != a.periode]
    if not a.nej:
        data["afregnede"].append({"Periode": a.periode, "Afregnet": dt.date.today().isoformat()})
    write_md(a.md, data)
    log(a.md, f"{a.periode} markeret som {'åben' if a.nej else 'afregnet'}.")
    print(f"OK {a.periode} {'åben' if a.nej else 'afregnet'}")


def cmd_haevning(a):
    data = read_md(a.md)
    if a.kilde and any(h.get("Kilde") == a.kilde for h in data["hævninger"]):
        print(f"FINDES {a.kilde}")
        return
    data["hævninger"].append({"Dato": a.dato, "Beløb": fmt(abs(dkk(a.beloeb))),
                              "Kilde": a.kilde or "brugeren"})
    write_md(a.md, data)
    print(f"LOGGET hævning {a.dato} {fmt(abs(dkk(a.beloeb)))}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("--md", required=True)
    p.add_argument("--momsperiode", default="kvartal"); p.add_argument("--buffer", default="0")
    p = sub.add_parser("indstil"); p.add_argument("--md", required=True)
    p.add_argument("--momsperiode"); p.add_argument("--buffer")
    p.add_argument("--aar"); p.add_argument("--sats"); p.add_argument("--grundlag")
    p.add_argument("--fast", help="fast skattebeløb for året, fx restskat fra forskudsopgørelsen; tom streng fjerner")
    p.add_argument("--brate"); p.add_argument("--brater", default="10")
    p = sub.add_parser("betaling"); p.add_argument("--md", required=True)
    for x in ("--dato", "--type", "--periode", "--beloeb"):
        p.add_argument(x, required=True)
    p.add_argument("--kilde"); p.add_argument("--note")
    p = sub.add_parser("afregnet"); p.add_argument("--md", required=True)
    p.add_argument("--periode", required=True); p.add_argument("--nej", action="store_true")
    p = sub.add_parser("haevning"); p.add_argument("--md", required=True)
    p.add_argument("--dato", required=True); p.add_argument("--beloeb", required=True)
    p.add_argument("--kilde")
    p = sub.add_parser("status"); p.add_argument("--md", required=True)
    p.add_argument("--numina", required=True); p.add_argument("--skriv", action="store_true")
    p = sub.add_parser("sats"); p.add_argument("--aar", required=True)
    p.add_argument("--overskud", required=True); p.add_argument("--loen", default="0")
    p.add_argument("--anden", default="0", help="personlig indkomst uden AM-bidrag: dagpenge, fri bil")
    p.add_argument("--kommune", default="25.0"); p.add_argument("--kirke", default="0.0")
    a = ap.parse_args()
    {"init": cmd_init, "indstil": cmd_indstil, "betaling": cmd_betaling,
     "afregnet": cmd_afregnet, "haevning": cmd_haevning, "status": cmd_status,
     "sats": cmd_sats}[a.cmd](a)


if __name__ == "__main__":
    main()
