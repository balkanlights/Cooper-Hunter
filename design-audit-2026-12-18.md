# Cooper & Hunter oldal — design-audit és átdolgozás (2026-12-18)

Források: https://cooperhunter.pl (gyártói, lengyel), https://chklima.hu (CH-Klíma Magyarország Kft.).
Részletes cég-audit: `chklima-audit.md`. Képek eredete: `images.json`.

## Mit mutat a lengyel gyártói oldal
- Fehér, levegős felület, mély sötétkék + piros arculat, CH monogram, „COMFORT INNOVATIONS”.
- Főoldal: nagy hero üzenet, konfigurátor-belépők (hőszivattyú- és klímaválasztó),
  megoldás-blokkok, technológiák (I-Action, intelligens leolvasztás, I FEEL, CH 7-SKY),
  márkaszámok (23 év, 10 millió ügyfél, 50 ország), „leggyakrabban választott termékek”
  kártyák családnévvel, rövid ígérettel és teljesítménylistával (pl. 2,70 / 3,51 / 5,20 / 7,10 kW).
- Garanciaüzenet kiemelve (akár 5 év, telepítői szint szerint 5–7 év Lengyelországban).
- Termékoldalak accordion szekciókkal, adatlap PDF-ekkel, funkcióikonokkal.

## Miben tért el a korábbi oldalunk
- Lengyel nyelvű volt, lengyel URL-ekkel, PLN nettó árakkal — magyar cégnek használhatatlan.
- Sötétkék fejléc és hero, semleges SVG-illusztráció minden kártyán, termékfotó nélkül.
- Nem volt fejléc-kereső, méretező/konfigurátor, márkaszámok, technológia-szekció,
  partnerlista, mobil ragadós hívás-sáv; az összehasonlítás csak a keresőoldalon élt.
- A Kontakt oldal üres volt (nincs cégadat).

## Döntés: magyar felület
A chklima.hu magyar cég (CH-Klíma Magyarország Kft., Budapest, Bogáncs utca 1–3.),
magyar partnerhálózattal és magyar árakkal, ezért az új oldal magyar nyelvű,
magyar URL-ekkel. A lengyel nettó PLN árakat kivettük (félrevezető lenne);
ár helyett ajánlatkérés van, amíg a magyar katalógus/árlista meg nem érkezik.

## Mi változott
- Design: fehér fejléc piros aláhúzással, sötétkék információs sáv telefonszámmal,
  világos hero nagy termékfotóval és keresővel, kártyák fotóval, jelvényekkel
  (energiaosztály, Wi-Fi, hűtőközeg), teljesítménylistás család-kártyák.
- UX: fejléc-kereső minden oldalon; mega-dropdown 9 kategóriával és családlistákkal;
  megoldások lenyíló; mobil accordion menü + hívás gomb; morzsamenü;
  méretező (m² → kW → szűrt modellista); kereső URL-paraméterekkel, Wi-Fi szűrővel,
  rendezéssel, „további modellek” lapozással; összehasonlítás max 3 modell,
  minden oldalról elérhető, lebegő sávval, localStorage-ban megjegyezve;
  modelloldalon ragadós mobil CTA (hívás / ajánlatkérés e-mailben);
  akadálymentesség: skip link, aria-expanded, Escape, fókuszjelölés,
  prefers-reduced-motion, 44 px körüli érintési felületek.
- Tartalom: technológiák accordion saját megfogalmazásban, márkaszámok,
  pontosított garancia (36 hónap + 24 hónap kompresszorra a jótállási jegy szerint,
  nem a marketing „5 év”), kapcsolat oldal a chklima.hu partnerlistájával.
- Képek: 11 családhoz valódi termékfotó (lásd images.json), a többihez saját illusztráció.
  Kapcsoló: `USE_PRODUCT_IMAGES` a build.py-ban.

## Ellenőrzés
- `python3 build.py` → 307 oldal, 226 modell.
- Belső linkellenőrzés: 0 törött link. JS szintaxis rendben.
- Helyi szerveren főoldal, kereső, kapcsolat, kategória, család, modell,
  JSON és kép: mind 200.
- Élő böngészős vizuális ellenőrzés nem történt (nincs böngésző ebben a környezetben),
  publikálás előtt érdemes mobilon is ránézni.

## Nyitott kérdések Tamásnak / a cégnek
1. Magyar katalógus és árlista: forint árak, magyar kínálat (a 226 modell lengyel kínálat;
   a magyar választék szűkebb lehet), telepítési árak.
2. Három telefonszám szerepel a chklima.hu-n és dokumentumaiban
   (+36 70 572 5214, +36 30 010 7752, +36 30 010 7754) — melyik a hivatalos?
   Az oldalon most a láblécben szereplő +36 30 010 7752 van.
3. Fotóengedély a gyártótól írásban (néhány fotó más forgalmazótól származik).
4. GitHub feltöltés jóváhagyása (balkanlights/Cooper-Hunter), utána Pages élesítés.
