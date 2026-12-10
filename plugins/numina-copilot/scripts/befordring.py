#!/usr/bin/env python3
"""Befordring: Rejsekort-ture per kunde, overfoersler til Numina, 60-dages-taelling
og udligninger.

befordring.md er den eneste hukommelse. Scriptet laeser og skriver dens tabeller
(kolonner findes ud fra overskriftsraekken, saa raekkefoelgen maa gerne aendres).

Kommandoer:
  init      --md FIL --navn "Fornavn Efternavn" --numina ADRESSE [--kunde K]
            Opretter en tom befordring.md (bruges af setup). Fejler, hvis filen findes.
  add       --md FIL --pdf PDF --gmail-id ID [--overfort YYYY-MM-DD] [--firmabetalt]
            Laeser en Rejsekort-kvittering (PDF) og tilfoejer turene + fakturaen.
            Turene faar kunden fra tabellen Kundedage, ellers den primaere kunde.
            Springer over, hvis Gmail-ID'et allerede findes.
  manual    --md FIL --dato YYYY-MM-DD --fra X --til Y --beloeb 58,00
            [--kunde K] [--afgang HH:MM] [--ankomst HH:MM] [--ref TEKST]
            [--gmail-id ID --overfort YYYY-MM-DD] [--firmabetalt]
  --firmabetalt: turen er betalt med firmaets kort. Den taeller i 60-dages-reglen,
            men er ikke et udlaeg og udlignes aldrig (Udligning = "firmakort").
  kundedag  --md FIL --kunde K --dato YYYY-MM-DD[,YYYY-MM-DD...]
            Husker at brugeren var hos kunde K de dage, og retter allerede
            registrerede ture. Ture, der allerede er udlignet, aendres ikke (advarsel).
  kunde     --md FIL --navn K [--type primær|sekundær] [--tidligere-dage N]
            Opretter/retter en kunde. Kun én kunde kan vaere primaer.
  status    --md FIL [--dato YYYY-MM-DD]
  udlign    --md FIL --kunde K --til YYYY-MM-DD [--fra YYYY-MM-DD] --pdf-out FIL
            Udkast til udligningsbilag for kundens ikke-udlignede ture.
            AEndrer IKKE befordring.md.
  bekraeft  --md FIL --kunde K --til YYYY-MM-DD [--fra YYYY-MM-DD] --nr NR
            [--sendt YYYY-MM-DD]

AEndringer:
  2026-12-10  --firmabetalt paa add og manual; manual kan registrere Gmail-ID (self-improvement).
"""
import argparse
import datetime as dt
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

GRAENSE = 60
FIRMA = "firmakort"  # Udligning-vaerdi for ture betalt med firmaets kort
MAANED = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "maj": 5, "may": 5, "jun": 6,
          "jul": 7, "aug": 8, "sep": 9, "okt": 10, "oct": 10, "nov": 11, "dec": 12}

KUNDE_COLS = ["Kunde", "Type", "Tidligere dage"]
KUNDEDAG_COLS = ["Dato", "Kunde"]
FAKTURA_COLS = ["Gmail-ID", "Rejsedato", "Reference", "Beløb", "Overført til Numina"]
TUR_COLS = ["Dato", "Kunde", "Afgang", "Fra", "Ankomst", "Til", "Beløb", "Reference",
            "Udligning"]
UDL_COLS = ["Nr", "Kunde", "Dato", "Periode", "Dage", "Ture", "Beløb", "Sendt til Numina"]
SECTIONS = {"kunder": KUNDE_COLS, "kundedage": KUNDEDAG_COLS, "fakturaer": FAKTURA_COLS,
            "ture": TUR_COLS, "udligninger": UDL_COLS}


# ---------- tal ----------
def dkk(s):
    s = str(s).replace("DKK", "").replace("kr.", "").replace(" ", "").strip()
    if not s:
        return Decimal(0)
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    return Decimal(s)


def fmt(d):
    s = f"{Decimal(d):,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def iso(s):
    return dt.date.fromisoformat(s)


def dk_dato(s):
    return iso(s).strftime("%d-%m-%Y")


# ---------- PDF-parser ----------
DATO_RE = re.compile(r"^\s*(\d{1,2}) (\w{3})\.? (\d{4})\s*$")
TUR_RE = re.compile(r"^\s*(\d{2}:\d{2}) (.+?)\s+→\s+.*?DKK\s+([\d.,]+)\s*$")
ANK_RE = re.compile(r"^\s*(\d{2}:\d{2}) (.+?)\s*$")
TOTAL_RE = re.compile(r"^\s*I alt\s+DKK\s+([\d.,]+)")
REF_RE = re.compile(r"Reference:\s*(\S+)?")


def clean_st(s):
    return re.sub(r"\s+", " ", s.replace("|", "/")).strip()


def parse_pdf(path):
    txt = subprocess.run(["pdftotext", "-layout", str(path), "-"],
                         capture_output=True, text=True, check=True).stdout
    lines = txt.splitlines()
    ref, dato, total, ture = None, None, None, []
    for i, ln in enumerate(lines):
        m = REF_RE.search(ln)
        if m and ref is None:
            ref = m.group(1)
            if not ref:  # referencen er brudt til naeste linje
                for nxt in lines[i + 1:i + 3]:
                    tok = nxt.split()
                    if tok:
                        ref = tok[-1]
                        break
            continue
        m = DATO_RE.match(ln)
        if m and m.group(2).lower()[:3] in MAANED:
            dato = dt.date(int(m.group(3)), MAANED[m.group(2).lower()[:3]], int(m.group(1)))
            continue
        m = TUR_RE.match(ln)
        if m:
            if dato is None:
                raise ValueError(f"{path}: tur før dato")
            ank_t, til = "", ""
            for nxt in lines[i + 1:i + 4]:
                mm = ANK_RE.match(nxt)
                if mm:
                    ank_t, til = mm.group(1), mm.group(2)
                    break
            ture.append({"Dato": dato.isoformat(), "Afgang": m.group(1),
                         "Fra": clean_st(m.group(2)), "Ankomst": ank_t,
                         "Til": clean_st(til), "Beløb": dkk(m.group(3))})
            continue
        m = TOTAL_RE.match(ln)
        if m:
            total = dkk(m.group(1))
    if not ture:
        raise ValueError(f"{path}: ingen ture fundet")
    s = sum(t["Beløb"] for t in ture)
    if total is not None and s != total:
        raise ValueError(f"{path}: turene summer til {s}, men 'I alt' er {total}")
    for t in ture:
        t["Reference"] = ref or ""
    return {"ref": ref or "", "dato": ture[0]["Dato"],
            "total": total if total is not None else s, "ture": ture}


# ---------- befordring.md ----------
def blank():
    return {"meta": {},
            "kunder": [], "kundedage": [], "fakturaer": [], "ture": [], "udligninger": []}


def section_of(heading):
    h = heading.lower()
    for key in ("kundedage", "kunder", "fakturaer", "ture", "udligninger"):
        if h.startswith(key):
            return key
    return None


def read_md(path):
    p = Path(path)
    data = blank()
    if not p.exists():
        return data
    section, header = None, None
    for ln in p.read_text(encoding="utf-8").splitlines():
        if ln.startswith("#"):
            section = section_of(ln.lstrip("#").strip()) if ln.startswith("## ") else None
            header = None
            continue
        m = re.match(r"^- \*\*(.+?):\*\* (.*)$", ln)
        if m and section is None:
            data["meta"][m.group(1)] = m.group(2)
            continue
        if section and ln.startswith("|"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if header is None:
                header = cells
                continue
            if all(set(c) <= set("-: ") for c in cells):
                continue
            row = dict(zip(header, cells))
            data[section].append({c: row.get(c, "") for c in SECTIONS[section]})
    for sec, cols in (("ture", ["Beløb"]), ("fakturaer", ["Beløb"]), ("udligninger", ["Beløb"])):
        for r in data[sec]:
            for c in cols:
                r[c] = dkk(r[c])
    for k in data["kunder"]:
        k["Tidligere dage"] = int(k["Tidligere dage"] or 0)
    return data


def primaer(data):
    for k in data["kunder"]:
        if k["Type"].lower().startswith("prim"):
            return k["Kunde"]
    sys.exit("FEJL: ingen primær kunde i tabellen Kunder")


def find_kunde(data, navn):
    for k in data["kunder"]:
        if k["Kunde"].lower() == navn.lower():
            return k["Kunde"]
    sys.exit(f"FEJL: ukendt kunde '{navn}'. Kendte: " +
             ", ".join(k["Kunde"] for k in data["kunder"]))


def kunde_for_dato(data, dato):
    for kd in data["kundedage"]:
        if kd["Dato"] == dato:
            return kd["Kunde"]
    return primaer(data)


def table(cols, rows):
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for r in rows:
        vals = [fmt(r[c]) if isinstance(r.get(c), Decimal) else str(r.get(c, "")) for c in cols]
        out.append("| " + " | ".join(vals) + " |")
    return "\n".join(out)


# ---------- 60-dages-reglen ----------
def kundedatoer(data, kunde):
    return sorted({t["Dato"] for t in data["ture"] if t["Kunde"] == kunde})


def dage_12_mdr(data, kunde, paa_dato):
    """Antal dage hos kunden i de 12 maaneder til og med paa_dato (inkl. tidligere dage)."""
    slut = iso(paa_dato)
    try:
        start = slut.replace(year=slut.year - 1)
    except ValueError:  # 29. feb
        start = slut.replace(year=slut.year - 1, day=28)
    n = sum(1 for d in kundedatoer(data, kunde) if start < iso(d) <= slut)
    ekstra = next((k["Tidligere dage"] for k in data["kunder"] if k["Kunde"] == kunde), 0)
    return n + ekstra


def kunde_stats(data, kunde, paa_dato):
    ture = [t for t in data["ture"] if t["Kunde"] == kunde]
    aabne = [t for t in ture if not t["Udligning"]]
    brugt = dage_12_mdr(data, kunde, paa_dato)
    datoer = kundedatoer(data, kunde)
    return {"ture": len(ture), "dage": len(datoer),
            "sum": sum((t["Beløb"] for t in ture), Decimal(0)),
            "aabne_ture": len(aabne), "aabne_dage": len({t["Dato"] for t in aabne}),
            "aabne_sum": sum((t["Beløb"] for t in aabne), Decimal(0)),
            "brugt": brugt, "tilbage": GRAENSE - brugt,
            "foerste": datoer[0] if datoer else "", "seneste": datoer[-1] if datoer else ""}


def tael_linje(s):
    if s["tilbage"] < 0:
        return f"{s['brugt']} af {GRAENSE} dage – GRÆNSEN ER OVERSKREDET med {-s['tilbage']} dage"
    adv = " – ADVARSEL: tæt på grænsen" if s["tilbage"] <= 10 else ""
    return f"{s['brugt']} af {GRAENSE} dage brugt, {s['tilbage']} tilbage{adv}"


def write_md(path, data):
    data["fakturaer"].sort(key=lambda f: (f["Rejsedato"], f["Gmail-ID"]))
    data["ture"].sort(key=lambda t: (t["Dato"], t["Afgang"]))
    data["kundedage"].sort(key=lambda k: k["Dato"])
    idag = dt.date.today().isoformat()
    overf = [f["Overført til Numina"] for f in data["fakturaer"] if f["Overført til Numina"]]
    rejse = [f["Rejsedato"] for f in data["fakturaer"] if f["Overført til Numina"]]
    meta = dict(data["meta"])
    meta["Opdateret"] = idag
    meta["Senest overført til Numina"] = (f"{max(overf)} (seneste rejsedato {max(rejse)})"
                                         if overf else "ingen")
    meta["Seneste udligning"] = (f"{data['udligninger'][-1]['Nr']} "
                                 f"({data['udligninger'][-1]['Kunde']}, "
                                 f"{data['udligninger'][-1]['Periode']})"
                                 if data["udligninger"] else "ingen")
    for k in list(meta):
        if k.startswith("Ture i alt") or k.startswith("Ikke udlignet"):
            del meta[k]
    order = ["Opdateret", "Udlagt af", "Numina-adresse", "Senest overført til Numina", "Seneste udligning"]
    keys = order + [k for k in meta if k not in order]
    head = "\n".join(f"- **{k}:** {meta[k]}" for k in keys if k in meta)

    st_rows = []
    for k in data["kunder"]:
        s = kunde_stats(data, k["Kunde"], idag)
        st_rows.append({"Kunde": k["Kunde"], "Ture i alt": str(s["ture"]),
                        "Dage i alt": str(s["dage"]), "Beløb i alt": s["sum"],
                        "Ikke udlignet": f"{s['aabne_ture']} ture / {s['aabne_dage']} dage / "
                                         f"{fmt(s['aabne_sum'])} kr.",
                        "60-dages-reglen (12 mdr.)": tael_linje(s)})
    st_cols = ["Kunde", "Ture i alt", "Dage i alt", "Beløb i alt", "Ikke udlignet",
               "60-dages-reglen (12 mdr.)"]

    md = f"""# Befordring – Rejsekort

Hukommelse for befordrings-skills i Numina Co-Pilot. Redigeres af scriptet; ret i hånden kun hvis nødvendigt.

{head}

## Status per kunde

Beregnet {idag}. Dage tælles per kunde i en rullende periode på 12 måneder (60-dages-reglen).

{table(st_cols, st_rows)}

## Kunder

Alle ture hører til den primære kunde, medmindre datoen står under Kundedage. "Tidligere dage" er dage hos kunden inden for de seneste 12 måneder, som ikke står i tabellen Ture.

{table(KUNDE_COLS, data["kunder"])}

## Kundedage

Dage hos en anden kunde end den primære.

{table(KUNDEDAG_COLS, data["kundedage"])}

## Fakturaer overført til Numina

{table(FAKTURA_COLS, data["fakturaer"])}

## Ture

En linje per tur. Kolonnen Udligning er tom, indtil turen er udlignet. "firmakort" betyder betalt med firmaets kort: tæller i 60-dages-reglen, men udlignes ikke.

{table(TUR_COLS, data["ture"])}

## Udligninger

{table(UDL_COLS, data["udligninger"])}
"""
    Path(path).write_text(md, encoding="utf-8")


# ---------- udligning ----------
def vaelg(data, kunde, fra, til):
    return [t for t in data["ture"] if t["Kunde"] == kunde and not t["Udligning"]
            and t["Dato"] <= til and (fra is None or t["Dato"] >= fra)]


def naeste_nr(data, til):
    aar = til[:4]
    n = sum(1 for u in data["udligninger"] if u["Nr"].startswith(f"U-{aar}-")) + 1
    return f"U-{aar}-{n:02d}"


def lav_pdf(data, kunde, ture, nr, fra, til, out):
    NAVN = data["meta"].get("Udlagt af", "").strip()
    if not NAVN:
        sys.exit("FEJL: 'Udlagt af' mangler øverst i befordring.md (kør setup eller tilføj "
                 "linjen '- **Udlagt af:** Navn').")
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    st = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm,
                            title=f"Udligning {nr} – {kunde}", author=NAVN)
    dage = len({t["Dato"] for t in ture})
    total = sum((t["Beløb"] for t in ture), Decimal(0))
    periode = f"{dk_dato(fra or ture[0]['Dato'])} – {dk_dato(til)}"
    dagnr = {d: dage_12_mdr(data, kunde, d) for d in {t["Dato"] for t in ture}}
    over = sorted(d for d, n in dagnr.items() if n > GRAENSE)
    el = [Paragraph("Udligning af udlæg – befordring", st["Title"]),
          Paragraph(f"<b>Kunde:</b> {kunde} &nbsp;&nbsp; <b>Bilag:</b> {nr} &nbsp;&nbsp; "
                    f"<b>Udlagt af:</b> {NAVN}", st["Normal"]),
          Paragraph(f"<b>Periode:</b> {periode} &nbsp;&nbsp; <b>Udarbejdet:</b> "
                    f"{dk_dato(dt.date.today().isoformat())} &nbsp;&nbsp; <b>Betalt med:</b> "
                    f"Rejsekort (privat betalingskort)", st["Normal"]),
          Spacer(1, 6 * mm)]
    rows = [["Dato", "Dag nr.*", "Afgang", "Fra", "Til", "Reference", "Beløb (kr.)"]]
    for t in ture:
        rows.append([dk_dato(t["Dato"]), str(dagnr[t["Dato"]]), t["Afgang"],
                     Paragraph(t["Fra"], st["BodyText"]), Paragraph(t["Til"], st["BodyText"]),
                     t["Reference"], fmt(t["Beløb"])])
    rows.append(["", "", "", "", "", "Antal ture", str(len(ture))])
    rows.append(["", "", "", "", "", "Antal dage", str(dage)])
    rows.append(["", "", "", "", "", "Til udligning", fmt(total)])
    w = [19 * mm, 14 * mm, 12 * mm, 36 * mm, 36 * mm, 40 * mm, 21 * mm]
    tb = Table(rows, colWidths=w, repeatRows=1)
    n = len(rows)
    tb.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 9),
        ("FONT", (0, 1), (-1, -1), "Helvetica", 8.5),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8E8E8")),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("ALIGN", (-1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, n - 4), [colors.white, colors.HexColor("#F7F7F7")]),
        ("LINEABOVE", (0, n - 3), (-1, n - 3), 0.6, colors.black),
        ("FONT", (5, n - 3), (-1, -1), "Helvetica-Bold", 9),
        ("LINEABOVE", (5, n - 1), (-1, n - 1), 0.6, colors.black),
        ("LINEBELOW", (5, n - 1), (-1, n - 1), 1.2, colors.black),
    ]))
    note = (f"* Dag nr.: antal dage hos {kunde} i de 12 måneder til og med datoen "
            f"(60-dages-reglen).")
    if over:
        note += (" <b>Bemærk: følgende dage ligger over 60 dage: "
                 + ", ".join(dk_dato(d) for d in over) + ".</b>")
    el += [tb, Spacer(1, 4 * mm), Paragraph(note, st["Italic"]), Spacer(1, 6 * mm),
           Paragraph(f"Beløbet på <b>{fmt(total)} kr.</b> for {len(ture)} ture på {dage} "
                     f"{'dag' if dage == 1 else 'dage'} "
                     f"hos {kunde} udbetales til {NAVN} som udligning af udlæg. Turene er "
                     f"dokumenteret af Rejsekort-kvitteringerne med de angivne referencer, "
                     f"som er sendt til Numina.", st["Normal"])]
    doc.build(el)
    return dage, total, dagnr, over


# ---------- kommandoer ----------
def cmd_init(a):
    if Path(a.md).exists():
        sys.exit(f"FEJL: {a.md} findes allerede. init overskriver aldrig.")
    data = blank()
    data["meta"]["Udlagt af"] = a.navn
    data["meta"]["Numina-adresse"] = a.numina
    if a.kunde:
        data["kunder"].append({"Kunde": a.kunde, "Type": "primær", "Tidligere dage": 0})
    Path(a.md).parent.mkdir(parents=True, exist_ok=True)
    write_md(a.md, data)
    print(f"OPRETTET: {a.md}")


def cmd_add(a):
    data = read_md(a.md)
    if any(f["Gmail-ID"] == a.gmail_id for f in data["fakturaer"]):
        print(f"SPRUNGET OVER: {a.gmail_id} findes allerede")
        return
    p = parse_pdf(a.pdf)
    data["fakturaer"].append({"Gmail-ID": a.gmail_id, "Rejsedato": p["dato"],
                              "Reference": p["ref"], "Beløb": p["total"],
                              "Overført til Numina": a.overfort or ""})
    kunder = set()
    for t in p["ture"]:
        t["Kunde"] = kunde_for_dato(data, t["Dato"])
        t["Udligning"] = FIRMA if a.firmabetalt else ""
        kunder.add(t["Kunde"])
        data["ture"].append(t)
    write_md(a.md, data)
    print(f"TILFØJET: {a.gmail_id} {p['dato']} {len(p['ture'])} ture {fmt(p['total'])} kr. "
          f"kunde: {', '.join(sorted(kunder))}" + (" (firmabetalt)" if a.firmabetalt else ""))


def cmd_manual(a):
    data = read_md(a.md)
    if a.gmail_id and any(f["Gmail-ID"] == a.gmail_id for f in data["fakturaer"]):
        print(f"SPRUNGET OVER: {a.gmail_id} findes allerede")
        return
    kunde = find_kunde(data, a.kunde) if a.kunde else kunde_for_dato(data, a.dato)
    ref = a.ref or "manuel"
    data["ture"].append({"Dato": a.dato, "Kunde": kunde, "Afgang": a.afgang or "",
                         "Fra": clean_st(a.fra), "Ankomst": a.ankomst or "",
                         "Til": clean_st(a.til), "Beløb": dkk(a.beloeb),
                         "Reference": ref, "Udligning": FIRMA if a.firmabetalt else ""})
    if a.gmail_id:
        data["fakturaer"].append({"Gmail-ID": a.gmail_id, "Rejsedato": a.dato,
                                  "Reference": ref, "Beløb": dkk(a.beloeb),
                                  "Overført til Numina": a.overfort or ""})
    write_md(a.md, data)
    print(f"TILFØJET manuel tur ({kunde})" + (" (firmabetalt)" if a.firmabetalt else ""))


def cmd_kundedag(a):
    data = read_md(a.md)
    kunde = find_kunde(data, a.kunde)
    prim = primaer(data)
    for d in [x.strip() for x in a.dato.split(",") if x.strip()]:
        iso(d)
        data["kundedage"] = [k for k in data["kundedage"] if k["Dato"] != d]
        if kunde != prim:
            data["kundedage"].append({"Dato": d, "Kunde": kunde})
        rettet = 0
        for t in data["ture"]:
            if t["Dato"] == d and t["Kunde"] != kunde:
                if t["Udligning"] and t["Udligning"] != FIRMA:
                    print(f"ADVARSEL: tur {d} {t['Afgang']} er udlignet i {t['Udligning']} "
                          f"som {t['Kunde']} og ændres ikke")
                    continue
                t["Kunde"] = kunde
                rettet += 1
        print(f"{d}: {kunde} ({rettet} ture rettet)")
    write_md(a.md, data)


def cmd_kunde(a):
    data = read_md(a.md)
    k = next((k for k in data["kunder"] if k["Kunde"].lower() == a.navn.lower()), None)
    if k is None:
        k = {"Kunde": a.navn, "Type": a.type or "sekundær", "Tidligere dage": 0}
        data["kunder"].append(k)
    if a.type:
        if a.type.lower().startswith("prim"):
            for o in data["kunder"]:
                if o is not k and o["Type"].lower().startswith("prim"):
                    o["Type"] = "sekundær"
        k["Type"] = a.type
    if a.tidligere_dage is not None:
        k["Tidligere dage"] = a.tidligere_dage
    if not any(t["Kunde"] for t in data["ture"]) and k["Type"].lower().startswith("prim"):
        for t in data["ture"]:
            t["Kunde"] = k["Kunde"]
    write_md(a.md, data)
    print(f"KUNDE: {k}")


def cmd_status(a):
    data = read_md(a.md)
    for t in data["ture"]:
        if not t["Kunde"]:
            t["Kunde"] = kunde_for_dato(data, t["Dato"])
    write_md(a.md, data)
    paa = a.dato or dt.date.today().isoformat()
    print(f"Status pr. {paa}")
    for k in data["kunder"]:
        s = kunde_stats(data, k["Kunde"], paa)
        print(f"- {k['Kunde']} ({k['Type']}): {s['ture']} ture på {s['dage']} dage, "
              f"{fmt(s['sum'])} kr. | ikke udlignet: {s['aabne_ture']} ture, "
              f"{s['aabne_dage']} dage, {fmt(s['aabne_sum'])} kr. | {tael_linje(s)}")
    print("Kundedage: " + (", ".join(f"{k['Dato']}={k['Kunde']}" for k in data["kundedage"])
                            or "ingen"))
    print("Senest overført til Numina: " + data["meta"].get("Senest overført til Numina", "?"))
    print("Gmail-ID'er allerede registreret: " + ",".join(f["Gmail-ID"] for f in data["fakturaer"]))


def cmd_udlign(a):
    data = read_md(a.md)
    kunde = find_kunde(data, a.kunde)
    ture = vaelg(data, kunde, a.fra, a.til)
    if not ture:
        print(f"INGEN ikke-udlignede ture for {kunde} i perioden")
        sys.exit(2)
    nr = naeste_nr(data, a.til)
    if a.nr_offset:
        nr = f"{nr[:-2]}{int(nr[-2:]) + a.nr_offset:02d}"
    dage, total, dagnr, over = lav_pdf(data, kunde, ture, nr, a.fra, a.til, a.pdf_out)
    print(f"NR={nr}")
    print(f"KUNDE={kunde}")
    print(f"PERIODE={a.fra or ture[0]['Dato']}..{a.til}")
    print(f"TURE={len(ture)} DAGE={dage} BELØB={fmt(total)}")
    print(f"60-DAGE: dag {min(dagnr.values())}–{max(dagnr.values())} af {GRAENSE}"
          + (f" | OVER 60: {', '.join(over)}" if over else ""))


def cmd_bekraeft(a):
    data = read_md(a.md)
    kunde = find_kunde(data, a.kunde)
    if any(u["Nr"] == a.nr for u in data["udligninger"]):
        sys.exit(f"FEJL: {a.nr} er allerede registreret")
    ture = vaelg(data, kunde, a.fra, a.til)
    if not ture:
        print("INGEN ture at markere")
        sys.exit(2)
    for t in ture:
        t["Udligning"] = a.nr
    total = sum((t["Beløb"] for t in ture), Decimal(0))
    data["udligninger"].append({
        "Nr": a.nr, "Kunde": kunde, "Dato": dt.date.today().isoformat(),
        "Periode": f"{a.fra or ture[0]['Dato']}..{a.til}",
        "Dage": str(len({t['Dato'] for t in ture})), "Ture": str(len(ture)),
        "Beløb": total, "Sendt til Numina": a.sendt or ""})
    write_md(a.md, data)
    print(f"UDLIGNET {a.nr} ({kunde}): {len(ture)} ture, {fmt(total)} kr.")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("--md", required=True)
    p.add_argument("--navn", required=True); p.add_argument("--numina", required=True)
    p.add_argument("--kunde"); p.set_defaults(f=cmd_init)
    p = sub.add_parser("add"); p.add_argument("--md", required=True)
    p.add_argument("--pdf", required=True); p.add_argument("--gmail-id", required=True)
    p.add_argument("--overfort")
    p.add_argument("--firmabetalt", action="store_true"); p.set_defaults(f=cmd_add)
    p = sub.add_parser("manual"); p.add_argument("--md", required=True)
    for k in ("dato", "fra", "til", "beloeb"):
        p.add_argument(f"--{k}", required=True)
    for k in ("kunde", "afgang", "ankomst", "ref", "gmail-id", "overfort"):
        p.add_argument(f"--{k}")
    p.add_argument("--firmabetalt", action="store_true")
    p.set_defaults(f=cmd_manual)
    p = sub.add_parser("kundedag"); p.add_argument("--md", required=True)
    p.add_argument("--kunde", required=True); p.add_argument("--dato", required=True)
    p.set_defaults(f=cmd_kundedag)
    p = sub.add_parser("kunde"); p.add_argument("--md", required=True)
    p.add_argument("--navn", required=True); p.add_argument("--type")
    p.add_argument("--tidligere-dage", type=int); p.set_defaults(f=cmd_kunde)
    p = sub.add_parser("status"); p.add_argument("--md", required=True)
    p.add_argument("--dato"); p.set_defaults(f=cmd_status)
    p = sub.add_parser("udlign"); p.add_argument("--md", required=True)
    p.add_argument("--kunde", required=True)
    p.add_argument("--til", required=True); p.add_argument("--fra")
    p.add_argument("--nr-offset", type=int, default=0,
                   help="Brug næste nummer + N (når flere kunder udlignes samtidig)")
    p.add_argument("--pdf-out", required=True); p.set_defaults(f=cmd_udlign)
    p = sub.add_parser("bekraeft"); p.add_argument("--md", required=True)
    p.add_argument("--kunde", required=True)
    p.add_argument("--til", required=True); p.add_argument("--fra")
    p.add_argument("--nr", required=True); p.add_argument("--sendt")
    p.set_defaults(f=cmd_bekraeft)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
