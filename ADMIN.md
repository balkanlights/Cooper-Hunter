# Admin és webshop — használati leírás

## Mi ez
Statikus webshop GitHub Pages-en: katalógus (226 modell), kosár, pénztár
rendelésleadással e-mailben, és böngészőben működő admin termékkezeléssel.
Online fizetés nincs bekötve — az külön lépés (fizetési szolgáltató,
szerződés, ÁSZF), engedély nélkül nem aktiválható.

## Admin használata (cégnek)
1. Nyissa meg az oldal `/admin.html` címét.
2. **Termékek és árak:** keresés, ár beírása táblázatban, Szerkesztés gombbal
   minden mező (család, kategória, teljesítmény, SEER/SCOP, adatlap),
   új termék, törlés.
3. **Családok és képek:** családonként saját fotó feltöltése.
4. **Kapcsolat:** cégnév, cím, telefon, e-mail.
5. **Export:** töltse le a módosított fájlt (`products.json`,
   `settings.json` vagy `image-overrides.json`), majd a GitHub repó
   `data/` mappájában töltse fel ugyanazzal a névvel (Add file → Upload
   files, egy fájl). Pár perc múlva az oldal frissül.
   A `products.json` és `settings.json` a következő újrageneráláskor
   (build.py) épül be teljesen; a kapcsolati telefon és a képek
   azonnal, generálás nélkül is frissülnek.

Árak: amíg nincs magyar árlista, a termékek „Ár: ajánlatkérésre"
felirattal mennek, a kosár és a rendelés így is működik. Ár beírása
után a modelloldalon és a keresőben megjelenik, a kosár összeget számol.

## Rendelés folyamata
Kosár (böngészőben tárolva) → Pénztár: név, telefon, e-mail kötelező,
cég/cím/szolgáltatás/megjegyzés opcionális → a rendelés kész e-mailként
nyílik meg info@chklima.hu címre, vagy vágólapra másolható.
Visszaigazolás (ár, készlet, telepítés) e-mailben/telefonon történik.

## Élesítéshez kell még
- Magyar katalógus/árlista → árak adminban vagy tömegesen products.json-ba.
- Melyik telefonszám a hivatalos (három szerepel a chklima.hu-n).
- Online fizetéshez: szolgáltatói szerződés + ÁSZF/adatkezelés + technikai bekötés.
- Rendelésfogadó e-mail folyamatos figyelése (info@chklima.hu).
