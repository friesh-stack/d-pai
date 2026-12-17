#!/usr/bin/env python3
"""Baut aus china.json und news.json feste HTML-Seiten (china/, nachrichten/, videos/), den Feed, die Sitemap und den China-Teil der Startseite.
Fester Text steht im Quelltext, damit Google und KI-Suchen ihn ohne JavaScript lesen. Nur Standardbibliothek."""
import glob, html, json, os, re, sys, urllib.request
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOM = open(os.path.join(B, "CNAME")).read().strip()
S = f"https://{DOM}/"
LANG = {"d-pai.de": "de", "at-pai.at": "de-AT", "usa-pai.com": "en-US", "uk-pai.com": "en-GB", "dk-pai.dk": "da", "it-pai.com": "it", "no-pai.com": "nb", "se-pai.com": "sv"}[DOM]
DE = LANG[:2] == "de"
EN = not DE      # alle nicht deutschen Seiten: Pfade und Vorlagen wie auf Englisch
UK = DOM == "uk-pai.com"
ROB, NEWS = ("robots", "news") if EN else ("roboter", "nachrichten")
LOGO = f"<span>{DOM.split('-')[0]}-</span>pai<span>.{DOM.split('.')[1]}</span>"
_t = os.path.join(B, "scripts/texte.json")      # Uebersetzungen der Oberflaeche
TX = json.load(open(_t, encoding="utf-8")) if os.path.exists(_t) else {}
w = lambda de, en: TX.get(en, en) if EN else de
E = lambda x: html.escape(str(x), quote=True)
MON = w("Januar Februar März April Mai Juni Juli August September Oktober November Dezember", "January February March April May June July August September October November December").split()
TAG = w("Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag", "Monday Tuesday Wednesday Thursday Friday Saturday Sunday").split()
KAL = {"da": ("januar februar marts april maj juni juli august september oktober november december", "Mandag Tirsdag Onsdag Torsdag Fredag Lørdag Søndag", "."), "it": ("gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre", "Lunedì Martedì Mercoledì Giovedì Venerdì Sabato Domenica", ""),
       "nb": ("januar februar mars april mai juni juli august september oktober november desember", "Mandag Tirsdag Onsdag Torsdag Fredag Lørdag Søndag", "."), "sv": ("januari februari mars april maj juni juli augusti september oktober november december", "Måndag Tisdag Onsdag Torsdag Fredag Lördag Söndag", "")}
if LANG in KAL:
    MON, TAG = KAL[LANG][0].split(), KAL[LANG][1].split()
if LANG == "de-AT":
    MON[0] = "Jänner"
from zoneinfo import ZoneInfo
CET = ZoneInfo({"en-GB": "Europe/London", "en-US": "America/New_York"}.get(LANG, "Europe/Berlin"))
KANAELE = [("Unitree", "UUsMbp4V8oxzHCMdOUP-3oWw", w("Humanoide und Roboterhunde aus Hangzhou", "Humanoids and robot dogs from Hangzhou"), "p_g1"), ("AGIBOT", "UUuKcqTxz_fe1PbrsIAQXr5A", w("Humanoide aus Shanghai", "Humanoids from Shanghai"), "halle"), ("UBTECH", "UUdYzpvcdKkvlfTc-Abe6cJQ", w("Fabrik- und Begleitroboter aus Shenzhen", "Factory and companion robots from Shenzhen"), "apollo"),
           ("Boston Dynamics", "UU7vVhkEfw4nOGp8TyDk7RcQ", w("Atlas und Spot aus den USA", "Atlas and Spot from the US"), "spot"), ("Figure", "UUYlq-KmwPjc1DtsGmthFqSQ", w("Humanoide aus Kalifornien", "Humanoids from California"), ("start" if DOM == "d-pai.de" else "bahnhof")), ("1X", "UUoHslVexR2q57wUoCRfdUsg", w("NEO, der Roboter für zu Hause", "NEO, the robot for the home"), "kueche"), ("NEURA Robotics", "UUouT2GDMApsGo-NdKtlW9yQ", w("Roboter aus Metzingen", "Robots from Germany"), "autowerk")]
lade = lambda f: (json.load(open(os.path.join(B, f), encoding="utf-8")) if os.path.exists(os.path.join(B, f)) else {"aktualisiert": datetime.now(timezone.utc).isoformat(), "meldungen": []})
zeit = lambda s: datetime.fromisoformat(s).astimezone(CET)
datum = lambda d: f"{d.day}{KAL[LANG][2]} {MON[d.month - 1]} {d.year}" if LANG in KAL else f"{d.day} {MON[d.month - 1]} {d.year}" if UK else f"{MON[d.month - 1]} {d.day}, {d.year}" if EN else f"{d.day}. {MON[d.month - 1]} {d.year}"
tag = lambda d: f"{TAG[d.weekday()]} {d.day}{KAL[LANG][2]} {MON[d.month - 1]}" if LANG in KAL else f"{TAG[d.weekday()]} {d.day} {MON[d.month - 1]}" if UK else f"{TAG[d.weekday()]}, {MON[d.month - 1]} {d.day}" if EN else f"{TAG[d.weekday()]}, {d.day}. {MON[d.month - 1]}"
vorlage = open(os.path.join(B, f"{ROB}/index.html"), encoding="utf-8").read()
GRUND = re.search(r"<style>.*?</style>", vorlage, re.S)[0]
FUSS = re.search(r"<footer.*?</footer>", vorlage, re.S)[0]
CSS = """<style>.m{display:grid;grid-template-columns:minmax(0,320px) minmax(0,1fr);gap:8px 26px;padding:26px 0;border-top:1px solid var(--line);scroll-margin-top:70px}main article.m{max-width:1060px;margin:0;padding:26px 0}.m figure{margin:0;position:relative;align-self:start}.m img{width:100%;aspect-ratio:16/10;object-fit:cover;object-position:50% 20%;border-radius:14px}.m figcaption,.vd small{position:absolute;right:8px;bottom:8px;background:#0b1220c9;color:#fff;font-size:12px;padding:2px 8px;border-radius:8px}.m h3{font-size:24px;margin:2px 0 8px}.m p{margin:0 0 10px;max-width:68ch}.m .art{color:var(--link);font-weight:600;font-size:14px}.k .m{grid-template-columns:minmax(0,1fr)}@media(max-width:700px){.m{grid-template-columns:minmax(0,1fr)}}
.vg{display:grid;gap:22px;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr))}.vd h3{margin:10px 0 2px}.vd p{font-size:15px;margin:0}.vd button{all:unset;box-sizing:border-box;cursor:pointer;display:block;position:relative;width:100%;aspect-ratio:16/9;border-radius:14px;overflow:hidden;background:#0b1220}.vd button:focus-visible{outline:3px solid var(--acc);outline-offset:2px}.vd button img{width:100%;height:100%;object-fit:cover;object-position:50% 20%;opacity:.72}.vd button span{position:absolute;inset:0;margin:auto;width:max-content;height:48px;display:flex;align-items:center;background:#1f5eff;color:#fff;font-weight:600;font-size:15px;padding:0 18px;border-radius:14px}.vd iframe{width:100%;aspect-ratio:16/9;border:0;border-radius:14px;display:block}</style>"""
VJS = """<script>document.querySelectorAll('.vd button').forEach(b=>b.onclick=()=>{const f=document.createElement('iframe');f.src='https://www.youtube-nocookie.com/embed/videoseries?list='+b.dataset.l;f.title=b.dataset.t;f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';b.replaceWith(f);f.focus()})</script>"""


def videos(K):
    return '<div class="vg">' + "".join(f'<div class="vd"><button type="button" data-l="{l}" data-t="{w("Neueste Videos von", "Latest videos from")} {E(n)}"><img src="../bilder/{b}.jpg" alt="" loading="lazy"><span>{w("Neueste Videos laden", "Load latest videos")}</span><small>{w("Symbolbild", "Illustration")}</small></button><h3>{E(n)}</h3><p class="mut">{E(t)}</p></div>' for n, l, t, b in K) + '</div><p class="sm mut" style="margin-top:14px">' + w("Die Videos kommen von den Kanälen der Hersteller. Erst beim Antippen wird YouTube geladen und erfährt Ihre IP-Adresse.", "The videos come from the makers’ own channels. YouTube loads only when you tap, and then receives your IP address.") + '</p>'


def seite(pfad, titel, desc, h1, lead, body, stand, bild, liste=()):
    u = S + pfad
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": titel, "description": desc, "url": u, "inLanguage": LANG, "dateModified": stand.isoformat(), "publisher": {"@type": "Organization", "name": DOM, "url": S},
          "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": t, "url": l} for i, (t, l) in enumerate(liste)]}}
    os.makedirs(os.path.join(B, pfad), exist_ok=True)
    nav = f'<a href="../china/">{w("China", "China")}</a><a href="../{NEWS}/">{w("News", "News")}</a><a href="../videos/">{w("Videos", "Videos")}</a><a href="../{ROB}/">{w("Porträts", "Robots")}</a>'
    al = "".join(f'<link rel="alternate" hreflang="{h}" href="{u0}">' for h, u0 in [(l, f"https://{d}/{pfad}") for l, d in (("de", "d-pai.de"), ("de-AT", "at-pai.at"), ("en-US", "usa-pai.com"), ("en-GB", "uk-pai.com"), ("da", "dk-pai.dk"), ("it", "it-pai.com"), ("nb", "no-pai.com"), ("sv", "se-pai.com"), ("x-default", "usa-pai.com"))]) if pfad in ("china/", "videos/") else ""
    open(os.path.join(B, pfad, "index.html"), "w", encoding="utf-8").write(f'<!DOCTYPE html><html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(titel)}</title><meta name="description" content="{E(desc)}"><meta name="robots" content="max-image-preview:large"><link rel="canonical" href="{u}">{al}<link rel="alternate" type="application/rss+xml" title="{DOM}" href="{S}feed.xml"><meta property="og:title" content="{E(titel)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{S}bilder/{bild}.jpg"><meta property="og:url" content="{u}"><link rel="stylesheet" href="../fonts/fonts.css">{GRUND}{CSS}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script></head><body><header class="top"><nav><a class="logo" href="../">{LOGO}</a>{nav}</nav></header><main><div class="kopf"><div><div><p class="pf mut">{w("Zuletzt geprüft am", "Last updated")} {datum(stand)}{w(f", {stand:%H:%M} Uhr", "")}</p><h1>{h1}</h1><p class="l">{lead}</p></div></div></div><div class="breit">{body}</div></main>{FUSS}{VJS if "data-l=" in body else ""}</body></html>')


def anker(m):
    return "m" + format(abs(int.from_bytes(m["link"].encode(), "big")) % 16 ** 8, "x")


def gruppen(M, f):
    out, alt = "", None
    for m in M:
        d = zeit(m["datum"])
        if d.date() != alt:
            alt = d.date()
            out += f'<h2>{tag(d)}</h2>'
        out += f(m)
    return out


def main():
    C, W = lade("china.json"), lade("news.json")
    cm = C["meldungen"]
    if DOM != "d-pai.de":
        for m in cm:
            m["bild"] = {"start": "bahnhof"}.get(m["bild"], m["bild"])
    # Nie dasselbe Bild in vier Meldungen hintereinander
    POOL = {"Humanoide": ["p_h2", "start", "p_t1", "halle", "vorstadt", "p_g1"], "Roboterhunde": ["hund", "spot", "p_go2"], "Industrie": ["autowerk", "apollo", "labor", "halle"], "KI und Chips": ["netz", "rechenzentrum", "labor", "werkbank", "flur", "greifer"], "Regeln": ["halle", "schule", "start", "p_t1", "regal"], "Selbstfahrend": ["robotaxi", "lkw"]}
    ART = {"Humanoide": "Humanoids", "Roboterhunde": "Robot dogs", "Industrie": "Industry", "KI und Chips": "AI and chips", "Regeln": "Rules", "Selbstfahrend": "Self-driving"}
    if DOM != "d-pai.de":
        POOL = {k: ["bahnhof" if b == "start" else b for b in v] for k, v in POOL.items()}
    z = []
    for m in cm:
        if m["bild"] in z[-4:]:
            m["bild"] = next((b for b in POOL.get(m["art"], []) + ["labor", "schule", "werkbank", "p_t1", "flur"] if b not in z[-4:]), m["bild"])
        z.append(m["bild"])
    link = lambda m: f'<p class="sm mut">{w("Quelle", "Source")}: <a href="{E(m["link"])}" target="_blank" rel="noopener">{E(m["quelle"])}</a></p>'
    if cm:
        karte = lambda m: f'<article class="m" id="{anker(m)}"><figure><img src="../bilder/{m["bild"]}.jpg" alt="" loading="lazy"><figcaption>{w("Symbolbild", "Illustration")}</figcaption></figure><div><span class="art">{E(w(m["art"], ART.get(m["art"], m["art"])))}</span><h3>{E(m["titel"])}</h3><p>{E(m["text"])}</p>{link(m)}</div></article>'
        seite("china/", w("Roboter aus China: Nachrichten auf Deutsch, jeden Tag neu", "Robots from China: news in English, every day"), w("Neue Humanoide, Roboterhunde und fahrerlose Autos aus China. Täglich aus chinesischen Quellen ausgewählt und auf Deutsch zusammengefasst.", "New humanoids, robot dogs and driverless cars from China. Selected daily from Chinese sources and summed up in English."),
              w("Roboter aus China", "Robots from China"), w("Was in Shenzhen, Hangzhou und Shanghai gerade passiert. Jeden Morgen aus chinesischen Quellen ausgewählt und auf Deutsch zusammengefasst.", "What is happening in Shenzhen, Hangzhou and Shanghai. Selected every day from Chinese sources and summed up in English."),
              gruppen(cm, karte) + w('<h2>Direkt von den Herstellern</h2>', '<h2>Straight from the makers</h2>') + videos(KANAELE[:3]) + '<p class="sm mut" style="margin-top:34px">' + w('Auswahl und Zusammenfassung mit KI. Maßgeblich ist immer die verlinkte Quelle. Fehler entdeckt? Schreiben Sie uns über den <a href="../rechtliches.html#kontakt">Kontakt</a>.', 'Selected and summed up with AI. The linked source is what counts. Found a mistake? <a href="../legal.html#contact">Tell us</a>.') + '</p>', zeit(C["aktualisiert"]), cm[0]["bild"], [(m["titel"], S + "china/#" + anker(m)) for m in cm[:20]])
    nm = [m for m in W["meldungen"] if m.get("text") and re.match("https?:", m["link"])]
    if nm:
        karte = lambda m: f'<article class="m" id="{anker(m)}"><div><span class="art">{E(m["thema"])}</span><h3>{E(m["titel"])}</h3><p>{E(m["text"])}</p>{link(m)}</div></article>'
        seite(NEWS + "/", w("Nachrichten zu Robotern, KI und Robotaxis", "News on robots, AI and robotaxis"), w("Roboter, selbstfahrende Autos, Chips und Rechenzentren: die Meldungen der letzten Tage, kurz zusammengefasst und mit Quelle.", "Robots, self-driving cars, chips and computing: the stories of the past few days, summed up with their source."),
              w("Nachrichten", "News"), w("Roboter, selbstfahrende Autos, Chips und Rechenzentren. Kurz zusammengefasst, immer mit Link zum Original.", "Robots, self-driving cars, chips and computing. Briefly summed up, always with a link to the original."), '<p style="margin-top:24px"><a class="btn" href="../china/">' + w('Nur China lesen', 'Read China only') + '</a></p><div class="k">' + gruppen(nm, karte) + '</div><p class="sm mut">' + w('Zusammenfassungen mit KI erstellt. Maßgeblich ist die verlinkte Quelle.', 'Summaries made with AI. The linked source is what counts.') + '</p>', zeit(W["aktualisiert"]), "autowerk", [(m["titel"], S + NEWS + "/#" + anker(m)) for m in nm[:20]])
    seite("videos/", w("Robotervideos der Hersteller: Unitree, AGIBOT, Figure, NEURA", "Robot videos from the makers: Unitree, AGIBOT, Figure, NEURA"), w("Die neuesten Videos von Unitree, AGIBOT, UBTECH, Boston Dynamics, Figure, 1X und NEURA an einem Ort.", "The latest videos from Unitree, AGIBOT, UBTECH, Boston Dynamics, Figure, 1X and NEURA in one place."), w("Roboter in Bewegung", "Robots in motion"), w("Die neuesten Videos direkt von den Herstellern. Werbefilme zeigen meist die beste Aufnahme, nicht den Alltag.", "The latest videos straight from the makers. Promotional films usually show the best take, not everyday use."),
          '<div style="padding-top:28px">' + videos(KANAELE) + '</div>', datetime.now(CET), "spot")
    # Startseite: feste China-Karten
    p = os.path.join(B, "index.html")
    x = open(p, encoding="utf-8").read()
    if cm:
        k = "".join(f'<a href="china/#{anker(m)}"><img src="bilder/{m["bild"]}.jpg" alt="" loading="lazy"><div><h3>{E(m["titel"])}</h3><span>{tag(zeit(m["datum"]))}</span></div></a>' for m in cm[:6])
        neu = f'<!--CHINA--><section id="china"><h2>{w("Neu aus China", "New from China")}</h2><p class="lead">{w("Aus chinesischen Quellen, auf Deutsch zusammengefasst. Die Bilder sind Symbolbilder.", "From Chinese sources, summed up in English. The pictures are illustrations.")}</p><div class="mosa">{k}</div><a class="btn mehr" href="china/">{w("Alle China-Meldungen", "All China stories")}</a> <a class="btn mehr" href="videos/">{w("Videos der Hersteller", "Videos from the makers")}</a></section><!--/CHINA-->\n'
        x = re.sub(r"<!--CHINA-->.*?<!--/CHINA-->\n", "", x, flags=re.S)
        m = '<section class="gelb" id="aktuell">'
        assert x.count(m) == 1
        x = x.replace(m, neu + m)
        open(p, "w", encoding="utf-8").write(x)
    # Feed
    alle = sorted([(m, "china/") for m in cm[:30]] + [(m, NEWS + "/") for m in nm[:30]], key=lambda z: z[0]["datum"], reverse=True)[:40]
    open(os.path.join(B, "feed.xml"), "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{DOM}: {w("Roboter und Physical AI", "Robots and physical AI")}</title><link>{S}</link><description>{w("Täglich neue Meldungen aus China, den USA und Europa", "Daily stories from China, the US and Europe")}</description><language>{LANG}</language>' + "".join(f'<item><title>{E(m["titel"])}</title><link>{S}{q}#{anker(m)}</link><guid>{S}{q}#{anker(m)}</guid><pubDate>{format_datetime(datetime.fromisoformat(m["datum"]))}</pubDate><description>{E(m["text"])}</description></item>' for m, q in alle) + "</channel></rss>\n")
    # Sitemap
    heute = f"{datetime.now(CET):%Y-%m-%d}"
    U = [("", heute), ("china/", heute), (NEWS + "/", heute), ("videos/", None), (w("zukunft.html", "future.html"), None), (ROB + "/", None)]
    for ordner in (ROB, "industrie", "industry"):
        for f in sorted(glob.glob(os.path.join(B, ordner, "*.html"))):
            d = re.search(r'"dateModified": "([\d-]+)"', open(f, encoding="utf-8").read())
            n = "" if f.endswith("index.html") else os.path.basename(f)
            if n or ordner != ROB:
                U.append((ordner + "/" + n, d and d[1]))
    open(os.path.join(B, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{S}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>" for u, d in U) + "</urlset>\n")
    print("gebaut: china", len(cm), "nachrichten", len(nm))


def melden():
    """IndexNow: sagt Bing und Partnern, welche Seiten sich geaendert haben."""
    k = os.path.basename(glob.glob(os.path.join(B, "indexnow-*.txt"))[0])
    d = json.dumps({"host": DOM, "key": open(os.path.join(B, k)).read().strip(), "keyLocation": S + k, "urlList": re.findall(r"<loc>(.*?)</loc>", open(os.path.join(B, "sitemap.xml")).read())}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.indexnow.org/indexnow", data=d, headers={"Content-Type": "application/json; charset=utf-8"}), timeout=30) as r:
            print("IndexNow", r.status)
    except Exception as ex:
        print("IndexNow", ex)


if __name__ == "__main__":
    if "melden" in sys.argv:
        melden()
    else:
        main()
        import nachbau
        nachbau.main()
