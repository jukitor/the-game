---
name: spelmotor
description: Spelmotorn för svenska text- och klickäventyr i det här repot (Grand Harbor 1947, Mopsen som försvann, Papegojan som visste för mycket, Borgmästarens långkalsonger). Använd den när du ska skapa ett nytt äventyr, ändra eller rätta ett befintligt (rum, föremål, regler, samtal, ledtrådar, bilder, ljud), ändra själva motorn (motor/motor.js, motor.css, verktyg), testa ett äventyr, eller publicera på GitHub Pages eller som Claude-artefakt. Triggers: äventyr, textäventyr, klickspel, peka och klicka, spelmotor, aventyr.js, pixelbild, klickytor, samtal, ledtrådar, Grand Harbor, detektiven, adventure game engine.
---

# Spelmotorn för äventyr

Repot innehåller en generisk spelmotor för svenska äventyrsspel i 80-talsanda (Magnetic Scrolls) och flera äventyr som använder den. Allt är vanlig JavaScript och Python, utan byggsystem eller beroenden i webbläsaren.

**Läs alltid `README.md` i repots rot innan du ändrar något.** Den är handboken för konfigurationsformatet (rum, föremål, regler, villkor, handlingar, samtal, klickläget, ljud, bilder). Den här skillen sammanfattar hur allt hänger ihop, arbetsflödet och lärdomarna från de äventyr som redan finns.

## Struktur

```
motor/motor.js, motor.css       motorn, gemensam för alla äventyr
motor/verktyg/bygg.py           bygger data.js, index.html och spel.html för ett äventyr (eller alla)
motor/verktyg/pixelbild.py      pixelbilder: Duk, palett (16 färger), dithering, typsnitt, klickytor, animationer
motor/verktyg/ljudverktyg.py    ljud: MIDI + FluidSynth, signalbehandling, espeak-röster, slingor, mp3
motor/verktyg/test/             allmänna tester (se Testning)
aventyr/<namn>/aventyr.js       äventyrets konfiguration (window.AVENTYR) – allt innehåll och all spellogik
aventyr/<namn>/bilder/          PNG + bilddata.json (animationer och klickytor), genereras av verktyg/rita_bilder.py
aventyr/<namn>/ljud/            mp3 + slingor.json + texttider.json, genereras av verktyg/skapa_ljud.py
aventyr/<namn>/verktyg/         äventyrets egna skript: rita_bilder.py, skapa_ljud.py, klicktest.js m.m.
aventyr/<namn>/data.js, index.html, spel.html   genereras av bygg.py, redigeras aldrig för hand
labb/                           en gammal experimentkopia med egen motor; används inte längre
```

Äventyren just nu:

| Mapp | Vad | Läge |
|---|---|---|
| `mopsen` | Mopsen som försvann (fall 1) | text |
| `mopsen-klick` | samma fall | klick |
| `papegojan` | Papegojan som visste för mycket (fall 2) | klick |
| `papegojan-text` | samma fall, **genererad** från `papegojan` med `aventyr/papegojan/verktyg/gor_textversion.py` | text |
| `kalsongerna` | Borgmästarens långkalsonger (fall 3), störst, med samtal | klick |

Äventyr kan låna från varandra: `ljudmapp` (en mapp eller en lista, de egna ljuden i `ljud/` går först) och `bildmapp`. Bildskript kan importera tidigare äventyrs ritfunktioner och rita ändringar ovanpå (se `aventyr/kalsongerna/verktyg/rita_bilder.py`).

## Hur motorn fungerar (kort)

- `motor.js` är en enda funktion, `startaSpelmotorn()`, som startar vid DOMContentLoaded och läser `window.AVENTYR` (konfigurationen) och `window.AVENTYRSDATA` (genererad data).
- **Ordtolkaren** gör om en rad till verb, objekt och mottagare. Verb på två ord går före ett ord. `hitta()` väljer föremålet med det längsta matchande namnet bland föremål *i närheten* (i rummet, burna, eller i en öppen behållare).
- **Regler** (`A.regler`) prövas i ordning. Den första som passar verb, objekt, mottagare och villkor (`om`) ersätter standardsvaret. `nar: "efter"` körs efter. Reglernas **ordning är viktig**: lägg specifika regler före allmänna.
- **Passager** (`rum.passage`) körs när man försöker gå in i ett rum. `stopp: true` hindrar. Det är så alla spärrar byggs.
- **Klickläget** (`lage: "klick"`) har inget inmatningsfält. Ett tryck i bilden ger en meny med allmänna verb, och varje val blir ett vanligt textkommando som går genom ordtolkaren och reglerna. Det finns alltså ingen separat klicklogik: allt styrs av samma regler.
- **Samtal** (`A.samtal`) är träd av noder med svarsknappar som visas direkt efter texten. `val: "nod"` lånar en annan nods svar. Det används för frågemenyer, så att det inte behövs något "Något mer?"-steg. `engang` tar bort en fråga när den har ställts.
- **Tillståndet** (`S`) sparas automatiskt i localStorage efter varje drag (`<id>-pagar`). Spara/Ladda är en separat sparning. Ändrar du ett äventyrs `id` tappar spelarna sina sparade spel.
- **Testkrokar** finns på `window.Spelmotor`: `skicka(text)` (som en spelare), `utfor(text)`, `samtal(id, nod)` och `tillstand` (S).

## Skapa ett nytt äventyr

1. **Planera först**: platser, utgångar, föremål, pusselkedja med flaggor och poäng, och ledtrådar för varje steg. Rita kedjan så att varje spärr har exakt en väg förbi, och så att man aldrig kan bli av med något nödvändigt eller låsa sig.
2. **Skapa `aventyr/<namn>/aventyr.js`.** Utgå från det närmaste befintliga äventyret. `kalsongerna` är mest komplett, med samtal, klick och många platser. Sätt ett unikt `id`.
3. **Rita bilderna** i `verktyg/rita_bilder.py` med `pixelbild.py` (se nedan). Kör skriptet. Det skriver PNG-filer och `bilder/bilddata.json`.
4. **Skapa ljud** i `verktyg/skapa_ljud.py`, eller låna med `ljudmapp`. Kör skriptet.
5. **Bygg**: `python3 motor/verktyg/bygg.py <namn>`.
6. **Testa** enligt checklistan nedan, och skriv ett genomspelningstest (`verktyg/klicktest.js`, kopiera från `aventyr/kalsongerna/verktyg/klicktest.js`).
7. **Lägg till en rad** i tabellen i rotens README och skriv `aventyr/<namn>/README.md`. README:n får inte avslöja lösningen.
8. **Committa, pusha och publicera** (se Publicering).

Stora äventyr: dela gärna upp bildritandet på flera parallella underagenter, en fil `scener_x.py` var med en dict `SCENER_X`. Ge dem en brief med format, stil, exakta klickytenamn och utgångar per bild. Se hur `rita_bilder.py` i `papegojan` och `kalsongerna` laddar `scener_*.py`.

## Bilder och klickytor

- Bilderna är 192×120 pixlar med 16 färger (`PALETT`). Använd `vgrad`, `ljus` och `radial` för dithering och ljus. Paletten saknar lila; ett schackraster av rosa och mörkblått ger det närmaste.
- **Klickytor**: allt som ritas inuti `with d.yta("id"):` blir klickytan `id`. Klickytans namn **måste vara föremålets id** i `aventyr.js`, eller `utgang:<riktning>` (n, s, ö, v, upp, ner, in, ut). `d.markera("id", x0, y0, x1, y1)` lägger en rektangel. Senare ritat ligger överst. Ljus och skuggor räknas inte.
- **I klickläget måste varje utgång synas i bilden.** De som inte syns blir reservknappar under texten. Ett föremål kan vara en utgång med `utgang: "in"` (t.ex. en dörr), och då visar menyn "Gå in".
- Gör klickytor minst cirka 10×10 px, så att de går att träffa med fingret. Kontrollera att ytor inte täcker varandra så att något blir oklickbart (det hände räkningarna på kontoret).
- **Tillstånd** (en dörr öppen/stängd, ett föremål taget): animation med `slinga: 1` i SCENER, och rummet väljer ruta med `animationer: { namn: [{ om, ram: 1 }, { ram: 0 }] }`. Klickytan kommer från grundbilden. Ett föremål som inte längre finns i rummet går inte att klicka, även om ytan finns kvar.
- `TYPSNITT` saknar bland annat Å, Ä, Ö, X, J och flera siffror. Rita egna glyfer i äventyrets fil, som `scener_*.py` i `papegojan` och `kalsongerna` gör.
- **Bild och text måste stämma.** Efter att du har ritat: jämför varje bild med rummets beskrivning, kortBeskrivning, föremålens texter och samtalen (antal, färger, skyltar, kön och utseende på personer, var utgångar ligger). Det har varit den vanligaste felkällan. En bra metod är underagenter som förstorar bilderna 4x och rapporterar motsägelser.

## Texter, regler och samtal: lärdomar

- Skriv på svenska, med noirhumor. Föremålen behöver `namn` (synonymer; det andra namnet används i menyer om `klicknamn` saknas), `kort` och `beskrivning`. Stämningsföremål ska vara `fast: true`.
- **Namnkrockar**: två föremål i samma rum får inte dela det längsta matchande namnet. Sätt `klicknamn` (t.ex. "urmakarens brandstege") när namn kan förväxlas. `kontroll.js` hittar krockarna.
- **JavaScript-fällor**: samma nyckel två gånger i ett objekt (t.ex. `inteFlagga` två gånger i ett `om`) gör att den sista vinner tyst. Använd listor (`inteFlagga: ["a", "b"]`). Okända villkorsnycklar ger alltid false.
- **Varje flagga som läses måste sättas någonstans.** Poängnycklar (`poang: "x"`) är *inte* flaggor, så sätt `satt: "x"` också om ledtrådar eller regler läser `flagga: "x"`. `kontroll.js` varnar för flaggor som aldrig sätts.
- **Ledtrådar** (`ledtradar`): den första vars villkor stämmer visas. Ha en för varje steg i kedjan. Lägg ledtrådar om extrapoäng *före* den sista "lämna tillbaka/avsluta"-ledtråden, annars visas de aldrig.
- **Samtal**: ge alltid ett sätt att avsluta, och låt viktiga svar sätta flaggor (för ledtrådar och för andra samtal). Använd `om` på svar som kräver att spelaren vet något. Använd `val: "nod"` och `engang` för frågemenyer. Tänk på att spelaren kan prata med samma person flera gånger, i olika ordning.
- **Klickversion och textversion**: texter som säger "Skriv …" eller "Tryck …" måste passa läget. Motorn byter `<namn>` mot `<namn>Klick` i klickläget, utom när äventyret självt har satt `<namn>`. En textversion av ett klickäventyr genereras bäst med ett skript (se `gor_textversion.py`). Lägg då till regler för naturliga formuleringar (köp, täck, haka ner) som klickmenyerna aldrig ger.

## Testning (gör alltid detta före publicering)

```
node motor/verktyg/test/kontroll.js <namn>        # statiskt: klickytor, namnkrockar, utgångar, samtal, villkor, flaggor
node aventyr/<namn>/verktyg/klicktest.js           # spelar hela spelet till full poäng med bara tryck (iPhone-simulering)
node motor/verktyg/test/svep.js <namn>             # alla menyverb på alla klickbara saker, letar konstiga svar
node motor/verktyg/test/samtal.js <namn>           # varje samtalsnod och varje svar, med och utan förkunskaper
node motor/verktyg/test/apa.js <namn> 8 600        # slumpspel med tusentals tryck (klickäventyr)
```

- `svep.js` rapporterar ofta lyckokakan som "Det ser du inte här". Det beror på att svepet själv har ätit upp den och är inget fel.
- Skriv också ett test som gör saker **i fel ordning**: varje spärr ska hålla, man ska kunna svara fel och försöka igen, och viktiga föremål ska inte gå att förlora. Se de testade fallen i historiken för `kalsongerna`.
- Testa **ledtrådarna** genom att spela igenom och be om en ledtråd efter varje steg. De ska alltid peka framåt.
- Testa **mobillayouten** på en liten skärm (iPhone SE i Playwright): samtal, långa titlar på startskärmen och textytans storlek.
- Ljud går inte att lyssna på här. Säg det till användaren när ljud har ändrats.

## Ändra motorn

- En ändring i `motor/` påverkar **alla** äventyr. Bygg alla (`python3 motor/verktyg/bygg.py` utan argument) och kör genomspelningstesterna för alla: `aventyr/*/verktyg/klicktest.js` och `aventyr/papegojan/verktyg/texttest.js`. Textäventyret `mopsen` ska ge samma utskrift som förut.
- `index.html` laddar motorn med versionsnummer (`?v=<hash>`) som `bygg.py` räknar ut, så **kör alltid `bygg.py` innan du pushar**. Annars visar GitHub Pages en gammal motor från cachen.
- Nya konfigurationsmöjligheter ska dokumenteras i rotens README, och gärna en testkrok i `window.Spelmotor`.

## Publicering

- **GitHub Pages**: repot `jukitor/the-game` publiceras från `main`. Ett äventyr finns på `https://jukitor.github.io/the-game/aventyr/<namn>/`. Användaren har låtit Claude pusha direkt till `main`. Kontrollera att `git status` är ren efteråt; testskärmbilder ska inte hamna i repot.
- **Claude-artefakt**: publicera `aventyr/<namn>/spel.html` (motor, äventyr och data inbakade) med en `files`-karta för `bilder/*` och `ljud/*.mp3`. Lånade ljud kopieras från ett annat äventyrs artefakt med `{ "artifact": "<url>", "path": "ljud/x.mp3" }`. Vid uppdatering publiceras samma `file_path` igen, och bara ändrade bilder behöver skickas. Befintliga artefakter: Mopsen (text) https://claude.ai/artifact/SyjakLUP4n8DsE41QwxvaU, Mopsen (klick) https://claude.ai/artifact/WFRCQSbbSJSw4pyNcQSLw6, Papegojan https://claude.ai/artifact/BVd8QunS8QvXKQWLCuSUxC, Papegojan (text) https://claude.ai/artifact/HJXQj9zmgdeckuSjjMwp1q, Kalsongerna https://claude.ai/artifact/6GLsxzKuF54xzaTjXNZSpN. Efter en motorändring ska alla publiceras om.

## Spoilers

Användaren spelar själv äventyren. När du bygger ett nytt fall: avslöja inte lösningen i chatten, i commit-meddelanden eller i README. Lösningen finns bara i `aventyr.js` och testerna, och README ska varna för det.

## Verktyg som behövs

```
sudo apt install fluidsynth sox espeak-ng ffmpeg
pip install pillow numpy scipy mido
```

Playwright och Chromium används av testerna. Ljudbanken GeneralUser GS hämtas automatiskt till `.ljudcache/`.
