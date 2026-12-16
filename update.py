"""Holt die Gaspreise von Trading Hub Europe (THE) und schreibt data.json.

Quelle: https://api.tradinghub.eu/api/dataexport/xmlexport/ (frei, ohne Anmeldung)
Läuft automatisch über GitHub Actions; lokal: python update.py
"""
import json
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

BASE = "https://api.tradinghub.eu/api/dataexport/xmlexport/"
UA = "Gaspreis-WebApp/1.0 (+https://github.com)"
OUT = Path(__file__).with_name("data.json")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/xml"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8")


def num(text):
    if text is None or text.strip() == "":
        return None
    v = float(text)
    return v


def parse_final(xml_text):
    """Finale Tageswerte: [gastag, indexpreis, pos. AE-Preis, neg. AE-Preis]."""
    root = ET.fromstring(xml_text)
    rows = []
    for n in root:
        g = n.findtext("Gasday")
        if not g:
            continue
        rows.append([
            g[:10],
            num(n.findtext("VTPDailyAveragePrice")),
            num(n.findtext("PositiveEnergyImbalancePrice")),
            num(n.findtext("NegativeEnergyImbalancePrice")),
        ])
    return rows


def parse_prelim(xml_text):
    """Vorläufige Werte für gestern, heute und morgen."""
    root = ET.fromstring(xml_text)
    n = root.find("PreliminaryImbalancePrices")
    if n is None:
        n = root
    out = {}
    for key, tag in (("index", "GasdayIndexPriceEEX"),
                     ("pos", "PositiveDailyImbalancePrice"),
                     ("neg", "NegativeDailyImbalancePrice")):
        part = {}
        for when in ("Yesterday", "Today", "Tomorrow"):
            v = num(n.findtext(tag + when))
            d = n.findtext(tag + when + "Date") or ""
            if v is None or v == -1 or d.startswith("1900"):
                continue
            day = date.fromisoformat(d[:10])
            # "Gestern" wird am Morgen nach dem Gastag (05:00) gemeldet
            if when == "Yesterday":
                day -= timedelta(days=1)
            part[when.lower()] = {"gasday": day.isoformat(), "value": v, "stamp": d}
        out[key] = part
    return out


def merge(old_rows, new_rows):
    by_day = {r[0]: r for r in old_rows}
    for r in new_rows:
        by_day[r[0]] = r
    return [by_day[k] for k in sorted(by_day)]


def main():
    old = {}
    if OUT.exists():
        try:
            old = json.loads(OUT.read_text("utf-8"))
        except ValueError:
            old = {}
    history = old.get("history", [])
    prelim = old.get("prelim", {})
    ok = True
    prelim_ok = False

    end = date.today()
    start = end - timedelta(days=400 if not history else 30)
    try:
        rows = parse_final(get(f"{BASE}PricesEnergyImbalance?startDate={start}&endDate={end}"))
        history = merge(history, rows)
    except Exception as e:  # Netz- oder Formatfehler: alte Daten behalten
        print("Warnung: finale Preise nicht geladen:", e, file=sys.stderr)
        ok = False
    try:
        prelim = parse_prelim(get(BASE + "PricesEnergyImbalancePreliminary"))
        prelim_ok = True
    except Exception as e:
        print("Warnung: vorläufige Preise nicht geladen:", e, file=sys.stderr)
        ok = False

    changed = prelim != old.get("prelim") or history != old.get("history")
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")

    # Tagesverlauf: bei jedem erfolgreichen Abruf eine Momentaufnahme, die letzten 4 Tage behalten
    intraday = old.get("intraday", [])
    if prelim_ok and prelim.get("index", {}).get("today"):
        pick = lambda k, w: (prelim.get(k, {}).get(w) or {}).get("value")
        intraday.append({
            "t": now,
            "gasday": prelim["index"]["today"]["gasday"],
            "index": pick("index", "today"),
            "tomorrow": pick("index", "tomorrow"),
            "pos": pick("pos", "today"),
            "neg": pick("neg", "today"),
        })
    cutoff = (datetime.now(timezone.utc) - timedelta(days=4)).isoformat(timespec="seconds")
    intraday = [s for s in intraday if s["t"] >= cutoff]
    data = {
        # nur bei neuen Werten ändern, damit nicht jeder Lauf einen Commit erzeugt
        "updated": now if (ok and changed) or not old.get("updated") else old["updated"],
        "unit": "EUR/MWh",
        "source": "Trading Hub Europe GmbH",
        "prelim": prelim,
        "history": history,
        "intraday": intraday,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(f"data.json: {len(history)} Tage, letzter {history[-1][0] if history else '-'}")


if __name__ == "__main__":
    main()
