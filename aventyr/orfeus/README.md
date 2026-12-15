# Orfeusakten / The Orpheus File

Ett spionäventyr i klickläget, på svenska och engelska.

London, januari 1963, den kallaste vintern i mannaminne. Tre kurirer har försvunnit i Östberlin, och någon på Departmentet vet varför. Du är Calloway, analytiker och en gång Hugh Merrions bästa elev, och ett vykort från en gammal vän är början på något som slutar i Berlin.

Spelet har inspirerats av John le Carrés romaner om George Smiley och av klassiska spionfilmer från kalla kriget: hemliga akter, chiffer, igenkänningsfraser, gömställen, kritstreck och gränsövergångar. Tonen är allvarlig och stämningsfull, inte humoristisk som i deckarfallen.

**Spela:** [jukitor.github.io/the-game/aventyr/orfeus](https://jukitor.github.io/the-game/aventyr/orfeus/)

Tryck på saker i bilden för att se vad du kan göra med dem. Det du bär visas under texten. Språket väljs på startskärmen eller i menyn. Under MENY finns också ledtrådar om du kör fast.

## Filer

```
aventyr.js            spelets logik: platser, föremål, regler, samtal, ledtrådar, ljud
text/sv.js, en.js     alla texter på svenska och engelska
bilder/               fotobilder renderade med Blender, lager och klickkartor (bilddata.json)
ljud/                 musik, miljöljud och effekter
verktyg/
  scener_*.py         3D-scenerna, byggda med motor/verktyg/foto.py
  rendera.py          renderar scenerna: <venv>/bin/python verktyg/rendera.py [scen ...] [--snabb]
  skapa_ljud.py       skapar ljuden: python3 verktyg/skapa_ljud.py
  klicktest.js        spelar igenom hela spelet med tryck: node verktyg/klicktest.js [sv|en]
  texttest.js         spelar igenom hela spelet med textkommandon, på båda språken
```

Bygg efter ändringar: `python3 motor/verktyg/bygg.py orfeus` i repots rot.

**Varning:** `aventyr.js`, språkfilerna och testerna innehåller lösningen. Läs dem inte om du vill spela själv.
