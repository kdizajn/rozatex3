cat << 'EOF' > ~/projects/rozatex3/AGENTS.md
# AGENTS.md — Projekat RozaTex (Predlog br. 3: Mekani roza prelaz)

## 1. Tehničko i hardversko okruženje
- **Hardver i OS:** Dell Inspiron N7010 (Intel Pentium P6000 bez AVX instrukcija, 6GB RAM, SSD), Linux Mint.
- **Framework:** Strogo **Astro 4** (`astro@^4.16.18 --save-exact`). NIKADA ne instalirati Astro 5/6 niti nativni `sharp` jer izazivaju `Illegal instruction (core dumped)` na P6000 procesoru.
- **Konfiguracija slika (`astro.config.mjs`):** Obavezno koristiti `image: { service: { entrypoint: 'astro/assets/services/noop' } }`.
- **Stilovi i animacije:** Isključivo čist, odvojen CSS fajl `public/styles/main.css` (bez Tailwind-a) povezan u `<head>` + `gsap` za suptilne animacije krojačkih ornamenata u uglovima sekcija pri skrolovanju.
- **Deployment:** GitHub + Cloudflare Workers Assets (`wrangler.jsonc` sa `"assets": { "directory": "./dist" }`).
- **Jezik i pravopis:** Srpski jezik (ekavica, latinica). Naziv brenda se uvek piše **RozaTex** (sa običnim „z“, bez kvačice).

## 2. Identitet brenda i podaci
- **Brend:** ROZATEX (Aleksandra Travica PR Proizvodnja tekstilnih proizvoda Rozatex Ruma).
- **Tradicija:** Više od 20 godina tekstilnog zanata — EST. 2004.
- **Materijali:** Isključivo 100% čist pamuk i pamuk sa likrom, bez sintetike; gramaže od 220g/m² do 400g/m².
- **Kontakt:** Telefon `064 643 0463`, Email `m43info@gmail.com`, Instagram `@roza.tex`, Facebook `rozatex.ruma`.
- **Strogo pravilo:** U footer-u i na sajtu NE prikazivati fizičku ulicu i broj (bez adrese/lokacije).

## 3. Dizajn pravac — Predlog br. 3 (Mekani roza prelaz)
- **Atmosfera i paleta:** Svetla, vazdušasta i nežna estetika sa blagim prelazima puder-roze i slonovača tonova (`#FDF9F8`, `#F7EAE9`, `#F2DFDD`), uz tamni kontrastni tekst (`#2B2325`) i diskretne bordure (`#E8D5D4`).
- **Tipografija:** Elegantan serif za naslove (`Cormorant Garamond` / `Playfair Display`) i čist sans-serif (`Plus Jakarta Sans`) za tehničke oznake gramaže i navigaciju.
- **Ukrasi:** Suptilni SVG krojački ornamenti u uglovima sekcija (šivaća mašina, makaze, konac, igla) u prigušenoj roza-sivoj nijansi (`opacity: 0.22`), animirani pomoću GSAP-a.
- **Postojeći resursi u projektu:**
  - Logo: `/images/logo-rozatex.webp` (originalni dvobojni monogram „R“).
  - Hero slika: `/images/hero-roza.jpg` (konvertovati u `/images/hero-roza.webp`).
  - Slike proizvoda: `/images/proizvodi/*.webp` (koristiti isključivo postojeće fajlove iz ovog foldera).
  - Katalog podataka: `src/data/products.json`.

## 4. Struktura naslovne strane (`src/pages/index.astro`)
1. **Header:** Monogram „R“ + ROZATEX, navigacija (`Maloprodaja`, `Veleprodaja`, `Vez i štampa`, `O nama`, `Kontakt`), pretraga i dugme za listu upita (korpu).
2. **Hero sekcija (preko cele širine):** Fotografija mekih roza i krem pamučnih rolni preko cele širine sa svetlim/prozračnim prelazom tako da centralno poravnati tamni serif naslov **„VIŠE OD 20 GODINA TEKSTILNOG ZANATA“**, oznake `100% ČIST PAMUK & LIKRA • BEZ SINTETIKE • EST. 2004` i link `ISTRAŽITE KOLEKCIJU →` budu savršeno čitljivi.
3. **Asortiman („Prirodni materijali, krojeni da traju“):** 4 asimetrične kartice u jednom redu (naizmenično tekst gore/slika dole): **MAJICE** (`220g/m²`), **DUKSEVI** (`380g/m²`), **TRENERKE** (`400g/m²`), **ROLKE** (`280g/m²`).
4. **Naši klijenti i partneri + Namenska i sportska proizvodnja:** Beskonačna pokretna traka (marquee) klijenata (`FK INĐIJA`, `OPŠTINA INĐIJA`, `DM ENTERIJER`, `SPORTSKI KLUBOVI`, `ŠKOLE I USTANOVE`) + pregled B2B programa sa postojećim slikama (Majice, Radna odela, Dresovi, Trenerke za trening, Paradne trenerke).
5. **Vez i štampa („Umetnost veza i preciznost štampe“):** Split sekcija sa tekstom levo i dve fotografije veza/štampe desno.
6. **Maloprodaja vs. Veleprodaja:** Dve uporedne kartice (B2C i B2B).
7. **Društvene mreže i Footer:** Traka objava za `@roza.tex` i `rozatex` + čist višestubični footer sa kontaktima i pravnim podacima (bez fizičke adrese).
8. **Katalog (`/katalog`):** Posebna stranica sa svim proizvodima iz `src/data/products.json`, filterima i korpom/listom za slanje upita na Viber/WhatsApp (`381646430463`) ili Email (`m43info@gmail.com`).
EOF

