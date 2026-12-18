# Cooper & Hunter — strona katalogowa

Statyczna strona katalogowa Cooper & Hunter (klimatyzatory, pompy ciepła, HRV,
klimakonwektory, sterowanie), zbudowana bez frameworka i bez Lovable.
Dane techniczne: karty katalogowe producenta (cooperhunter.pl), ceny netto
z cennika 2026/2027 tam, gdzie podano.

**Strona na żywo:** https://balkanlights.github.io/Cooper-Hunter/

## Struktura repozytorium

- `site/` — gotowa strona (307 stron): strona główna, 9 kategorii,
  63 rodziny, 226 modeli, rozwiązania, wyszukiwarka z filtrami
  i porównywarką (maks. 3 modele), kontakt, 404
- `data/` — dane źródłowe katalogu (`products.json`, `products.csv`,
  pliki per kategoria)
- `build.py` — generator strony z danych
- `design-jegyzet.md` — notatki o identyfikacji wizualnej i menu

Menu główne: „Produkty” rozwija mega-menu z kategoriami i rodzinami,
„Rozwiązania” rozwija listę zastosowań. Strony kategorii, rodzin i modeli
mają sekcje rozwijane (Dane techniczne / Funkcje / Do pobrania).
Na telefonie menu działa jako accordion. Wszystko obsługiwane też
z klawiatury (Escape zamyka).

## Uruchomienie lokalnie

```bash
cd site
python3 -m http.server 8000
# otwórz http://localhost:8000
```

Uwaga: wyszukiwarka wczytuje `data/products.json`, więc otwieranie plików
bezpośrednio z dysku (`file://`) może ją zablokować — użyj serwera jak wyżej.

## Publikacja na GitHub Pages

Strona publikuje się automatycznie przez GitHub Actions
(`.github/workflows/pages.yml`) przy każdym pushu na `main`:
workflow wgrywa zawartość folderu `site/` jako artefakt Pages.

Jednorazowe włączenie w repozytorium:
**Settings → Pages → Source: GitHub Actions**.

Alternatywnie działa też **Settings → Pages → Source: Deploy from a branch →
main / (root)**: plik `index.html` w głównym folderze przekierowuje wtedy
z adresu głównego do `site/`, więc adres na żywo pozostaje ten sam.

Wszystkie linki są względne, więc strona działa też na własnej domenie
(plik `CNAME` w folderze `site/`).

## Aktualizacja danych

Dane źródłowe leżą w `data/products.json`. Po ich zmianie przebuduj stronę:

```bash
python3 build.py
```

Generator nadpisuje pliki HTML w `site/` i kopiuje aktualne dane do
`site/data/products.json`. Brakujące wartości w danych są pomijane na stronie,
nigdy nie są zgadywane.

## Uwagi

- Zdjęcia produktów nie są kopiowane — strona używa własnych, neutralnych
  ilustracji. Po uzyskaniu zgody dystrybutora można podmienić je na
  zdjęcia producenta.
- Linki „Karta katalogowa (PDF)” prowadzą do kart na cooperhunter.pl.
- Dane kontaktowe na stronie Kontakt wymagają uzupełnienia
  (nazwa firmy, telefon, e-mail).
