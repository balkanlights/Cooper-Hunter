# Cooper & Hunter — strona katalogowa

Statyczna strona katalogowa Cooper & Hunter (klimatyzatory, pompy ciepła, HRV,
klimakonwektory, sterowanie), zbudowana bez frameworka i bez Lovable.
Dane techniczne: karty katalogowe producenta (cooperhunter.pl), ceny netto
z cennika 2026/2027 tam, gdzie podano.

## Struktura

- `index.html` — strona główna
- `kategorie/` — 9 kategorii, każda z rozwijaną listą rodzin i modeli
- `rodziny/` — 63 rodziny, tabela modeli + sekcje rozwijane
  (Dane techniczne / Funkcje / Do pobrania)
- `modele/` — 226 modeli, pełne dane techniczne
- `rozwiazania/` — rozwiązania dla domu, mieszkania, hotelu, lokalu, dużych obiektów
- `szukaj.html` — wyszukiwarka z filtrami i porównywarką (maks. 3 modele)
- `assets/` — CSS i JS (dropdowny, accordiony, menu mobilne, wyszukiwarka)
- `data/products.json` — dane katalogu używane przez wyszukiwarkę

Menu główne: „Produkty” rozwija mega-menu z kategoriami i rodzinami,
„Rozwiązania” rozwija listę zastosowań. Na telefonie menu działa jako
accordion. Wszystko obsługiwane też z klawiatury (Escape zamyka).

## Uruchomienie lokalnie

```bash
cd site
python3 -m http.server 8000
# otwórz http://localhost:8000
```

Uwaga: wyszukiwarka wczytuje `data/products.json`, więc otwieranie plików
bezpośrednio z dysku (`file://`) może ją zablokować — użyj serwera jak wyżej.

## Publikacja na GitHub Pages

1. Wgraj zawartość folderu `site/` do repozytorium (np. `cooper-hunter`).
2. W repozytorium: **Settings → Pages → Source: Deploy from a branch**,
   branch `main`, folder `/ (root)`.
3. Po chwili strona będzie dostępna pod
   `https://<uzytkownik>.github.io/<repo>/`.

Wszystkie linki są względne, więc strona działa też w podkatalogu
i na własnej domenie (plik `CNAME` w katalogu głównym).

## Aktualizacja danych

Dane źródłowe leżą w `../data/products.json`. Po ich zmianie przebuduj stronę:

```bash
cd ..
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
