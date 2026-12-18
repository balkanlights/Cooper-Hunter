# Cooper & Hunter (cooperhunter.pl) — design-jegyzet

Forrás: https://cooperhunter.pl (megnézve 2026-12-18), gyártói katalógus és árlista PDF-ek.
Cél: az új, saját GitHubon épülő oldal arculatilag egyezzen, szövegek másolása nélkül.

## Arculat
- Logó: „CH” monogram, a C kék, a H piros, alatta „Cooper & Hunter” felirat kék/piros, „COMFORT INNOVATIONS” szlogen ritkított nagybetűkkel.
- Színek: mély sötétkék (navy) alap, piros akcentus, fehér felületek. A lengyel promóciós anyagok sötétkék hátteret használnak piros-fehér elemekkel.
- Hangulat: műszaki, prémium, „amerikai HVAC márka” pozicionálás; nagy termékfotók beltéri egységekről világos enteriőrben.

## Oldalszerkezet (cooperhunter.pl)
- Főoldal: megoldás-blokkok felhasználási terület szerint (otthon, lakás, hotel, üzlethelyiség, nagy objektum), nagy képekkel, rövid leírással, „Zobacz więcej” (Tudj meg többet) linkekkel. Útvonal: /rozwiazania-dla-ciebie/dla-domu stb.
- Termékkategóriák az árlista/katalógus alapján:
  - Klimatyzatory pokojowe (lakossági split): Veyron, Vital Plus, Daytona 2, Arctic Plus, Nature, Supreme Continental 2, Supreme, Konsole 2, mobil
  - Free-Match (multi split): beltéri családok + kültéri egységek, Multi Split Water Heating
  - Klimatyzatory komercyjne (kereskedelmi LCAC): Kasetonowe 2, Kanałowe 2, Przypodłogowo-podsufitowe 2, Agregaty do central + AHU Kit
  - Centrale wentylacyjne HRV: K2/(A)K4, KDC2, elektromos fűtő
  - Rekuperatory ścienne (fali hővisszanyerők)
  - Oczyszczacze powietrza (légtisztítók)
  - Pompy ciepła monoblok: Ecopower PRO R290, Hyperpower R290, Ecopower R290, Evipower Premium R32
  - Klimakonwektory (fan-coil): ścienne, przypodłogowe, kasetonowe K2, kanałowe
  - Sterowanie (vezérlés)
- Termékoldal/adatlap: családonként „karta” PDF a /storage/files/ alatt, műszaki táblával (modell, teljesítmény, SEER/SCOP, méretek, zaj, funkcióikonok), garanciajelvény (5/6/7 év telepítői szint szerint), Wi-Fi és R32 jelölés, működési tartomány kiemelve.
- Katalógus: „KATALOG PRODUKTÓW 2026”, árlista: „CENNIK URZĄDZEŃ 2026/2027” (érvényes 2026-11-15-től), nettó PLN árakkal.
- Kiemelt üzenetek: 5 év garancia (telepítői programmal 6–7 év), fűtés akár -25/-30 °C-ig egyes családoknál, Wi-Fi vezérlés, CH7-SKY technológia jelölés.

## Új oldal javasolt felépítése (saját kód, GitHub)
- Fejléc: CH logó, menü kategóriák szerint, kereső modellkódra, kapcsolati CTA.
- Főoldal: hero sötétkék alapon termékfotóval, megoldás-blokkok, kiemelt családok, garancia sáv.
- Kategóriaoldal: család-kártyák képpel, teljesítménytartománnyal, fő paraméterekkel.
- Családoldal: modellválasztó táblázat (teljesítmény, SEER/SCOP, energiaosztály, zaj, méretek), adatlap PDF letöltés, funkcióikonok, ár (ha nyilvános marad).
- Adatforrás: data/products.json ebben a mappában; statikus generálás, nincs Lovable-függőség.
- Nyelv: lengyel (a forrásoldal nyelve), magyar változat később ugyanabból az adatból.
- Képek: gyártói termékfotók használatához a forgalmazó engedélye kell; addig helyőrző vagy saját fotó.

## Menürendszer és lenyíló elemek
Tamás jelzése: sok a lenyíló menü az oldalakon belül — az új oldalon ugyanígy kell működniük.

- Főmenü: kategória-alapú lenyíló menü (dropdown/mega menu). Minden főkategória (lakossági split, Free-Match, kereskedelmi, hőszivattyú, HRV, légtisztító, fan-coil, vezérlés) lenyílva mutatja a termékcsaládokat, családonként külön oldalra linkelve.
- Megoldások menü: felhasználási terület szerint (otthon, lakás, hotel, üzlethelyiség, nagy objektum), útvonal /rozwiazania-dla-ciebie/... — ez is lenyíló.
- Termékcsalád-oldalakon accordion/lenyíló szekciók: műszaki adatok, funkciók, letöltések (adatlap, katalógus, tanúsítvány) gyakran lenyíló blokkokban vannak, nem egyszerre látszanak.
- Modellválasztás: családon belül teljesítmény/modellek közötti váltás, a műszaki tábla az adott modellhez igazodik.
- Mobilon: hamburger menü, kategóriák accordionként nyílnak, családok alatta.

Megvalósítási követelmény az új oldalon:
- Asztali nézetben hover/kattintásra nyíló kategória-dropdown családlistával, billentyűzettel is elérhetően (aria-expanded, Escape zár).
- Családoldalon accordion szekciók: „Dane techniczne” (műszaki adatok), „Funkcje” (funkciók), „Do pobrania” (letöltések) — alapból a műszaki adatok nyitva, a többi zárva, egy kattintásra nyílik.
- A lenyíló tartalom a HTML-ben legyen jelen (SEO és kereshetőség), csak vizuálisan összecsukva.
- Mobilon accordion menü, nagy érintési felülettel.

Korlát: a szöveges lekérés a lenyíló tartalmak egy részét nem mutatja; a műszaki adatok elsődleges forrása ezért a gyártói adatlap PDF-ek és az árlista, az accordion-tartalmat éles böngészős ellenőrzéssel kell véglegesíteni.

## Megjegyzés
A műszaki adatok tények, forrásuk a gyártói adatlapok; a marketing szövegeket saját megfogalmazásban kell írni.
