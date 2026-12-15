#!/usr/bin/env python3
"""Sammelt taeglich Ueberschrift, Quelle, Datum und Link je Thema und schreibt news.json. Nur Standardbibliothek."""
import json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def parse(xml, thema, grenze):
    out = []
    for e in ET.fromstring(xml).iter("item"):
        t, l, q, d = ((e.findtext(k) or "").strip() for k in ("title", "link", "source", "pubDate"))
        if q and t.endswith(" - " + q):
            t = t[:-len(q) - 3]
        try:
            d = parsedate_to_datetime(d)
        except (TypeError, ValueError):
            continue
        if t and l.startswith("http") and d >= grenze:
            out.append({"titel": re.sub(r"\s+", " ", t)[:220], "quelle": q[:80], "link": l, "datum": d.isoformat(), "thema": thema})
    return sorted(out, key=lambda m: m["datum"], reverse=True)

def main():
    c = json.load(open(os.path.join(B, "quellen.json"), encoding="utf-8"))
    jetzt = datetime.now(timezone.utc); grenze = jetzt - timedelta(days=c["max_alter_tage"]); alle, gesehen = [], set()
    for t in c["themen"]:
        q = urllib.parse.quote(f'{t["suche"]} when:{c["max_alter_tage"]}d'); land = t.get("land", "DE")
        u = f"https://news.google.com/rss/search?q={q}&hl=de&gl={land}&ceid={land}:de"
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "d-pai-news/1.0"}), timeout=25) as r:
                funde = parse(r.read(), t["thema"], grenze)
        except Exception as ex:
            print("!", t["thema"], ex, file=sys.stderr); continue
        n = 0
        for m in funde:
            k = re.sub(r"\W+", "", m["titel"].lower())[:80]
            if k in gesehen or n >= c["max_pro_thema"]:
                continue
            gesehen.add(k); alle.append(m); n += 1
        print(t["thema"], n)
    if not alle:
        return print("Nichts gefunden, news.json bleibt unveraendert.")
    alle.sort(key=lambda m: m["datum"], reverse=True)
    json.dump({"aktualisiert": jetzt.isoformat(), "meldungen": alle}, open(os.path.join(B, "news.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
