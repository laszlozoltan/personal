# Blog – így írj új bejegyzést

Minden bejegyzés nyelvenként egy szövegfájl ebben a `blog` mappában. A honlap magától megtalálja, listát nem kell frissíteni.
A látogató azt a nyelvi változatot látja, amelyik nyelvre a honlapot állította (HU/EN/RO).

1. GitHubon nyisd meg a `blog` mappát, majd **Add file → Create new file**.
2. A fájl neve: `ÉÉÉÉ-HH-NN-rovid-nev.NYELV.md`, például
   - `2026-12-10-gubacsok-telen.hu.md` (magyar)
   - `2026-12-10-gubacsok-telen.en.md` (angol)
   - `2026-12-10-gubacsok-telen.ro.md` (román)
   Az azonos dátumú és rövid nevű fájlok ugyanannak a bejegyzésnek a változatai. A dátum a bejegyzés fölé kerül; a legújabb van legfelül.
3. Az első sor a cím, kettőskereszttel: `# Gubacsok télen`
4. Utána jön a szöveg. Üres sor = új bekezdés. Hasznos jelölések:
   - `**félkövér**`, `*dőlt*` (fajnevekhez: `*Diplolepis rosae*`)
   - `## Alcím`
   - link: `[a szöveg](https://példa.hu)`
   - kép: `![képaláírás](images/gubacs.jpg)` – a képet előbb töltsd fel a `blog/images` mappába.
5. **Commit changes** – egy-két perc múlva megjelenik a honlap Blog oldalán.

**Fordítás:** elég egy nyelven megírni. Küldd el Claude-nak a szöveget (vagy írd meg neki a fájl nevét, ha már feltöltötted), és elkészíti a másik két nyelvi változat fájljait feltöltésre.
Amíg egy nyelvi változat hiányzik, a látogató a meglévőt látja, egy rövid megjegyzéssel.

Az első kép a bejegyzés kis képe lesz a listában, az első bekezdés pedig a rövid kivonat.
