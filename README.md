# C&H Klíma — Cooper&Hunter magyar katalógusoldal

Statikus katalógusoldal a CH-Klíma Magyarország Kft. számára, keretrendszer és
Lovable nélkül. Műszaki adatok: gyártói adatlapok (cooperhunter.pl), 231 modell,
9 kategória, 64 termékcsalád. Design és UX a lengyel gyártói oldal mintájára,
magyar felülettel.

**Élő oldal (Pages bekapcsolása után):** https://balkanlights.github.io/Cooper-Hunter/

## Szerkezet

- `site/` — kész oldal (316 oldal): főoldal méretezővel, 9 kategória, 64 család,
  231 modell, megoldások, kereső szűréssel és összehasonlítással (max. 3 modell),
  kapcsolat partnerlistával, 404
- `data/` — katalógus forrásadatok (`products.json`, `products.csv`, kategóriánkénti fájlok)
- `build.py` — oldal generátor az adatokból
- `assets/` — stílus és JavaScript forrás; `assets-src/` — termékfotók
- `images.json` — fotók eredete és engedélyállapota
- `design-audit-2026-12-18.md`, `chklima-audit.md`, `design-jegyzet.md` — auditok, jegyzetek

Menük: „Termékek” mega-dropdown kategóriákkal és családlistákkal, „Megoldások”
lenyíló, kategória/család/modell oldalon accordion szekciók (Műszaki adatok /
Funkciók / Letöltések / Garancia). Mobilon accordion menü, ragadós hívás-sáv.
Billentyűzettel is működik (Escape zár).

## Helyi futtatás

```bash
python3 build.py          # oldal újraépítése
cd site && python3 -m http.server 8000
# http://localhost:8000
```

A kereső `data/products.json`-t tölt be, ezért `file://` helyett helyi szervert használj.

## GitHub Pages

Settings → Pages → Source: **Deploy from a branch** → `main` / (root):
a gyökér `index.html` átirányít a `site/` mappára. GitHub Actions workflow-val
(`.github/workflows/pages.yml`) a `site/` mappa publikálható közvetlenül is.

## Képek

A `build.py` `USE_PRODUCT_IMAGES` kapcsolója szabályozza: bekapcsolva az
`assets-src/` fotói jelennek meg, kikapcsolva saját semleges illusztráció.
Saját fotóra csere: ugyanolyan nevű fájl az `assets-src/` mappába.
Éles használat előtt írásos gyártói engedély javasolt (lásd `images.json`).

## Árak

A lengyel nettó PLN árak szándékosan nem szerepelnek az oldalon.
Forint árak a magyar katalógus/árlista alapján kerülhetnek be az adatokba.
