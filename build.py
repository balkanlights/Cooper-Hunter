#!/usr/bin/env python3
"""Cooper & Hunter magyar katalógusoldal generátor (CH-Klíma Magyarország Kft.).
Lovable nélkül, statikus HTML, GitHub Pages kész.
Adat: data/products.json (226 modell, lengyel gyártói adatlapokból).
Futtatás: python3 build.py

KÉPEK: USE_PRODUCT_IMAGES kapcsoló. True esetén a assets-src/ mappában lévő
termékfotók kerülnek az oldalra (forrásuk: images.json, nagyrészt a cég saját
chklima.hu oldala). False esetén saját semleges illusztráció jelenik meg.
Saját fotókra cserélés: tedd a képet assets-src/ alá ugyanazzal a névvel,
vagy módosítsd az IMAGE_MAP-et.
A repóban a fotók base64 szövegként vannak (.webp.b64), mert a feltöltés
szöveges; az app.js a böngészőben állítja vissza őket data URI-vá.
"""
import json, re, html, unicodedata, shutil, base64
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).parent
SITE = ROOT / "site"
DATA = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
PRODUCTS = DATA["products"]

USE_PRODUCT_IMAGES = True
# családnév-részlet -> képfájl az assets-src/ mappában
IMAGE_MAP = [
    ("Arctic Plus", "arctic-plus.webp"), ("Arctic 2", "arctic-2.webp"),
    ("Supreme Continental", "supreme-continental-2.webp"),
    ("Nature", "nature.webp"), ("Daytona", "daytona-2.webp"),
    ("Veritas", "veritas-2.webp"), ("Vital", "vital.webp"),
    ("Veyron", "veyron.webp"), ("Konsole", "konsole-2.webp"),
    ("Ecopower", "ecopower-r290.webp"), ("Hyperpower", "ecopower-r290.webp"),
    ("Kasetonowe", "kazettas.webp"),
]

SETTINGS_FILE = ROOT / "data/settings.json"
SETTINGS = json.loads(SETTINGS_FILE.read_text(encoding="utf-8")) if SETTINGS_FILE.exists() else {}
COMPANY = {
    "name": "CH-Klíma Magyarország Kft.",
    "brand": "C&H Klíma",
    "address": "1151 Budapest, Bogáncs utca 1–3.",
    "phone": "+36 30 010 7752", "phone_href": "+36300107752",
    "email": "info@chklima.hu",
}
COMPANY.update({k: v for k, v in SETTINGS.items() if k in COMPANY and v})
PARTNERS = [
    ("Budapest", "1151 Budapest, Bogáncs utca 1–3.", "+36 30 010 7752", "info@chklima.hu"),
    ("Budapest XVIII.", "1182 Budapest, Üllői út 545.", "+36 1 295 0296 · +36 70 360 9454", "info@pannonklima.hu"),
    ("Siófok", "8000 Siófok, Vámház utca 4.", "+36 20 992 2600", "info@xxl-klima.hu"),
    ("Szentendre", "2000 Szentendre, Paprikabíró utca 20–23.", "+36 70 310 8981", "info@kontaktklima.hu"),
    ("Vác", "2600 Vác, Zrínyi Miklós u. 17.", "+36 20 297 3536", "info@jakuklima.hu"),
    ("Kaposvár", "7400 Kaposvár, Vásártéri út 1.", "+36 20 428 2394", "ugklima@gmail.com"),
    ("Debrecen", "4028 Debrecen, Árpád tér 16.", "+36 52 954 032", "info@gmklima.hu"),
    ("Nagykürtös (SK)", "99001 Nagykürtös, Nemocničná 757.", "+421 907 832 491", "info@cooperklima.sk"),
]

CATS = {
 "klimatyzatory-pokojowe": ("Lakossági klímák", "Oldalfali és konzol split klímák lakásba, házba — hűtésre és fűtésre."),
 "free-match": ("Multi split (Free-Match)", "Egy kültéri egység, több beltéri: minden szobába külön szabályozható klíma."),
 "komercyjne": ("Kereskedelmi klímák", "Kazettás, légcsatornázható és padló/mennyezeti rendszerek üzletbe, irodába."),
 "pompy-ciepla": ("Hőszivattyúk", "Monoblokk hőszivattyúk fűtésre és melegvízre, R290 és R32 hűtőközeggel."),
 "hrv": ("HRV légkezelők", "Hővisszanyerős szellőztetés: friss levegő, minimális hőveszteséggel."),
 "rekuperatory-scienne": ("Fali hővisszanyerők", "Helyiségenként telepíthető, falba építhető szellőztetők."),
 "oczyszczacze": ("Légtisztítók", "Tisztább levegő a lakásban, allergiásoknak is."),
 "klimakonwektory": ("Fan-coilok", "Vizes rendszerekhez: oldalfali, kazettás, légcsatornás és padló kivitel."),
 "sterowanie": ("Vezérlés", "Távirányítók, fali vezérlők, Wi-Fi modulok és központi rendszerek."),
}
SOL_IMG = {"otthonra":"sol-otthon.webp","lakasba":"sol-lakas.webp","hotelbe":"sol-hotel.webp","uzletbe":"sol-uzlet.webp","nagy-epuletbe":"sol-nagy.webp"}
SOLUTIONS = [
 ("otthonra","Otthonra","Családi házba és lakásba: csendes oldalfali klímák, amelyek télen fűtenek is.","klimatyzatory-pokojowe"),
 ("lakasba","Lakásba","Kompakt beltéri egységek nappaliba és hálóba, Wi-Fi vezérléssel telefonról.","klimatyzatory-pokojowe"),
 ("hotelbe","Hotelbe","Szobánként szabályozható rendszerek központi felügyelettel.","free-match"),
 ("uzletbe","Üzletbe, irodába","Nagy teljesítmény, egyenletes légelosztás, egész éves üzem.","komercyjne"),
 ("nagy-epuletbe","Nagy épületbe","Kereskedelmi rendszerek és hővisszanyerős szellőztetés egy kézből.","komercyjne"),
]
# lengyel családnevek magyarítása megjelenítéshez (az adat változatlan)
FAM_HU = [
 ("(Free-Match beltéri)", "(Free-Match beltéri)"), ("(kültéri egység)", "(kültéri egység)"),
 ("(víztartály/hidromodul)", "(víztartály / hidromodul)"), ("(komercyjne)", "(kereskedelmi)"),
 ("Kanałowe 2", "Légcsatornás 2"), ("Kasetonowe 2", "Kazettás 2"),
 ("Przypodłogowo-podsufitowe 2", "Padló/mennyezeti 2"),
 ("Agregaty do central + AHU Kit", "Légkezelő aggregát + AHU Kit"),
 ("Przenośne", "Mobil klíma"), ("Nagrzewnica elektryczna HRV", "HRV elektromos fűtő"),
 ("Rekuperatory ścienne", "Fali hővisszanyerő"),
 ("Klimakonwektory kanałowe", "Légcsatornás fan-coil"),
 ("Klimakonwektory kasetonowe", "Kazettás fan-coil"),
 ("Klimakonwektory przypodłogowe", "Padló fan-coil"),
 ("Klimakonwektory ścienne", "Oldalfali fan-coil"),
 ("Bramka Modbus", "Modbus átjáró"), ("Czujnik HRV", "HRV érzékelő"),
 ("Hydromoduł All-in-One", "Hidromodul All-in-One"), ("Hydromoduł", "Hidromodul"),
 ("Moduł Fresh Air Kit", "Fresh Air Kit modul"), ("Moduł WiFi HRV", "HRV Wi-Fi modul"),
 ("Moduł WiFi pompy ciepła", "Hőszivattyú Wi-Fi modul"),
 ("Moduł jakości powietrza IAQ", "IAQ levegőminőség-modul"),
 ("Moduł sterowania On/Off", "On/Off vezérlőmodul"),
 ("Pilot klimakonwektora", "Fan-coil távirányító"), ("Pilot", "Távirányító"),
 ("Sterowanie HRV", "HRV vezérlés"), ("Sterowanie klimatyzatory", "Klíma vezérlés"),
 ("Sterowanie pompy ciepła", "Hőszivattyú vezérlés"),
 ("Sterownik centralny klimakonwektorów", "Fan-coil központi vezérlő"),
 ("Sterownik centralny", "Központi vezérlő"),
 ("Sterownik dotykowy HRV", "HRV érintős vezérlő"),
 ("Sterownik klimakonwektora", "Fan-coil vezérlő"),
 ("Sterownik przewodowy", "Vezetékes vezérlő"),
 ("Sterownik rozszerzeń pompy ciepła", "Hőszivattyú bővítő vezérlő"),
]
def fam_hu(f):
    for pl, hu in FAM_HU:
        f = f.replace(pl, hu)
    return f
for p in PRODUCTS:
    p["family_hu"] = fam_hu(p["family"])

def slug(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "x"
def e(s): return html.escape(str(s)) if s is not None else ""
def num(v, unit=""):
    if v is None or v == "": return None
    if isinstance(v, (int, float)):
        t = f"{v:,.2f}".replace(",", " ").rstrip("0").rstrip(".").replace(".", ",")
    else:
        t = str(v)
    return t + unit

by_cat = defaultdict(list); by_fam = defaultdict(list)
for p in PRODUCTS:
    by_cat[p["category"]].append(p)
    by_fam[(p["category"], p["family"])].append(p)
for v in list(by_cat.values()) + list(by_fam.values()):
    v.sort(key=lambda p: (p.get("cooling_kw") or 999, p["model"]))

def fam_url(cat, fam): return f"csalad/{cat}--{slug(fam)}.html"
def model_url(p): return f"modell/{slug(p['model'])}.html"
def cat_url(c): return f"kategoria/{c}.html"

def image_for(family):
    if not USE_PRODUCT_IMAGES: return None
    for key, fn in IMAGE_MAP:
        if key in family and ((ROOT / "assets-src" / fn).exists() or (ROOT / "assets-src" / (fn + ".b64")).exists()):
            return fn
    return None

def illu(label):
    return f"""<svg class="illu" viewBox="0 0 320 180" role="img" aria-label="{e(label)}">
<rect width="320" height="180" fill="#eef3f9"/><circle cx="278" cy="26" r="56" fill="#dbe7f4"/>
<rect x="42" y="50" width="236" height="60" rx="14" fill="#ffffff" stroke="#c9d6e6"/>
<rect x="60" y="90" width="200" height="8" rx="4" fill="#c9d6e6"/>
<rect x="60" y="66" width="72" height="7" rx="3.5" fill="#d9232e"/>
<path d="M86 128 q10 14 0 28 M140 128 q10 14 0 28 M194 128 q10 14 0 28 M240 128 q10 14 0 28" stroke="#7db8f0" stroke-width="5" fill="none" stroke-linecap="round"/>
<text x="42" y="34" font-family="Arial" font-size="15" font-weight="bold" fill="#0a2a52">CH</text></svg>"""

def visual(prefix, family, label, cls="card-img"):
    fn = image_for(family)
    if fn:
        return (f'<span class="{cls}"><img data-b64="{prefix}assets/img/{fn}.b64" '
                f'src="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 500 500%27%3E%3Crect width=%27500%27 height=%27500%27 fill=%27%23eef3f9%27/%3E%3C/svg%3E" '
                f'data-family="{e(family)}" alt="Cooper&amp;Hunter {e(label)}" loading="lazy" width="500" height="500"></span>')
    return f'<span class="{cls}">{illu(label)}</span>'

def logo_img(prefix, cls="logo-img"):
    return (f'<span class="{cls}"><img data-b64="{prefix}assets/img/logo.webp.b64" '
            f'src="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 600 246%27%3E%3Crect width=%27600%27 height=%27246%27 fill=%27%23ffffff%27/%3E%3C/svg%3E" '
            f'alt="Cooper&amp;Hunter" width="600" height="246">'
            f'<small>COMFORT INNOVATIONS</small></span>')

# ---------- közös keret ----------
def nav(prefix):
    cols = ""
    for c, (name, _) in CATS.items():
        fams = sorted({f for (cc, f) in by_fam if cc == c}, key=fam_hu)
        links = "".join(f'<li><a href="{prefix}{fam_url(c, f)}">{e(fam_hu(f))}</a></li>' for f in fams)
        cols += (f'<div class="mega-col"><a class="mega-head" href="{prefix}{cat_url(c)}">{e(name)}</a>'
                 f'<span class="mega-count">{len(by_cat[c])} modell</span><ul>{links}</ul></div>')
    sol = "".join(f'<li><a href="{prefix}megoldasok/{s}.html">{e(t)}</a></li>' for s, t, _, _ in SOLUTIONS)
    mob = ""
    for c, (name, _) in CATS.items():
        fams = sorted({f for (cc, f) in by_fam if cc == c}, key=fam_hu)
        links = "".join(f'<li><a href="{prefix}{fam_url(c, f)}">{e(fam_hu(f))}</a></li>' for f in fams)
        mob += (f'<div class="acc"><button class="acc-btn" aria-expanded="false">{e(name)}'
                f'<span aria-hidden="true">▾</span></button><div class="acc-panel" hidden><ul>'
                f'<li><a href="{prefix}{cat_url(c)}"><strong>Összes: {e(name)}</strong></a></li>{links}</ul></div></div>')
    return f"""
<a class="skip" href="#tartalom">Ugrás a tartalomra</a>
<header class="site-header">
 <div class="wrap header-in">
  <a class="logo" href="{prefix}index.html" aria-label="Cooper&amp;Hunter — főoldal">{logo_img(prefix)}</a>
  <form class="head-search" action="{prefix}kereso.html" method="get" role="search">
    <label class="sr" for="hq">Keresés modellre vagy családra</label>
    <input id="hq" name="q" type="search" placeholder="Keresés: modellkód, pl. CH-S09…">
    <button type="submit" aria-label="Keresés">⌕</button>
  </form>
  <nav class="main-nav" aria-label="Főmenü">
    <div class="has-drop">
      <button class="nav-btn" aria-expanded="false" aria-haspopup="true">Termékek <span aria-hidden="true">▾</span></button>
      <div class="mega" hidden><div class="mega-grid">{cols}</div></div>
    </div>
    <div class="has-drop">
      <button class="nav-btn" aria-expanded="false" aria-haspopup="true">Megoldások <span aria-hidden="true">▾</span></button>
      <div class="drop" hidden><ul>{sol}</ul></div>
    </div>
    <a class="nav-link" href="{prefix}kereso.html">Kereső és összehasonlítás</a>
    <a class="nav-link cart-link" href="{prefix}kosar.html">Kosár <span class="cart-count" data-cart-count>0</span></a>
    <a class="nav-link nav-phone" href="tel:{COMPANY['phone_href']}">{COMPANY['phone']}</a>
    <a class="nav-cta" href="{prefix}kapcsolat.html">Kapcsolat</a>
  </nav>
  <button class="burger" aria-expanded="false" aria-label="Menü megnyitása">☰</button>
 </div>
 <div class="mobile-menu" hidden>
   <form class="head-search mob" action="{prefix}kereso.html" method="get" role="search">
     <label class="sr" for="mq">Keresés</label>
     <input id="mq" name="q" type="search" placeholder="Modellkód, család…">
     <button type="submit" aria-label="Keresés">⌕</button>
   </form>
   <a class="mob-link" href="{prefix}kereso.html">Kereső és összehasonlítás</a>
   <div class="acc"><button class="acc-btn" aria-expanded="false">Megoldások<span aria-hidden="true">▾</span></button>
     <div class="acc-panel" hidden><ul>{sol}</ul></div></div>
   {mob}
   <a class="mob-link" href="{prefix}kosar.html">Kosár (<span data-cart-count>0</span>)</a>
   <a class="mob-link" href="{prefix}kapcsolat.html">Kapcsolat</a>
   <a class="mob-call" href="tel:{COMPANY['phone_href']}">Hívás: {COMPANY['phone']}</a>
 </div>
</header>"""

def footer(prefix):
    cats = "".join(f'<li><a href="{prefix}{cat_url(c)}">{e(n)}</a></li>' for c, (n, _) in CATS.items())
    sols = "".join(f'<li><a href="{prefix}megoldasok/{s}.html">{e(t)}</a></li>' for s, t, _, _ in SOLUTIONS)
    return f"""
<footer class="site-footer"><div class="wrap foot-grid">
 <div><a class="logo foot-logo" href="{prefix}index.html" aria-label="Cooper&amp;Hunter — főoldal">{logo_img(prefix)}</a>
 <p><strong>{COMPANY['name']}</strong><br>{COMPANY['address']}<br>
 <a href="tel:{COMPANY['phone_href']}">{COMPANY['phone']}</a><br>
 <a href="mailto:{COMPANY['email']}">{COMPANY['email']}</a></p>
 <p class="muted">A műszaki adatok a gyártói adatlapokból származnak. A gyártó fenntartja a műszaki adatok és a konstrukció megváltoztatásának jogát.</p></div>
 <div><h3>Termékek</h3><ul>{cats}</ul></div>
 <div><h3>Megoldások</h3><ul>{sols}</ul></div>
 <div><h3>Gyors elérés</h3><ul>
   <li><a href="{prefix}kereso.html">Kereső és összehasonlítás</a></li>
   <li><a href="{prefix}kapcsolat.html">Kapcsolat és partnerek</a></li>
   <li><a href="{prefix}index.html">Főoldal</a></li></ul></div>
</div><div class="wrap foot-bottom">© {COMPANY['name']} — Cooper&amp;Hunter katalógus. Árakért és készletért kérjen ajánlatot.</div></footer>
<div class="compare-tray" id="compare-tray" hidden>
  <span id="tray-text"></span>
  <a class="btn red small" href="{prefix}kereso.html#osszehasonlitas">Összehasonlítás</a>
  <button class="tray-clear" type="button">Ürítés</button>
</div>"""

def page(prefix, title, desc, body):
    return f"""<!DOCTYPE html>
<html lang="hu"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | C&amp;H Klíma — Cooper&amp;Hunter</title>
<meta name="description" content="{e(desc)}">
<link rel="stylesheet" href="{prefix}assets/style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%23071f3d'/%3E%3Ctext x='8' y='42' font-size='30' font-family='Arial' font-weight='bold' fill='%234da3ff'%3EC%3C/text%3E%3Ctext x='32' y='42' font-size='30' font-family='Arial' font-weight='bold' fill='%23e02330'%3EH%3C/text%3E%3C/svg%3E">
</head><body>{nav(prefix)}<main id="tartalom">{body}</main>{footer(prefix)}
<script src="{prefix}assets/app.js" defer></script></body></html>"""

def crumbs(prefix, items):
    parts = [f'<a href="{prefix}index.html">Főoldal</a>']
    for label, url in items:
        parts.append(f'<a href="{prefix}{url}">{e(label)}</a>' if url else f'<span aria-current="page">{e(label)}</span>')
    return '<nav class="crumbs" aria-label="Morzsamenü">' + " <span aria-hidden=\"true\">›</span> ".join(parts) + "</nav>"

def specs(p):
    rows = [
      ("Modell", p["model"]), ("Alternatív modellkód", p.get("alias_model")), ("Család", p["family_hu"]),
      ("Hűtőteljesítmény", num(p.get("cooling_kw"), " kW")),
      ("Fűtőteljesítmény", num(p.get("heating_kw"), " kW")),
      ("SEER (hűtési hatékonyság)", num(p.get("seer"))),
      ("SCOP (fűtési hatékonyság)", num(p.get("scop"))),
      ("EER", num(p.get("eer"))), ("COP", num(p.get("cop"))),
      ("Energiaosztály (hűtés)", p.get("energy_class_cooling")),
      ("Energiaosztály (fűtés)", p.get("energy_class_heating")),
      ("Hűtőközeg", p.get("refrigerant")),
      ("Wi-Fi vezérlés", "igen" if p.get("wifi") is True else ("nem" if p.get("wifi") is False else None)),
      ("Működési tartomány — hűtés", p.get("operating_range_cooling")),
      ("Működési tartomány — fűtés", p.get("operating_range_heating")),
      ("Beltéri méret (mm)", p.get("indoor_dimensions_mm")),
      ("Beltéri súly", num(p.get("indoor_weight_kg"), " kg")),
      ("Kültéri méret (mm)", p.get("outdoor_dimensions_mm")),
      ("Kültéri súly", num(p.get("outdoor_weight_kg"), " kg")),
      ("Beltéri zajszint dB(A)", p.get("indoor_noise_db")),
    ]
    return [(k, v) for k, v in rows if v not in (None, "")]

def accordion(title, inner, open_=False):
    return (f'<div class="acc card-acc"><button class="acc-btn" aria-expanded="{str(open_).lower()}">'
            f'{e(title)}<span aria-hidden="true">▾</span></button>'
            f'<div class="acc-panel" {"hidden" if not open_ else ""}>{inner}</div></div>')

def spec_table(p):
    rows = "".join(f"<tr><th scope=\"row\">{e(k)}</th><td>{e(v)}</td></tr>" for k, v in specs(p))
    return f'<div class="table-scroll"><table class="spec">{rows}</table></div>'

def features(p):
    f = []
    if p.get("wifi") is True: f.append("Wi-Fi vezérlés telefonról")
    if p.get("refrigerant"): f.append(f"{p['refrigerant']} hűtőközeg")
    if p.get("operating_range_heating"): f.append(f"Fűtési működési tartomány: {p['operating_range_heating']}")
    if p.get("seer"): f.append(f"SEER {num(p['seer'])} — magas hűtési hatékonyság")
    if p.get("energy_class_cooling"): f.append(f"Energiaosztály hűtésben: {p['energy_class_cooling']}")
    if p.get("indoor_noise_db"): f.append(f"Beltéri zajszint: {p['indoor_noise_db']} dB(A)")
    if not f: return "<p>A funkciók részleteit az adatlap tartalmazza.</p>"
    return "<ul class='ticks'>" + "".join(f"<li>{e(x)}</li>" for x in f) + "</ul>"

def downloads(p):
    if p.get("datasheet_url"):
        return (f'<p><a class="btn" href="{e(p["datasheet_url"])}" target="_blank" rel="noopener">'
                f'Gyártói adatlap (PDF)</a></p><p class="muted">Az adatlap a gyártó oldaláról nyílik meg.</p>')
    return "<p>Ehhez a modellhez még nincs online adatlap — kérje munkatársunktól.</p>"

FEATURE_TABS = [
 ("Modern konstrukció", [
   ("EASY", "Könnyű karbantartás", "A készülék kialakítása megkönnyíti a tisztítást és a szervizelést."),
   ("Kompakt kialakítás", "Kompakt konstrukció", "Kis helyigényű beltéri egység, amely szinte bármelyik falra elfér."),
   ("I-Action", "I-Action inverter", "A kompresszor a célhőmérséklet elérése után minimális fogyasztással tartja a hőmérsékletet."),
 ]),
 ("Használati kényelem", [
   ("Wi-Fi", "Wi-Fi vezérlés", "A készülék telefonról, távolról is vezérelhető és monitorozható (típustól függően)."),
   ("I FEEL", "I FEEL funkció", "A távirányító érzékelője ott méri a hőmérsékletet, ahol Ön tartózkodik."),
   ("24h", "Időzítő", "Be- és kikapcsolás időzítése a napi ritmushoz igazítva."),
 ]),
 ("Levegőminőség", [
   ("7-SKY", "CH 7-SKY levegőtisztítás", "Többféle szűrő kombinációja a tisztább beltéri levegőért."),
   ("Szűrő", "Könnyen tisztítható szűrő", "A szűrő egyszerűen kivehető és mosható, így a levegőminőség fenntartható."),
   ("Csend", "Csendes működés", "Alacsony beltéri zajszint, hálószobában is kényelmes."),
 ]),
]
def feature_tabs():
    tabs = ""; panels = ""
    for i, (name, cards) in enumerate(FEATURE_TABS):
        tabs += (f'<button class="ftab" role="tab" aria-selected="{str(i==0).lower()}" '
                 f'data-ftab="{i}">{e(name)}</button>')
        inner = "".join(
            f'<article class="fcard"><span class="ficon" aria-hidden="true">{e(icon)}</span>'
            f'<h3>{e(t)}</h3><p>{e(d)}</p></article>' for icon, t, d in cards)
        panels += f'<div class="fpanel" data-fpanel="{i}"{" hidden" if i else ""}>{inner}</div>'
    return (f'<section class="features-sec"><h2 class="center">Ismerje meg a jellemzőket és funkciókat</h2>'
            f'<div class="ftabs" role="tablist">{tabs}</div>{panels}'
            f'<p class="center"><button class="show-more" type="button" aria-expanded="false">Mutass többet '
            f'<span aria-hidden="true">⌄</span></button></p>'
            f'<div class="fmore" hidden><p class="muted center">A funkciók elérhetősége típustól függ — '
            f'a pontos felszereltséget a modell adatlapja tartalmazza.</p></div></section>')

def price_list(prefix, ms):
    rows = ""
    for p in ms:
        price = (f"{int(p['price_huf']):,} Ft (bruttó)".replace(",", " ")
                 if p.get("price_huf") else "Ajánlatkérésre")
        rows += (f'<tr><td><a href="{prefix}{model_url(p)}">{e(p["model"])}</a></td>'
                 f'<td>{e(p.get("color") or "—")}</td><td class="price-cell">{price}</td></tr>')
    return ('<section class="price-sec"><h2 class="center">Árlista</h2>'
            '<div class="table-scroll"><table class="spec price-table">'
            '<tr><th>Változat neve</th><th>Szín</th><th>Ár</th></tr>'
            f'{rows}</table></div>'
            '<p class="muted">Az ajánlatkérésre jelölt modelleknél árat és készletet '
            'visszaigazolunk; kitalált ár sehol nem szerepel.</p></section>')

def _dims(v):
    if not v: return [None, None, None]
    parts = re.findall(r"[0-9]+(?:[.,][0-9]+)?", str(v))
    return (parts + [None, None, None])[:3]

def dimensions(ms):
    rows = ""; any_row = False
    for p in ms:
        a, b, c = _dims(p.get("indoor_dimensions_mm"))
        d, e2, _ = _dims(p.get("outdoor_dimensions_mm"))
        if not any([a, b, c, d, e2]): continue
        any_row = True
        cells = "".join(f"<td>{e(x) if x else '—'}</td>" for x in (a, b, c, d, e2))
        rows += f'<tr><td>{e(p["model"])}</td>{cells}</tr>'
    if not any_row: return ""
    drawing = """<svg class="tech-drawing" viewBox="0 0 640 240" role="img" aria-label="Műszaki rajz méretjelölésekkel">
<rect x="40" y="60" width="300" height="90" fill="none" stroke="#33475f" stroke-width="2"/>
<rect x="60" y="128" width="260" height="8" fill="#33475f"/>
<line x1="40" y1="42" x2="340" y2="42" stroke="#7d90a8"/><text x="178" y="34" font-size="15" fill="#173a7d">A</text>
<line x1="362" y1="60" x2="362" y2="150" stroke="#7d90a8"/><text x="368" y="110" font-size="15" fill="#173a7d">C</text>
<rect x="430" y="40" width="150" height="140" fill="none" stroke="#33475f" stroke-width="2"/>
<circle cx="505" cy="110" r="46" fill="none" stroke="#33475f" stroke-width="2"/>
<circle cx="505" cy="110" r="8" fill="none" stroke="#33475f"/>
<line x1="430" y1="202" x2="580" y2="202" stroke="#7d90a8"/><text x="498" y="224" font-size="15" fill="#173a7d">D</text>
<text x="40" y="196" font-size="14" fill="#5b6b7f">Beltéri egység</text>
<text x="430" y="224" font-size="14" fill="#5b6b7f"></text></svg>"""
    return ('<section class="dims-sec"><h2 class="center">Méretek</h2>' + drawing +
            '<div class="table-scroll"><table class="spec dims-table">'
            '<tr><th>Modell</th><th>A</th><th>B</th><th>C</th><th>D</th><th>E</th></tr>'
            f'{rows}</table></div>'
            '<p class="muted">Méretek mm-ben: A = beltéri szélesség, B = beltéri mélység, '
            'C = beltéri magasság, D = kültéri szélesség, E = kültéri mélység. '
            'A pontos méreteket a gyártói adatlap tartalmazza.</p></section>')

def badges(p):
    b = []
    if p.get("energy_class_cooling"): b.append(p["energy_class_cooling"])
    if p.get("wifi") is True: b.append("Wi-Fi")
    if p.get("refrigerant"): b.append(p["refrigerant"])
    if p.get("hu_catalog_2026"): b.append("Magyar katalógus 2026")
    return "".join(f'<span class="badge">{e(x)}</span>' for x in b)

def price_txt(p):
    v = p.get("price_huf")
    return f"{int(v):,} Ft bruttó".replace(",", " ") if v else "Ár: ajánlatkérésre"
def card(prefix, p):
    bits = []
    if p.get("cooling_kw"): bits.append(f"{num(p['cooling_kw'])} kW hűtés")
    if p.get("heating_kw"): bits.append(f"{num(p['heating_kw'])} kW fűtés")
    if p.get("seer"): bits.append(f"SEER {num(p['seer'])}")
    return f"""<article class="card" data-model="{e(p['model'])}">
 <a class="card-media" href="{prefix}{model_url(p)}" tabindex="-1" aria-hidden="true">{visual(prefix, p['family'], p['family_hu'])}</a>
 <div class="card-body"><p class="eyebrow">{e(p['family_hu'])}</p>
 <h3><a href="{prefix}{model_url(p)}">{e(p['model'])}</a></h3>
 <p class="meta">{' · '.join(bits) if bits else 'Részletek az adatlapban'}</p>
 <p class="badges">{badges(p)}</p><p class="price">{price_txt(p)}</p>
 <div class="card-actions"><a class="more" href="{prefix}{model_url(p)}">Részletek →</a>
 <button class="cmp-btn" type="button" data-cmp="{e(p['model'])}" aria-pressed="false">+ Összehasonlítás</button>
 <button class="btn red small cart-btn" type="button" data-cart="{e(p['model'])}">Kosárba</button></div>
 </div></article>"""

def fam_card(prefix, c, f):
    ms = by_fam[(c, f)]
    caps = sorted({p["cooling_kw"] for p in ms if p.get("cooling_kw")})
    cap_txt = " / ".join(num(x) for x in caps[:6]) + (" kW" if caps else "")
    best_seer = max([p["seer"] for p in ms if p.get("seer")], default=None)
    return f"""<article class="card fam-card">
 <a class="card-media" href="{prefix}{fam_url(c, f)}" tabindex="-1" aria-hidden="true">{visual(prefix, f, fam_hu(f))}</a>
 <div class="card-body"><p class="eyebrow">{e(CATS[c][0])}</p>
 <h3><a href="{prefix}{fam_url(c, f)}">{e(fam_hu(f))}</a></h3>
 <p class="meta">{len(ms)} modell{(' · ' + cap_txt) if cap_txt else ''}{(' · SEER akár ' + num(best_seer)) if best_seer else ''}</p>
 <a class="more" href="{prefix}{fam_url(c, f)}">Modellek megtekintése →</a></div></article>"""

def write(path, content):
    f = SITE / path; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding="utf-8")

# ---------- oldalak ----------
def build():
    if SITE.exists():
        for old in SITE.rglob("*.html"): old.unlink()
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / "data").mkdir(exist_ok=True)
    (SITE / "assets").mkdir(exist_ok=True)
    for asset in ("style.css", "app.js", "admin.css", "admin.js"):
        src = ROOT / "assets" / asset
        if src.exists(): shutil.copy(src, SITE / "assets" / asset)
    img_dst = SITE / "assets" / "img"
    if img_dst.exists(): shutil.rmtree(img_dst)
    if USE_PRODUCT_IMAGES and (ROOT / "assets-src").exists():
        img_dst.mkdir(parents=True, exist_ok=True)
        for src in sorted((ROOT / "assets-src").iterdir()):
            if src.suffix == ".webp":
                (img_dst / (src.name + ".b64")).write_text(
                    base64.b64encode(src.read_bytes()).decode(), encoding="ascii")
            elif src.name.endswith(".webp.b64"):
                shutil.copy(src, img_dst / src.name)
    cleaned = dict(DATA)
    cleaned["products"] = [{k: v for k, v in p.items() if k not in ("notes", "price_pln_net")}
                           for p in PRODUCTS]
    for extra in ("settings.json", "image-overrides.json"):
        src = ROOT / "data" / extra
        (SITE / "data" / extra).write_text(src.read_text(encoding="utf-8") if src.exists() else "{}", encoding="utf-8")
    (SITE / "data/products.json").write_text(
        json.dumps(cleaned, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---- főoldal ----
    popular_fams = [("klimatyzatory-pokojowe", "Arctic 2"), ("klimatyzatory-pokojowe", "Supreme Continental 2"),
                    ("klimatyzatory-pokojowe", "Nature"), ("klimatyzatory-pokojowe", "Daytona 2"),
                    ("klimatyzatory-pokojowe", "Veritas 2"), ("pompy-ciepla", "Ecopower R290")]
    pop = "".join(fam_card("", c, f) for c, f in popular_fams if (c, f) in by_fam)
    sol_cards = ""
    for i, (s, t, d, _c) in enumerate(SOLUTIONS):
        img = visual("", "", t, "sol-img") if False else (
          f'<span class="sol-img"><img data-b64="assets/img/{SOL_IMG[s]}.b64" '
          f'src="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 663 540%27%3E%3Crect width=%27663%27 height=%27540%27 fill=%27%23eef3f9%27/%3E%3C/svg%3E" '
          f'alt="Cooper&amp;Hunter megoldás: {e(t)}" loading="lazy" width="663" height="540"></span>')
        sol_cards += (f'<article class="sol-row{" rev" if i % 2 else ""}">{img}'
          f'<div class="sol-txt"><p class="eyebrow">Megoldások</p><h3>Komplex rendszerek: {e(t.lower())}</h3><p>{e(d)}</p>'
          f'<a class="btn red" href="megoldasok/{s}.html">Tudjon meg többet</a></div></article>')
    cat_cards = "".join(
      f'<a class="cat-tile" href="{cat_url(c)}"><strong>{e(n)}</strong>'
      f'<span>{len(by_cat[c])} modell</span><small>{e(d)}</small></a>'
      for c, (n, d) in CATS.items())
    tech = [
      ("I-Action inverter technológia", "A kompresszor a kívánt hőmérséklet elérése után nem kapcsol ki teljesen, hanem minimális fogyasztással tartja a hőmérsékletet — egyenletesebb komfort, alacsonyabb fogyasztás."),
      ("Intelligens leolvasztás", "A leolvasztás csak akkor indul, amikor valóban szükséges, és csak a szükséges ideig tart, így fűtésben kevesebb energia vész el."),
      ("I FEEL funkció", "A távirányítóba épített érzékelő ott méri a hőmérsékletet, ahol Ön tartózkodik, és ahhoz igazítja a klíma működését."),
      ("CH 7-SKY levegőtisztítás", "Többféle szűrő kombinációja a tisztább beltéri levegőért, típustól függően antibakteriális, ezüstionos vagy fotokatalitikus szűrővel."),
      ("R32 hűtőközeg és magas energiaosztály", "A korszerű modellek környezetkímélőbb R32 hűtőközeggel és akár A+++ energiaosztállyal érhetők el."),
    ]
    tech_acc = "".join(accordion(t, f"<p>{e(d)}</p>", i == 0) for i, (t, d) in enumerate(tech))
    body = f"""
<section class="hero"><div class="wrap hero-in">
 <div><p class="eyebrow">Cooper&amp;Hunter · {COMPANY['brand']}</p>
 <h1>Komfort-innováció otthonra és vállalkozásnak</h1>
 <p class="lead">Klímák, hőszivattyúk és hővisszanyerős szellőztetés egy katalógusban: {len(PRODUCTS)} modell, gyártói adatokkal. A legtöbb készülék raktárról, várakozás nélkül elérhető.</p>
 <form class="hero-search" action="kereso.html" method="get" role="search">
   <label class="sr" for="hero-q">Keresés modellre</label>
   <input id="hero-q" name="q" type="search" placeholder="Modellkód vagy család, pl. Arctic">
   <button class="btn red" type="submit">Keresés</button>
 </form>
 <p class="hero-links"><a href="{cat_url('klimatyzatory-pokojowe')}">Lakossági klímák</a> ·
 <a href="{cat_url('pompy-ciepla')}">Hőszivattyúk</a> · <a href="kapcsolat.html">Kapcsolat</a></p></div>
 <div class="hero-art">{visual('', 'Supreme Continental 2', 'Supreme Continental 2 beltéri egység', 'hero-img')}</div>
</div></section>
<section class="finder"><div class="wrap finder-in">
 <div><h2>Nem tudja, mekkora klíma kell?</h2>
 <p>Adja meg a helyiség méretét, és megmutatjuk a megfelelő teljesítményű modelleket. Tájékoztató érték, a pontos méretezéshez kérjen felmérést.</p></div>
 <form class="finder-form" id="finder">
   <label>Helyiség mérete (m²) <input type="number" id="room" min="5" max="300" step="1" placeholder="pl. 25"></label>
   <label>Használat <select id="use"><option value="1">Hűtés és fűtés</option><option value="0.9">Csak hűtés</option><option value="1.15">Erős napsütés / tetőtér</option></select></label>
   <button class="btn red" type="submit">Modellek mutatása</button>
   <p class="finder-out" id="finder-out" role="status"></p>
 </form>
</div></section>
<section class="wrap section"><div class="sec-head"><h2>Leggyakrabban választott termékek</h2>
 <a class="more" href="kereso.html">Összes modell →</a></div><div class="grid">{pop}</div></section>
<section class="wrap section"><h2 class="center">Megoldások minden épületre</h2>{sol_cards}</section>
<section class="wrap section"><h2>Termékkategóriák</h2><div class="cat-grid">{cat_cards}</div></section>
<section class="band"><div class="wrap section two-col">
 <div><h2>Technológiák</h2>{tech_acc}</div>
 <div class="brand-box"><p class="brand-logo">{logo_img("")}</p>
 <h2>A márkánk</h2>
 <p>Az elmúlt években a COOPER AND HUNTER készülékek minden kontinensen népszerűvé váltak, a C&amp;H védjegy a HVAC készülékek minőségének és megbízhatóságának jelképévé vált.</p>
 <p>A kifinomult megjelenés, az ergonómia és a kényelmes használat innovatív technológiával és magas minőséggel párosul.</p>
 <div class="brand-stats">
 <div><strong>23</strong><span>év tapasztalat</span></div>
 <div><strong>10 millió</strong><span>elégedett ügyfél világszerte</span></div>
 <div><strong>50</strong><span>ország, ahová a C&amp;H készülékeket forgalmazzák</span></div></div>
 <p><a class="more" href="kapcsolat.html">Több →</a></p></div>
</div></section>
<section class="warranty-sec"><div class="wrap warranty-in">
 <div class="warranty-badge" aria-hidden="true"><strong>5</strong><span>év</span></div>
 <div><h2>Akár 5 év garancia!</h2>
 <p>A Cooper&amp;Hunter készülékekben alkalmazott korszerű műszaki megoldások környezetbarát, kényelmes és mindenekelőtt megbízható működést adnak. A magas megbízhatóság teszi lehetővé az akár 5 éves garanciát: a jótállási jegy szerint 36 hónap, a kompresszorra további 24 hónap, feltételekkel (évenkénti karbantartás, NKVH-regisztrált szerelő).</p>
 <p>A garancia a CH-Klíma Magyarország Kft. és partnerei által értékesített készülékekre vonatkozik.</p>
 <p><a class="more" href="kapcsolat.html">Partner keresése a környéken →</a></p></div>
</div></section>"""
    write("index.html", page("", "Klímák és hőszivattyúk",
          "Cooper&Hunter klímák, hőszivattyúk, HRV rendszerek magyar katalógusa a CH-Klíma Magyarország Kft.-től.", body))

    # ---- megoldások ----
    for s, t, d, c in SOLUTIONS:
        fams = sorted({f for (cc, f) in by_fam if cc == c}, key=fam_hu)[:6]
        body = f"""<section class="page-head"><div class="wrap">{crumbs('../', [("Megoldások", None), (t, None)])}
        <h1>{e(t)}</h1><p class="lead">{e(d)}</p>
        <p><a class="btn red" href="../{cat_url(c)}">{e(CATS[c][0])} megtekintése</a></p></div></section>
        <section class="wrap section"><h2>Ajánlott termékcsaládok</h2>
        <div class="grid">{''.join(fam_card('../', c, f) for f in fams)}</div></section>"""
        write(f"megoldasok/{s}.html", page("../", t, d, body))

    # ---- kategória / család / modell ----
    for c, (name, desc) in CATS.items():
        fams = sorted({f for (cc, f) in by_fam if cc == c}, key=fam_hu)
        fam_acc = ""
        for f in fams:
            ms = by_fam[(c, f)]
            links = "".join(f'<li><a href="../{model_url(p)}">{e(p["model"])}</a>'
                            f'{" — " + num(p["cooling_kw"]) + " kW" if p.get("cooling_kw") else ""}</li>' for p in ms)
            fam_acc += accordion(f"{fam_hu(f)} ({len(ms)} modell)",
                f'<p><a class="more" href="../{fam_url(c, f)}">A család oldala →</a></p><ul class="model-list">{links}</ul>')
        body = f"""<section class="page-head"><div class="wrap">{crumbs('../', [("Termékek", None), (name, None)])}
        <h1>{e(name)}</h1><p class="lead">{e(desc)}</p>
        <p class="meta light">{len(by_cat[c])} modell · {len(fams)} termékcsalád</p></div></section>
        <section class="wrap section"><h2>Termékcsaládok</h2>
        <div class="grid">{''.join(fam_card('../', c, f) for f in fams)}</div></section>
        <section class="wrap section"><h2>Modellek családonként</h2>{fam_acc}
        <p><a class="btn" href="../kereso.html?cat={c}">Szűrés és összehasonlítás a keresőben</a></p></section>"""
        write(cat_url(c), page("../", name, desc, body))

        for f in fams:
            ms = by_fam[(c, f)]
            caps = sorted({p["cooling_kw"] for p in ms if p.get("cooling_kw")})
            head = ("<tr><th>Modell</th><th>Hűtés</th><th>Fűtés</th><th>SEER</th><th>SCOP</th>"
                    "<th>Energiaosztály</th><th>Zaj dB(A)</th><th></th></tr>")
            rows = ""
            for p in ms:
                rows += (f'<tr><td><a href="../{model_url(p)}"><strong>{e(p["model"])}</strong></a></td>'
                         f'<td>{num(p.get("cooling_kw"), " kW") or "—"}</td><td>{num(p.get("heating_kw"), " kW") or "—"}</td>'
                         f'<td>{num(p.get("seer")) or "—"}</td><td>{num(p.get("scop")) or "—"}</td>'
                         f'<td>{e(p.get("energy_class_cooling") or "—")}</td>'
                         f'<td>{e(p.get("indoor_noise_db") or "—")}</td>'
                         f'<td><button class="cmp-btn" type="button" data-cmp="{e(p["model"])}" aria-pressed="false">+ Összehasonlítás</button></td></tr>')
            first = ms[0]
            body = f"""<section class="page-head"><div class="wrap">
            {crumbs('../', [(name, cat_url(c)), (fam_hu(f), None)])}
            <div class="fam-head"><div><h1>{e(fam_hu(f))}</h1>
            <p class="lead">{len(ms)} modell{(' · teljesítmény: ' + ' / '.join(num(x) for x in caps) + ' kW') if caps else ''}</p>
            <p><a class="btn red" href="tel:{COMPANY['phone_href']}">Ajánlatkérés: {COMPANY['phone']}</a></p></div>
            <div class="fam-art">{visual('../', f, fam_hu(f), 'hero-img')}</div></div>
            </div></section>
            <section class="wrap section"><h2>Modellek</h2>
            <div class="table-scroll"><table class="spec">{head}{rows}</table></div>
            <div class="grid">{''.join(card('../', p) for p in ms)}</div>
            {feature_tabs()}
            {price_list('../', ms)}
            {dimensions(ms)}
            {accordion("Műszaki adatok — " + first["model"], spec_table(first), True)}
            {accordion("Funkciók", features(first))}
            <h2 class="center">Letölthető fájlok</h2>
            {accordion("Letöltések", downloads(first))}
            </section>"""
            write(fam_url(c, f), page("../", fam_hu(f),
                  f"{fam_hu(f)} Cooper&Hunter modellek, műszaki adatok és adatlapok.", body))

    for p in PRODUCTS:
        c = p["category"]
        siblings = [x for x in by_fam[(c, p["family"])] if x is not p][:4]
        lead_bits = [num(p.get("cooling_kw"), " kW hűtés"), num(p.get("heating_kw"), " kW fűtés"),
                     ("SEER " + num(p["seer"])) if p.get("seer") else None]
        hl = []
        if p.get("cooling_kw"): hl.append((num(p["cooling_kw"]) + " kW", "hűtőteljesítmény"))
        if p.get("heating_kw"): hl.append((num(p["heating_kw"]) + " kW", "fűtőteljesítmény"))
        if p.get("seer"): hl.append(("SEER " + num(p["seer"]), "hűtési hatékonyság"))
        if p.get("scop"): hl.append(("SCOP " + num(p["scop"]), "fűtési hatékonyság"))
        if p.get("energy_class_cooling"): hl.append((p["energy_class_cooling"], "energiaosztály"))
        if p.get("operating_range_heating"): hl.append((p["operating_range_heating"], "fűtési tartomány"))
        if p.get("indoor_noise_db"): hl.append((str(p["indoor_noise_db"]) + " dB(A)", "beltéri zaj"))
        if p.get("wifi") is True: hl.append(("Wi-Fi", "telefonos vezérlés"))
        hl_html = "".join(f'<div class="highlight"><strong>{e(v)}</strong><span>{e(k)}</span></div>' for v, k in hl[:6])
        tech_cards = [
          ("I-Action inverter", "A kompresszor nem kapcsol ki teljesen a célhőmérséklet elérésekor, hanem minimális fogyasztással tartja azt — egyenletes komfort, alacsonyabb számla."),
          ("I FEEL", "A távirányító érzékelője ott méri a hőmérsékletet, ahol Ön van, és ahhoz igazítja a működést."),
          ("CH 7-SKY levegőtisztítás", "Többféle szűrő kombinációja a tisztább beltéri levegőért, típustól függő szűrőkészlettel."),
          ("Intelligens leolvasztás", "Csak akkor és addig olvaszt, amikor valóban kell — fűtésben kevesebb energia vész el."),
        ]
        tech_html = "".join(f'<article class="tech-card"><p class="eyebrow">Technológia</p><h3>{e(t)}</h3><p>{e(d)}</p></article>' for t, d in tech_cards)
        body = f"""<section class="page-head"><div class="wrap">
        {crumbs('../', [(CATS[c][0], cat_url(c)), (p['family_hu'], fam_url(c, p['family'])), (p['model'], None)])}
        <p class="eyebrow">{e(p['family_hu'])}</p><h1>{e(p['model'])}</h1>
        <p class="lead">{' · '.join(x for x in lead_bits if x) or 'Műszaki adatok alább.'}</p>
        <p class="badges">{badges(p)}</p></div></section>
        <section class="wrap section"><div class="model-hero">
        <div class="model-art">{visual('../', p['family'], p['family_hu'], 'hero-img')}</div>
        <div><h2>Miért ezt válassza?</h2>
        <p>A {e(p['family_hu'])} család {e(p['model'])} modellje gyártói adatokkal, raktárról elérhető kivitelben. Árat és készletet rendelés után visszaigazolunk, telepítéssel is kérhető.</p>
        <div class="highlight-grid">{hl_html}</div>
        <div class="buy-box"><p class="price big">{price_txt(p)}</p>
        <label>Mennyiség <input type="number" min="1" max="99" value="1" data-qty="{e(p['model'])}"></label>
        <button class="btn red" type="button" data-cart="{e(p['model'])}">Kosárba</button>
        <a class="btn" href="../kosar.html">Kosár megtekintése</a>
        <p class="muted">Online fizetés egyelőre nincs; rendelés e-mailben, visszaigazolással.</p></div>
        <p><button class="cmp-btn big" type="button" data-cmp="{e(p['model'])}" aria-pressed="false">+ Hozzáadás az összehasonlításhoz</button></p>
        </div></div></section>
        <section class="finder"><div class="wrap finder-in">
        <div><h2>Megfelelő méret ez a modell?</h2><p>Adja meg a helyiség méretét, tájékoztató teljesítményt számolunk.</p></div>
        <form class="finder-form" id="finder">
          <label>Helyiség mérete (m²) <input type="number" id="room" min="5" max="300" placeholder="pl. 25"></label>
          <label>Használat <select id="use"><option value="1">Hűtés és fűtés</option><option value="0.9">Csak hűtés</option><option value="1.15">Erős napsütés / tetőtér</option></select></label>
          <button class="btn red" type="submit">Számolás</button>
          <p class="finder-out" id="finder-out" role="status"></p>
        </form></div></section>
        <section class="wrap section">{feature_tabs()}</section>
        <section class="wrap section">{price_list('../', by_fam[(c, p['family'])])}{dimensions([p])}</section>
        <section class="wrap section"><h2>Technológiák</h2><div class="tech-grid">{tech_html}</div></section>
        <section class="wrap section two-col"><div>
        {accordion("Funkciók", features(p), True)}
        <h2>Letölthető fájlok</h2>
        {accordion("Letöltések", downloads(p))}
        {accordion("Garancia és telepítés", "<p>A jótállási jegy szerint 36 hónap, a kompresszorra további 24 hónap, feltételekkel (évenkénti karbantartás, NKVH-regisztrált szerelő). A szakszerű telepítés a hatékony működés alapja — kérjen ajánlatot partnerünktől.</p>")}
        </div>
        <div><h2>Műszaki adatok</h2>{spec_table(p)}
        <p class="muted">A hiányzó érték azt jelenti, hogy a gyártói adatlap nem közli.</p>
        </div></section>
        {f'<section class="wrap section"><h2>További modellek a családból</h2><div class="grid">{"".join(card("../", x) for x in siblings)}</div></section>' if siblings else ''}
        <div class="sticky-cta"><a class="btn red" href="tel:{COMPANY['phone_href']}">Hívás</a>
        <button class="btn" type="button" data-cart="{e(p['model'])}">Kosárba</button></div>"""
        write(model_url(p), page("../", p["model"],
              f"{p['model']} ({p['family_hu']}) Cooper&Hunter: műszaki adatok, funkciók, adatlap.", body))

    # ---- kereső ----
    cat_opts = "".join(f'<option value="{c}">{e(n)}</option>' for c, (n, _) in CATS.items())
    body = f"""<section class="page-head"><div class="wrap">{crumbs('', [("Kereső", None)])}
    <h1>Kereső és összehasonlítás</h1>
    <p class="lead">Szűrje a {len(PRODUCTS)} modellt kategória, teljesítmény és hatékonyság szerint, és hasonlítson össze legfeljebb hármat.</p></div></section>
    <section class="wrap section">
     <form class="filters" id="filters">
      <label>Keresés <input type="search" id="q" placeholder="pl. CH-S09 vagy Arctic"></label>
      <label>Kategória <select id="cat"><option value="">Összes</option>{cat_opts}</select></label>
      <label>Hűtés legalább (kW) <input type="number" id="kwmin" step="0.1" min="0"></label>
      <label>Hűtés legfeljebb (kW) <input type="number" id="kwmax" step="0.1" min="0"></label>
      <label>SEER legalább <input type="number" id="seermin" step="0.1" min="0"></label>
      <label class="check"><input type="checkbox" id="wifi"> Csak Wi-Fi modellek</label>
      <label>Rendezés <select id="sort">
        <option value="rel">Relevancia</option><option value="kw-asc">Teljesítmény növekvő</option>
        <option value="kw-desc">Teljesítmény csökkenő</option><option value="seer-desc">SEER szerint</option>
        <option value="name">Modellkód szerint</option></select></label>
      <button class="btn ghost-dark" type="button" id="reset">Szűrők törlése</button>
     </form>
     <p id="count" class="meta" role="status" aria-live="polite"></p>
     <div id="osszehasonlitas"></div>
     <div id="compare" class="compare" hidden></div>
     <div id="results" class="grid"></div>
     <p class="center"><button class="btn" type="button" id="more" hidden>További modellek</button></p>
     <noscript><p>A keresőhöz JavaScript kell, de a <a href="index.html">kategóriák</a> anélkül is böngészhetők.</p></noscript>
    </section>"""
    write("kereso.html", page("", "Kereső és összehasonlítás",
          "Cooper&Hunter modellek keresése, szűrése és összehasonlítása.", body))


    # ---- webshop: kosár, pénztár, admin ----
    body = f"""<section class="page-head"><div class="wrap">{crumbs('', [("Kosár", None)])}
    <h1>Kosár</h1><p class="lead">Ellenőrizze a tételeket, majd adja le a rendelést. Árat és készletet visszaigazolunk.</p></div></section>
    <section class="wrap section"><div id="cart-box"></div>
    <p><a class="btn ghost-dark" href="kereso.html">Tovább vásárolok</a>
    <a class="btn red" href="penztar.html" id="to-checkout">Tovább a pénztárhoz</a></p></section>"""
    write("kosar.html", page("", "Kosár", "Cooper&Hunter kosár.", body))
    body = f"""<section class="page-head"><div class="wrap">{crumbs('', [("Kosár", "kosar.html"), ("Pénztár", None)])}
    <h1>Pénztár — rendelés leadása</h1>
    <p class="lead">Online fizetés egyelőre nincs: a rendelést e-mailben kapjuk meg, árat, készletet és telepítési időpontot visszaigazolunk.</p></div></section>
    <section class="wrap section two-col"><div><h2>Rendelés összesítő</h2><div id="cart-box"></div></div>
    <form id="checkout" class="checkout-form">
     <label>Név *<input name="name" required autocomplete="name"></label>
     <label>Telefon *<input name="phone" required autocomplete="tel" inputmode="tel"></label>
     <label>E-mail *<input name="email" type="email" required autocomplete="email"></label>
     <label>Cégnév (ha van)<input name="company" autocomplete="organization"></label>
     <label>Telepítés / szállítás címe<input name="address" autocomplete="street-address"></label>
     <label>Igényelt szolgáltatás<select name="service">
       <option>Készülék + telepítés</option><option>Csak készülék</option>
       <option>Helyszíni felmérés előbb</option><option>Ajánlatkérés</option></select></label>
     <label>Megjegyzés<textarea name="note" rows="4" placeholder="Helyiség mérete, emelet, határidő…"></textarea></label>
     <label class="check"><input type="checkbox" name="consent" required> Elfogadom, hogy a rendelésemmel kapcsolatban megkeressenek. *</label>
     <button class="btn red" type="submit">Rendelés elküldése e-mailben</button>
     <button class="btn ghost-dark" type="button" id="copy-order">Rendelés másolása</button>
     <p class="muted" id="checkout-msg" role="status"></p>
    </form></section>"""
    write("penztar.html", page("", "Pénztár", "Cooper&Hunter rendelés leadása.", body))
    admin_body = """<section class="wrap section admin">
    <h1>Admin — termékkezelés</h1>
    <p class="muted">Statikus oldalhoz készült szerkesztő: a módosítás a böngészőben történik, a végén JSON fájlokat exportál.
    Az exportált fájlokat a GitHub repó <code>data/</code> mappájába kell feltölteni (egy fájl = egy feltöltés), utána az oldal frissül.
    Részletes leírás: <a href="https://github.com/balkanlights/Cooper-Hunter/blob/main/ADMIN.md">ADMIN.md</a></p>
    <div class="admin-tabs" role="tablist">
      <button data-tab="products" aria-selected="true">Termékek és árak</button>
      <button data-tab="families" aria-selected="false">Családok és képek</button>
      <button data-tab="settings" aria-selected="false">Kapcsolat</button>
      <button data-tab="export" aria-selected="false">Export / import</button>
    </div>
    <div data-pane="products">
      <p><input type="search" id="a-q" placeholder="Keresés modellre, családra…" style="min-width:280px">
      <button class="btn small" id="a-add" type="button">+ Új termék</button>
      <span class="muted" id="a-count"></span></p>
      <div class="table-scroll"><table class="spec" id="a-table"></table></div>
      <div id="a-editor"></div>
    </div>
    <div data-pane="families" hidden><div id="a-families"></div></div>
    <div data-pane="settings" hidden><form id="a-settings" class="checkout-form"></form></div>
    <div data-pane="export" hidden>
      <p>Letöltés, majd feltöltés a repó <code>data/</code> mappájába ugyanazzal a névvel:</p>
      <p><button class="btn" id="x-products" type="button">products.json</button>
      <button class="btn" id="x-settings" type="button">settings.json</button>
      <button class="btn" id="x-images" type="button">image-overrides.json</button></p>
      <p>Import meglévő fájlból: <input type="file" id="a-import" accept=".json"></p>
      <p class="muted">A nem mentett módosítás a böngésző helyi tárában megmarad ezen a gépen.</p>
    </div></section>"""
    write("admin.html", page("", "Admin", "Termékkezelő admin.", admin_body)
          .replace("</body>", '<link rel="stylesheet" href="assets/admin.css"><script src="assets/admin.js" defer></script></body>'))

    # ---- kapcsolat ----
    partner_cards = "".join(
      f'<article class="card"><div class="card-body"><h3>{e(city)}</h3><p>{e(addr)}<br>'
      f'<a href="tel:{re.sub(r"[^+0-9]", "", phone.split("·")[0])}">{e(phone)}</a><br>'
      f'<a href="mailto:{e(mail)}">{e(mail)}</a></p></div></article>'
      for city, addr, phone, mail in PARTNERS)
    body = f"""<section class="page-head"><div class="wrap">{crumbs('', [("Kapcsolat", None)])}
    <h1>Kapcsolat</h1><p class="lead">{COMPANY['name']} — Cooper&amp;Hunter készülékek raktárról, országos partnerhálózattal.</p>
    <p><a class="btn red" href="tel:{COMPANY['phone_href']}">{COMPANY['phone']}</a>
    <a class="btn ghost" href="mailto:{COMPANY['email']}">{COMPANY['email']}</a></p></div></section>
    <section class="wrap section"><h2>Központ és partnereink</h2>
    <p class="muted">Ajánlatkéréskor adja meg a modell kódját — minden termékoldalon megtalálja. Nyitvatartásról és készletről telefonon érdeklődjön.</p>
    <div class="grid">{partner_cards}</div></section>"""
    write("kapcsolat.html", page("", "Kapcsolat",
          "CH-Klíma Magyarország Kft. elérhetőségei és partnerhálózata.", body))
    write("404.html", page("", "Az oldal nem található", "Az oldal nem létezik.",
        '<section class="wrap section"><h1>Az oldal nem található</h1>'
        '<p><a class="btn red" href="index.html">Vissza a főoldalra</a> '
        '<a class="btn" href="kereso.html">Kereső</a></p></section>'))

    n = len(list(SITE.rglob("*.html")))
    print(f"OK: {n} oldal, {len(PRODUCTS)} modell, képek: {'be' if USE_PRODUCT_IMAGES else 'ki'}")

if __name__ == "__main__":
    build()
