#!/usr/bin/env python3
"""Cooper & Hunter static site generator. No framework, GitHub Pages ready.
Reads data/products.json, writes site/. Run: python3 build.py"""
import json, re, html, unicodedata, shutil
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).parent
SITE = ROOT / "site"
DATA = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
PRODUCTS = DATA["products"]

CATS = {
 "klimatyzatory-pokojowe": ("Klimatyzatory pokojowe", "Ścienne i konsolowe klimatyzatory split do mieszkań i domów."),
 "free-match": ("Free-Match (multi split)", "Jedna jednostka zewnętrzna i kilka jednostek wewnętrznych w różnych pomieszczeniach."),
 "komercyjne": ("Klimatyzatory komercyjne", "Kasetonowe, kanałowe i przypodłogowo-podsufitowe rozwiązania do obiektów komercyjnych."),
 "pompy-ciepla": ("Pompy ciepła", "Pompy ciepła do ogrzewania i przygotowania ciepłej wody."),
 "hrv": ("Centrale wentylacyjne HRV", "Wentylacja mechaniczna z odzyskiem ciepła."),
 "rekuperatory-scienne": ("Rekuperatory ścienne", "Decentralne rekuperatory montowane w ścianie."),
 "oczyszczacze": ("Oczyszczacze powietrza", "Oczyszczanie powietrza w pomieszczeniach."),
 "klimakonwektory": ("Klimakonwektory", "Klimakonwektory ścienne, kasetonowe, kanałowe i przypodłogowe."),
 "sterowanie": ("Sterowanie", "Piloty, sterowniki i moduły komunikacyjne."),
}
SOLUTIONS = [
 ("dla-domu","Dla domu","Klimatyzacja i ogrzewanie dla domu jednorodzinnego — od pojedynczego splita po system multi."),
 ("dla-mieszkania","Dla mieszkania","Ciche jednostki ścienne i konsolowe do salonu i sypialni."),
 ("dla-hotelu","Dla hotelu","Rozwiązania do pokoi hotelowych i części wspólnych, z centralnym sterowaniem."),
 ("dla-lokalu","Dla lokalu usługowego","Sklepy, restauracje i biura — wydajność i niezawodność przez cały rok."),
 ("dla-duzych-obiektow","Dla dużych obiektów","Systemy komercyjne i wentylacja z odzyskiem ciepła dla większych budynków."),
]

def slug(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii","ignore").decode()
    return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-") or "x"
def e(s): return html.escape(str(s)) if s is not None else ""
def num(v, unit=""):
    if v is None or v == "": return None
    if isinstance(v,(int,float)):
        t = f"{v:,.2f}".replace(","," ").rstrip("0").rstrip(".").replace(".",",")
    else: t = str(v)
    return t + unit
def price(v):
    return f"{v:,.0f}".replace(","," ") + " zł netto" if isinstance(v,(int,float)) else None

# Polish display names for families scraped with Hungarian annotations
FAM_PL = {"(Free-Match beltéri)": "(jednostka wewnętrzna Free-Match)",
          "(kültéri egység)": "(jednostka zewnętrzna)",
          "(víztartály/hidromodul)": "(zasobnik / hydromoduł)"}
for p in PRODUCTS:
    for hu, pl in FAM_PL.items():
        p["family"] = p["family"].replace(hu, pl)

by_cat = defaultdict(list); by_fam = defaultdict(list)
for p in PRODUCTS:
    by_cat[p["category"]].append(p)
    by_fam[(p["category"], p["family"])].append(p)
for v in list(by_cat.values())+list(by_fam.values()):
    v.sort(key=lambda p:(p.get("cooling_kw") or 999, p["model"]))

def fam_url(cat,fam): return f"rodziny/{cat}--{slug(fam)}.html"
def model_url(p): return f"modele/{slug(p['model'])}.html"
def cat_url(c): return f"kategorie/{c}.html"

# ---------- shared chrome ----------
def nav(prefix):
    cols = ""
    for c,(name,_) in CATS.items():
        fams = sorted({f for (cc,f) in by_fam if cc==c})
        links = "".join(f'<li><a href="{prefix}{fam_url(c,f)}">{e(f)}</a></li>' for f in fams)
        cols += f'<div class="mega-col"><a class="mega-head" href="{prefix}{cat_url(c)}">{e(name)}</a><ul>{links}</ul></div>'
    sol = "".join(f'<li><a href="{prefix}rozwiazania/{s}.html">{e(t)}</a></li>' for s,t,_ in SOLUTIONS)
    mob = ""
    for c,(name,_) in CATS.items():
        fams = sorted({f for (cc,f) in by_fam if cc==c})
        links = "".join(f'<li><a href="{prefix}{fam_url(c,f)}">{e(f)}</a></li>' for f in fams)
        mob += (f'<div class="acc"><button class="acc-btn" aria-expanded="false">{e(name)}<span aria-hidden="true">▾</span></button>'
                f'<div class="acc-panel" hidden><ul><li><a href="{prefix}{cat_url(c)}"><strong>Wszystkie: {e(name)}</strong></a></li>{links}</ul></div></div>')
    return f"""
<header class="site-header">
 <div class="wrap header-in">
  <a class="logo" href="{prefix}index.html" aria-label="Cooper and Hunter — strona główna">
    <span class="monogram"><span class="c">C</span><span class="h">H</span></span>
    <span class="logo-text">Cooper <span class="amp">&amp;</span> Hunter<small>COMFORT INNOVATIONS</small></span>
  </a>
  <nav class="main-nav" aria-label="Menu główne">
    <div class="has-drop">
      <button class="nav-btn" aria-expanded="false" aria-haspopup="true">Produkty <span aria-hidden="true">▾</span></button>
      <div class="mega" hidden><div class="mega-grid">{cols}</div></div>
    </div>
    <div class="has-drop">
      <button class="nav-btn" aria-expanded="false" aria-haspopup="true">Rozwiązania <span aria-hidden="true">▾</span></button>
      <div class="drop" hidden><ul>{sol}</ul></div>
    </div>
    <a class="nav-link" href="{prefix}szukaj.html">Szukaj i porównaj</a>
    <a class="nav-cta" href="{prefix}kontakt.html">Kontakt</a>
  </nav>
  <button class="burger" aria-expanded="false" aria-label="Otwórz menu">☰</button>
 </div>
 <div class="mobile-menu" hidden>
   <a class="mob-link" href="{prefix}szukaj.html">Szukaj i porównaj</a>
   <div class="acc"><button class="acc-btn" aria-expanded="false">Rozwiązania<span aria-hidden="true">▾</span></button>
     <div class="acc-panel" hidden><ul>{sol}</ul></div></div>
   {mob}
   <a class="mob-link" href="{prefix}kontakt.html">Kontakt</a>
 </div>
</header>"""

def footer(prefix):
    cats = "".join(f'<li><a href="{prefix}{cat_url(c)}">{e(n)}</a></li>' for c,(n,_) in CATS.items())
    return f"""
<footer class="site-footer"><div class="wrap foot-grid">
 <div><span class="monogram light"><span class="c">C</span><span class="h">H</span></span>
 <p>Cooper &amp; Hunter — klimatyzacja, pompy ciepła i wentylacja z odzyskiem ciepła.</p>
 <p class="muted">Dane techniczne pochodzą z kart katalogowych producenta. Ceny netto z cennika 2026/2027, jeśli podano.</p></div>
 <div><h3>Produkty</h3><ul>{cats}</ul></div>
 <div><h3>Na skróty</h3><ul>
   <li><a href="{prefix}szukaj.html">Szukaj i porównaj modele</a></li>
   <li><a href="{prefix}kontakt.html">Kontakt</a></li>
   <li><a href="{prefix}index.html">Strona główna</a></li></ul></div>
</div><div class="wrap foot-bottom">© Cooper &amp; Hunter Polska — strona katalogowa.</div></footer>"""

def page(prefix, title, desc, body):
    return f"""<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | Cooper &amp; Hunter</title>
<meta name="description" content="{e(desc)}">
<link rel="stylesheet" href="{prefix}assets/style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%23071f3d'/%3E%3Ctext x='8' y='42' font-size='30' font-family='Arial' font-weight='bold' fill='%234da3ff'%3EC%3C/text%3E%3Ctext x='32' y='42' font-size='30' font-family='Arial' font-weight='bold' fill='%23e02330'%3EH%3C/text%3E%3C/svg%3E">
</head><body>{nav(prefix)}<main>{body}</main>{footer(prefix)}
<script src="{prefix}assets/app.js" defer></script></body></html>"""

def illu(cat, label):
    """Neutral own illustration (no copied product photos)."""
    return f"""<svg class="illu" viewBox="0 0 320 180" role="img" aria-label="{e(label)}">
<rect width="320" height="180" fill="#0a2a52"/><circle cx="272" cy="34" r="52" fill="#103a6e"/>
<rect x="46" y="52" width="228" height="58" rx="14" fill="#f4f7fb"/>
<rect x="62" y="88" width="196" height="8" rx="4" fill="#c9d6e6"/>
<rect x="62" y="66" width="70" height="7" rx="3.5" fill="#d9232e"/>
<path d="M86 126 q10 14 0 28 M140 126 q10 14 0 28 M194 126 q10 14 0 28 M240 126 q10 14 0 28" stroke="#7db8f0" stroke-width="5" fill="none" stroke-linecap="round"/>
<text x="46" y="34" font-family="Arial" font-size="15" font-weight="bold" fill="#fff">CH</text></svg>"""

def specs(p):
    rows = [
      ("Model", p["model"]), ("Rodzina", p["family"]),
      ("Wydajność chłodnicza", num(p.get("cooling_kw")," kW")),
      ("Wydajność grzewcza", num(p.get("heating_kw")," kW")),
      ("SEER", num(p.get("seer"))), ("SCOP", num(p.get("scop"))),
      ("EER", num(p.get("eer"))), ("COP", num(p.get("cop"))),
      ("Klasa energetyczna (chłodzenie)", p.get("energy_class_cooling")),
      ("Klasa energetyczna (grzanie)", p.get("energy_class_heating")),
      ("Czynnik chłodniczy", p.get("refrigerant")),
      ("Wi-Fi", "tak" if p.get("wifi") is True else ("nie" if p.get("wifi") is False else None)),
      ("Zakres pracy — chłodzenie", p.get("operating_range_cooling")),
      ("Zakres pracy — grzanie", p.get("operating_range_heating")),
      ("Wymiary jednostki wewnętrznej (mm)", p.get("indoor_dimensions_mm")),
      ("Masa jednostki wewnętrznej", num(p.get("indoor_weight_kg")," kg")),
      ("Wymiary jednostki zewnętrznej (mm)", p.get("outdoor_dimensions_mm")),
      ("Masa jednostki zewnętrznej", num(p.get("outdoor_weight_kg")," kg")),
      ("Poziom hałasu jednostki wewnętrznej dB(A)", p.get("indoor_noise_db")),
      ("Przepływ powietrza", num(p.get("airflow_m3h")," m³/h")),
      ("Cena katalogowa", price(p.get("price_pln_net"))),
    ]
    return [(k,v) for k,v in rows if v not in (None,"")]

def accordion(title, inner, open_=False):
    return (f'<div class="acc card-acc"><button class="acc-btn" aria-expanded="{str(open_).lower()}">'
            f'{e(title)}<span aria-hidden="true">▾</span></button>'
            f'<div class="acc-panel" {"hidden" if not open_ else ""}>{inner}</div></div>')

def spec_table(p):
    rows = "".join(f"<tr><th>{e(k)}</th><td>{e(v)}</td></tr>" for k,v in specs(p))
    return f'<div class="table-scroll"><table class="spec">{rows}</table></div>'

def features(p):
    f = []
    if p.get("wifi") is True: f.append("Sterowanie Wi-Fi")
    if p.get("refrigerant"): f.append(f"Czynnik {p['refrigerant']}")
    if p.get("operating_range_heating"): f.append(f"Grzanie w zakresie {p['operating_range_heating']}")
    if p.get("seer"): f.append(f"SEER {num(p['seer'])}")
    if p.get("energy_class_cooling"): f.append(f"Klasa energetyczna {p['energy_class_cooling']}")
    if not f: return "<p>Szczegóły funkcji znajdziesz w karcie katalogowej poniżej.</p>"
    return "<ul class='ticks'>" + "".join(f"<li>{e(x)}</li>" for x in f) + "</ul>"

def downloads(p):
    if p.get("datasheet_url"):
        return f'<p><a class="btn" href="{e(p["datasheet_url"])}" target="_blank" rel="noopener">Karta katalogowa (PDF)</a></p>'
    return "<p>Karta katalogowa dla tego modelu nie jest jeszcze dostępna online — zapytaj dystrybutora.</p>"

def card(prefix, p):
    bits = []
    if p.get("cooling_kw"): bits.append(f"{num(p['cooling_kw'])} kW")
    if p.get("seer"): bits.append(f"SEER {num(p['seer'])}")
    if p.get("energy_class_cooling"): bits.append(e(p["energy_class_cooling"]))
    pr = price(p.get("price_pln_net"))
    return f"""<article class="card">{illu(p['category'], p['family'])}
 <div class="card-body"><p class="eyebrow">{e(p['family'])}</p>
 <h3><a href="{prefix}{model_url(p)}">{e(p['model'])}</a></h3>
 <p class="meta">{' · '.join(bits) if bits else 'Zobacz dane techniczne'}</p>
 {f'<p class="price">{e(pr)}</p>' if pr else ''}
 <a class="more" href="{prefix}{model_url(p)}">Zobacz więcej →</a></div></article>"""

def write(path, content):
    f = SITE / path; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding="utf-8")

# ---------- pages ----------
def build():
    if SITE.exists():
        for old in SITE.rglob("*.html"): old.unlink()
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE/"data").mkdir(exist_ok=True)
    cleaned = dict(DATA)
    cleaned["products"] = [{k: v for k, v in p.items() if k != "notes"} for p in PRODUCTS]
    (SITE/"data/products.json").write_text(
        json.dumps(cleaned, ensure_ascii=False, indent=1), encoding="utf-8")

    # home
    featured = [p for p in PRODUCTS if p["category"]=="klimatyzatory-pokojowe" and p.get("seer")][:6]
    sol_cards = "".join(
      f'<article class="card">{illu(s,t)}<div class="card-body"><h3>{e(t)}</h3><p>{e(d)}</p>'
      f'<a class="more" href="rozwiazania/{s}.html">Zobacz więcej →</a></div></article>'
      for s,t,d in SOLUTIONS)
    cat_cards = "".join(
      f'<article class="card">{illu(c,n)}<div class="card-body"><h3>{e(n)}</h3><p>{e(d)}</p>'
      f'<p class="meta">{len(by_cat[c])} modeli</p><a class="more" href="{cat_url(c)}">Zobacz więcej →</a></div></article>'
      for c,(n,d) in CATS.items())
    body = f"""
<section class="hero"><div class="wrap hero-in">
 <div><p class="eyebrow light">Cooper &amp; Hunter · Comfort Innovations</p>
 <h1>Klimatyzacja, pompy ciepła i wentylacja w jednym katalogu</h1>
 <p class="lead">{len(PRODUCTS)} modeli w {len(CATS)} kategoriach — od klimatyzatorów pokojowych po systemy komercyjne i HRV. Dane techniczne prosto z kart katalogowych producenta.</p>
 <p><a class="btn red" href="szukaj.html">Szukaj i porównaj modele</a>
 <a class="btn ghost" href="{cat_url('klimatyzatory-pokojowe')}">Klimatyzatory pokojowe</a></p></div>
 <div class="hero-art">{illu('hero','Klimatyzator Cooper and Hunter')}</div>
</div></section>
<section class="wrap section"><h2>Rozwiązania dla Ciebie</h2><div class="grid">{sol_cards}</div></section>
<section class="band"><div class="wrap section"><h2>Kategorie produktów</h2><div class="grid">{cat_cards}</div></div></section>
<section class="wrap section"><h2>Wybrane modele</h2><div class="grid">{''.join(card('',p) for p in featured)}</div></section>
<section class="warranty"><div class="wrap"><strong>Gwarancja producenta</strong>
 <span>Wybrane rodziny objęte są wieloletnią gwarancją — szczegóły w karcie katalogowej modelu i u dystrybutora.</span></div></section>"""
    write("index.html", page("", "Klimatyzacja i pompy ciepła", "Katalog Cooper & Hunter: klimatyzatory, pompy ciepła, HRV i sterowanie.", body))

    # solutions
    sol_cat = {"dla-domu":"klimatyzatory-pokojowe","dla-mieszkania":"klimatyzatory-pokojowe",
               "dla-hotelu":"free-match","dla-lokalu":"komercyjne","dla-duzych-obiektow":"komercyjne"}
    for s,t,d in SOLUTIONS:
        c = sol_cat[s]; items = by_cat[c][:6]
        body = f"""<section class="page-head"><div class="wrap"><p class="eyebrow light">Rozwiązania</p>
        <h1>{e(t)}</h1><p class="lead">{e(d)}</p></div></section>
        <section class="wrap section"><h2>Polecane kategorie</h2>
        <p><a class="btn" href="../{cat_url(c)}">{e(CATS[c][0])}</a></p>
        <div class="grid">{''.join(card('../',p) for p in items)}</div></section>"""
        write(f"rozwiazania/{s}.html", page("../", t, d, body))

    # categories + families + models
    for c,(name,desc) in CATS.items():
        fams = sorted({f for (cc,f) in by_fam if cc==c})
        fam_acc = ""
        for f in fams:
            ms = by_fam[(c,f)]
            links = "".join(f'<li><a href="../{model_url(p)}">{e(p["model"])}</a>'
                            f'{" — "+num(p["cooling_kw"])+" kW" if p.get("cooling_kw") else ""}</li>' for p in ms)
            fam_acc += accordion(f"{f} ({len(ms)})",
                f'<p><a class="more" href="../{fam_url(c,f)}">Strona rodziny {e(f)} →</a></p><ul class="model-list">{links}</ul>')
        body = f"""<section class="page-head"><div class="wrap"><p class="eyebrow light">Produkty</p>
        <h1>{e(name)}</h1><p class="lead">{e(desc)}</p><p class="meta light">{len(by_cat[c])} modeli · {len(fams)} rodzin</p></div></section>
        <section class="wrap section two-col"><div><h2>Rodziny i modele</h2>{fam_acc}</div>
        <div><h2>Wszystkie modele</h2><div class="grid one">{''.join(card('../',p) for p in by_cat[c])}</div></div></section>"""
        write(cat_url(c), page("../", name, desc, body))

        for f in fams:
            ms = by_fam[(c,f)]
            head = ("<tr><th>Model</th><th>Chłodzenie</th><th>Grzanie</th><th>SEER</th><th>SCOP</th>"
                    "<th>Klasa</th><th>Hałas dB(A)</th><th>Cena</th></tr>")
            rows = ""
            for p in ms:
                rows += (f'<tr><td><a href="../{model_url(p)}">{e(p["model"])}</a></td>'
                         f'<td>{num(p.get("cooling_kw")," kW") or "—"}</td><td>{num(p.get("heating_kw")," kW") or "—"}</td>'
                         f'<td>{num(p.get("seer")) or "—"}</td><td>{num(p.get("scop")) or "—"}</td>'
                         f'<td>{e(p.get("energy_class_cooling") or "—")}</td>'
                         f'<td>{e(p.get("indoor_noise_db") or "—")}</td><td>{e(price(p.get("price_pln_net")) or "—")}</td></tr>')
            first = ms[0]
            body = f"""<section class="page-head"><div class="wrap">
            <p class="eyebrow light"><a href="../{cat_url(c)}">{e(name)}</a></p>
            <h1>{e(f)}</h1><p class="lead">{len(ms)} modeli w rodzinie. Wybierz model z tabeli albo rozwiń sekcje poniżej.</p>
            </div></section>
            <section class="wrap section"><div class="table-scroll"><table class="spec">{head}{rows}</table></div>
            {accordion("Dane techniczne — "+first["model"], spec_table(first), True)}
            {accordion("Funkcje", features(first))}
            {accordion("Do pobrania", downloads(first))}
            <h2>Modele rodziny</h2><div class="grid">{''.join(card('../',p) for p in ms)}</div></section>"""
            write(fam_url(c,f), page("../", f, f"Rodzina {f}: modele, dane techniczne i karty katalogowe.", body))

    for p in PRODUCTS:
        c = p["category"]
        siblings = [x for x in by_fam[(c,p["family"])] if x is not p][:4]
        body = f"""<section class="page-head"><div class="wrap">
        <p class="eyebrow light"><a href="../{cat_url(c)}">{e(CATS[c][0])}</a> · <a href="../{fam_url(c,p['family'])}">{e(p['family'])}</a></p>
        <h1>{e(p['model'])}</h1>
        <p class="lead">{' · '.join(x for x in [num(p.get('cooling_kw'),' kW chłodzenia'), num(p.get('seer'),' SEER') if p.get('seer') else None, price(p.get('price_pln_net'))] if x) or 'Dane techniczne poniżej.'}</p>
        </div></section>
        <section class="wrap section two-col"><div>{illu(c,p['family'])}
        {accordion("Funkcje", features(p), True)}
        {accordion("Do pobrania", downloads(p))}</div>
        <div><h2>Dane techniczne</h2>{spec_table(p)}
        <p class="muted">Brakująca wartość oznacza, że karta katalogowa jej nie podaje.</p></div></section>
        {f'<section class="wrap section"><h2>Inne modele z rodziny</h2><div class="grid">{"".join(card("../",x) for x in siblings)}</div></section>' if siblings else ''}"""
        write(model_url(p), page("../", p["model"], f"{p['model']} ({p['family']}): dane techniczne, funkcje i karta katalogowa.", body))

    # search / compare
    cat_opts = "".join(f'<option value="{c}">{e(n)}</option>' for c,(n,_) in CATS.items())
    body = f"""<section class="page-head"><div class="wrap"><p class="eyebrow light">Katalog</p>
    <h1>Szukaj i porównaj</h1><p class="lead">Filtruj {len(PRODUCTS)} modeli po kategorii, wydajności i SEER. Zaznacz do trzech modeli do porównania.</p></div></section>
    <section class="wrap section">
     <form class="filters" id="filters">
      <label>Szukaj <input type="search" id="q" placeholder="np. CH-S09 albo Nature"></label>
      <label>Kategoria <select id="cat"><option value="">Wszystkie</option>{cat_opts}</select></label>
      <label>Chłodzenie od (kW) <input type="number" id="kwmin" step="0.1" min="0"></label>
      <label>Chłodzenie do (kW) <input type="number" id="kwmax" step="0.1" min="0"></label>
      <label>SEER min. <input type="number" id="seermin" step="0.1" min="0"></label>
     </form>
     <p id="count" class="meta" role="status"></p>
     <div id="compare" class="compare" hidden></div>
     <div id="results" class="grid"></div>
     <noscript><p>Włącz JavaScript, aby korzystać z wyszukiwarki, albo przeglądaj <a href="index.html">kategorie</a>.</p></noscript>
    </section>"""
    write("szukaj.html", page("", "Szukaj i porównaj", "Wyszukiwarka i porównywarka modeli Cooper & Hunter.", body))

    body = """<section class="page-head"><div class="wrap"><p class="eyebrow light">Kontakt</p>
    <h1>Kontakt</h1><p class="lead">Zapytaj dystrybutora o dostępność, montaż i warunki gwarancji wybranego modelu.</p></div></section>
    <section class="wrap section"><p>Przy zapytaniu podaj kod modelu z katalogu — znajdziesz go na stronie każdego produktu.</p>
    <p><a class="btn red" href="szukaj.html">Znajdź model</a></p></section>"""
    write("kontakt.html", page("", "Kontakt", "Kontakt w sprawie produktów Cooper & Hunter.", body))
    write("404.html", page("", "Nie znaleziono strony", "Strona nie istnieje.",
        '<section class="wrap section"><h1>Nie znaleziono strony</h1><p><a class="btn" href="index.html">Wróć na stronę główną</a></p></section>'))

    n = len(list(SITE.rglob("*.html")))
    print(f"OK: {n} pages, {len(PRODUCTS)} models")

if __name__ == "__main__":
    build()
