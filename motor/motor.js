/* ==========================================================================
   SPELMOTORN
   En generisk motor för textäventyr på svenska med bilder, animationer, ljud
   och startskärm. Själva äventyret beskrivs i en konfiguration (window.AVENTYR)
   och genererad data (window.AVENTYRSDATA). Se README för formatet.
   ========================================================================== */
"use strict";
function startaSpelmotorn() {
const A = window.AVENTYR;
const D = window.AVENTYRSDATA || {};
if (!A) { document.body.textContent = "Inget äventyr hittades (window.AVENTYR saknas)."; return; }
if (A.tema) document.documentElement.dataset.theme = A.tema;   // "dark" eller "light": tvingar färgtemat

// ---------------------------------------------------------------------------
//  Språk. Ett äventyr kan finnas på flera språk (A.sprak = ["sv", "en"]). Texterna ligger då i
//  språkfiler (window.AVENTYRSTEXT[sprak]) och i aventyr.js skrivs "@nyckel" där en text ska slås upp.
//  Motorns egna texter och ordtolkarens ord finns på svenska och engelska.
// ---------------------------------------------------------------------------
const SPRAKLISTA = A.sprak || ["sv"];
const TEXTFILER = window.AVENTYRSTEXT || {};
const SPRAKNAMN = { sv: "Svenska", en: "English" };
const A0 = JSON.parse(JSON.stringify(A));     // äventyret som det är skrivet, med @nycklar
const SPRAKNYCKEL = (A.id || "aventyr") + "-sprak";
let SPRAK = (() => {
  let s = null;
  try { s = new URLSearchParams(location.search).get("lang") || localStorage.getItem(SPRAKNYCKEL); } catch (e) {}
  if (s && SPRAKLISTA.includes(s)) return s;
  const nav = ((navigator.languages && navigator.languages[0]) || navigator.language || "").slice(0, 2).toLowerCase();
  if (SPRAKLISTA.includes(nav)) return nav;
  if (nav !== "sv" && SPRAKLISTA.includes("en")) return "en";
  return SPRAKLISTA[0];
})();

// ---------------------------------------------------------------------------
//  Standardtexter. Äventyret kan byta ut vilka som helst via A.texter (eller texter i språkfilen).
// ---------------------------------------------------------------------------
const MOTORTEXTER = { sv: {
  tomtKommando: "Ursäkta?",
  okantOrd: 'Jag förstår inte ordet "{ord}". Skriv HJÄLP för exempel på kommandon.',
  okantObjekt: 'Ordet "{ord}" känner jag inte till. Försök med något annat.',
  inteHar: "Det ser du inte här.",
  sagVad: "Du måste säga vad du menar.",
  ingenUtgang: ["Du kan inte gå åt det hållet."],
  gaVart: "Vart vill du gå? Prova UPP, NER, IN eller UT.",
  harFinns: "Här finns {lista}.",
  och: "och",
  taget: "Taget.",
  tagetLista: "{Objekt}: taget.",
  redanBuren: "Den har du redan.",
  taPerson: "Det vore olämpligt.",
  taFast: "Det sitter fast.",
  taIngetAtt: "Det finns inget här som är värt att ta.",
  slappt: "Släppt.",
  harInte: "Du har inte den.",
  barPa: "Du bär på {lista}.",
  barInget: "Du har ingenting.",
  iDenLigger: "I den ligger {lista}.",
  denArTom: "Den är tom.",
  stangd: "Den är stängd.",
  redanOppen: "Den är redan öppen.",
  oppnad: "Du öppnar {objekt}.",
  kanInteOppna: "Det går inte att öppna.",
  stangdNu: "Du stänger {objekt}.",
  kanInteStanga: "Det går inte att stänga.",
  stangVad: "Vad vill du stänga?",
  ingetAttLasa: "Det finns inget att läsa på den.",
  letarRunt: "Du letar runt, men hittar inget du inte redan sett.",
  geVem: "Vem vill du ge den till?",
  geIngen: "Ingen här verkar intresserad.",
  visaIngen: "Det finns ingen här att visa den för.",
  visaReaktion: "Ingen reaktion.",
  prataSjalv: "Du pratar för dig själv en stund.",
  prataInget: "Du får inget svar.",
  lyssna: "Du hör inget särskilt.",
  lukta: "Du känner ingen särskild lukt.",
  at: "Det där ska inte ätas.",
  klappa: "Det vill inte bli klappat.",
  taPaSig: "Det kan du inte ta på dig.",
  anvand: "Du kommer inte på hur det skulle gå till.",
  hjalpKlick: [
    "Tryck på saker i bilden för att se vad du kan göra med dem. Det du bär visas under texten. Tryck på en sak där för att undersöka, använda eller ge bort den.",
    "Tryck på en tom del av bilden för att se dig omkring igen. Under MENY finns ledtrådar, poäng, sparning, ljud och hjälp.",
  ],
  ejMojligt: "Det går inte.",
  vanta: ["Tiden går."],
  mataMed: "Vad vill du mata med?",
  spelSlut: "Spelet är slut. Skriv OMSTART för att spela igen, eller POÄNG för att se hur det gick.",
  poangOkade: "[Din poäng ökade med {n}.]",
  poangRapport: "Du har {poang} av {max} möjliga poäng efter {drag} drag.",
  poangHittills: "Hittills har du {lista}.",
  rang: "Rang: {rang}.",
  slutsummering: "Du fick {poang} av {max} möjliga poäng på {drag} drag.",
  ledtrad: "Ledtråd: {text}",
  sparat: "Spelet är sparat.",
  kanInteSpara: "Det gick inte att spara här. Webbläsaren tillåter inte lagring på den här sidan.",
  ingetSparat: "Det finns inget sparat spel.",
  laddat: "Sparat spel laddat.",
  kanInteLadda: "Det gick inte att ladda det sparade spelet.",
  tillbaka: "Du är tillbaka i spelet.",
  omstartRubrik: "Börja om?",
  omstartFraga: "Allt du har gjort hittills försvinner och spelet börjar från början. Ett spel du har sparat med Spara finns kvar.",
  omstartJa: "Börja om", omstartNej: "Fortsätt spela",
  omstartAvbruten: "Du fortsätter där du är.",
  fortsatter: "Du fortsätter där du slutade förra gången. Vill du börja om från början skriver du OMSTART.",
  fortsatterKlick: "Du fortsätter där du slutade förra gången. Vill du börja om från början väljer du Börja om i menyn.",
  bilderPa: "Bilderna är påslagna.",
  bilderAv: "Bilderna är avstängda. Skriv BILD för att slå på dem igen.",
  ljudPa: "Ljudet är påslaget.",
  ljudAv: "Ljudet är avstängt. Skriv LJUD för att slå på det igen.",
  musikPa: "Musiken är påslagen.",
  musikAv: "Musiken är avstängd. Miljöljud och effekter hörs fortfarande.",
  ljudknappPa: "Ljud på", ljudknappAv: "Ljud av",
  inmatning: "Skriv vad du vill göra…",
  hjalp: [
    "Du styr spelet genom att skriva vad du vill göra, med korta meningar på svenska. Oftast räcker ett verb, ibland följt av vad eller vem det gäller.",
    "TITTA (eller T): se dig omkring\nUNDERSÖK något (eller U): titta närmare på något\nTA, SLÄPP, ÖPPNA, LÄS: hantera saker\nPRATA MED, GE, VISA: ta kontakt med folk\nUPP, NER, IN, UT: gå åt ett håll\nINVENTARIE (eller I): se vad du bär på",
    "Undersök det du ser och prata med dem du möter. Kör du fast kan du skriva LEDTRÅD.",
  ],
  hjalpOvrigt: "Övrigt: POÄNG, LEDTRÅD, BILD (bilder av/på), LJUD (allt ljud av/på), MUSIK (musiken av/på), SPARA, LADDA, OMSTART. Pil upp hämtar förra kommandot.",
  // Varianter för klickläget, där man inte kan skriva. Används i stället för texten med samma namn utan "Klick".
  spelSlutKlick: "Spelet är slut. Välj Börja om i menyn för att spela igen.",
  ljudAvKlick: "Ljudet är avstängt. Du kan slå på det igen under Meny.",
  bilderAvKlick: "Bilderna är avstängda.",
},
en: {
  tomtKommando: "Pardon?",
  okantOrd: 'I don\'t know the word "{ord}". Type HELP for examples of commands.',
  okantObjekt: 'I don\'t know what "{ord}" is. Try something else.',
  inteHar: "You can't see that here.",
  sagVad: "You need to say what you mean.",
  ingenUtgang: ["You can't go that way."],
  gaVart: "Where do you want to go? Try UP, DOWN, IN or OUT.",
  harFinns: "There is {lista} here.",
  och: "and",
  taget: "Taken.",
  tagetLista: "{Objekt}: taken.",
  redanBuren: "You already have that.",
  taPerson: "That would be inappropriate.",
  taFast: "It won't budge.",
  taIngetAtt: "There is nothing here worth taking.",
  slappt: "Dropped.",
  harInte: "You don't have that.",
  barPa: "You are carrying {lista}.",
  barInget: "You are carrying nothing.",
  iDenLigger: "Inside is {lista}.",
  denArTom: "It is empty.",
  stangd: "It is closed.",
  redanOppen: "It is already open.",
  oppnad: "You open {objekt}.",
  kanInteOppna: "That can't be opened.",
  stangdNu: "You close {objekt}.",
  kanInteStanga: "That can't be closed.",
  stangVad: "What do you want to close?",
  ingetAttLasa: "There is nothing to read on it.",
  letarRunt: "You search around, but find nothing you haven't already seen.",
  geVem: "Who do you want to give it to?",
  geIngen: "Nobody here seems interested.",
  visaIngen: "There is nobody here to show it to.",
  visaReaktion: "No reaction.",
  prataSjalv: "You talk to yourself for a while.",
  prataInget: "You get no answer.",
  lyssna: "You hear nothing in particular.",
  lukta: "You smell nothing in particular.",
  at: "That is not for eating.",
  klappa: "It does not want to be patted.",
  taPaSig: "You can't wear that.",
  anvand: "You can't think how that would work.",
  hjalpKlick: [
    "Tap things in the picture to see what you can do with them. What you carry is shown below the text. Tap an item there to examine it, use it or give it away.",
    "Tap an empty part of the picture to look around again. Under MENU you will find hints, score, saving, sound, language and help.",
  ],
  ejMojligt: "You can't do that.",
  vanta: ["Time passes."],
  mataMed: "What do you want to feed it with?",
  spelSlut: "The game is over. Type RESTART to play again, or SCORE to see how you did.",
  poangOkade: "[Your score went up by {n}.]",
  poangRapport: "You have {poang} out of a possible {max} points after {drag} moves.",
  poangHittills: "So far you have {lista}.",
  rang: "Rank: {rang}.",
  slutsummering: "You scored {poang} out of a possible {max} points in {drag} moves.",
  ledtrad: "Hint: {text}",
  sparat: "Game saved.",
  kanInteSpara: "The game could not be saved here. The browser does not allow storage on this page.",
  ingetSparat: "There is no saved game.",
  laddat: "Saved game loaded.",
  kanInteLadda: "The saved game could not be loaded.",
  tillbaka: "You are back in the game.",
  omstartRubrik: "Start again?",
  omstartFraga: "Everything you have done so far will be lost and the game starts from the beginning. A game you saved with Save is kept.",
  omstartJa: "Start again", omstartNej: "Keep playing",
  omstartAvbruten: "You carry on where you are.",
  fortsatter: "You continue where you left off last time. To start again from the beginning, type RESTART.",
  fortsatterKlick: "You continue where you left off last time. To start again from the beginning, choose Start again in the menu.",
  bilderPa: "Pictures are on.",
  bilderAv: "Pictures are off. Type PICTURES to turn them on again.",
  ljudPa: "Sound is on.",
  ljudAv: "Sound is off. Type SOUND to turn it on again.",
  musikPa: "Music is on.",
  musikAv: "Music is off. Ambient sounds and effects can still be heard.",
  ljudknappPa: "Sound on", ljudknappAv: "Sound off",
  inmatning: "Type what you want to do…",
  hjalp: [
    "You play by typing what you want to do, in short English sentences. Usually a verb is enough, sometimes followed by what or who it concerns.",
    "LOOK (or L): look around\nEXAMINE something (or X): look more closely\nTAKE, DROP, OPEN, READ: handle things\nTALK TO, GIVE, SHOW: deal with people\nUP, DOWN, IN, OUT: go somewhere\nINVENTORY (or I): see what you carry",
    "Examine what you see and talk to the people you meet. If you get stuck, type HINT.",
  ],
  hjalpOvrigt: "Other: SCORE, HINT, PICTURES (on/off), SOUND (on/off), MUSIC (on/off), SAVE, LOAD, RESTART, LANGUAGE. Arrow up recalls the last command.",
  spelSlutKlick: "The game is over. Choose Start again in the menu to play again.",
  ljudAvKlick: "Sound is off. You can turn it on again under Menu.",
  bilderAvKlick: "Pictures are off.",
} };
// Texter för gränssnittet (menyer, knappar, statusrad), per språk
Object.assign(MOTORTEXTER.sv, {
  status: "Poäng {poang}/{max} · Drag {drag}", meny: "☰ Meny", menyRubrik: "Meny",
  mLedtrad: "Ledtråd", mPoang: "Poäng", mSpara: "Spara", mLadda: "Ladda sparat spel", mLjudAv: "Stäng av ljudet", mLjudPa: "Slå på ljudet",
  mMusikAv: "Stäng av musiken", mMusikPa: "Slå på musiken", mHjalp: "Hjälp", mOmstart: "Börja om", mSprak: "Language: English",
  vUndersok: "Undersök", vGa: "Gå {riktning}", vPrata: "Prata med", vTa: "Ta", vTaSak: "Ta {sak}", vOppna: "Öppna", vStang: "Stäng", vLas: "Läs",
  vGe: "Ge …", vVisa: "Visa …", vGeVad: "Ge vad till {namn}?", vVisaVad: "Visa vad för {namn}?", vAk: "Åk till {station}",
  vAnvand: "Använd …", vAnvandPa: "Använd {namn} på vad?", vSlapp: "Släpp", vGeTill: "Ge till …", vGeTillVem: "Ge {namn} till vem?",
  vVisaFor: "Visa för …", vVisaForVem: "Visa {namn} för vem?",
  duBar: "Du bär:", duBarInget: "Du bär ingenting.", gaRubrik: "Gå:", akRubrik: "Åk till:",
  bildAria: "Bild: {namn}", sakerAria: "Saker du kan trycka på", svarAria: "Vad svarar du?", splashAria: "{titel}. Klicka för att börja spela.",
  sprakBytt: "Språket är nu svenska.",
});
Object.assign(MOTORTEXTER.en, {
  status: "Score {poang}/{max} · Moves {drag}", meny: "☰ Menu", menyRubrik: "Menu",
  mLedtrad: "Hint", mPoang: "Score", mSpara: "Save", mLadda: "Load saved game", mLjudAv: "Turn sound off", mLjudPa: "Turn sound on",
  mMusikAv: "Turn music off", mMusikPa: "Turn music on", mHjalp: "Help", mOmstart: "Start again", mSprak: "Språk: svenska",
  vUndersok: "Examine", vGa: "Go {riktning}", vPrata: "Talk to", vTa: "Take", vTaSak: "Take {sak}", vOppna: "Open", vStang: "Close", vLas: "Read",
  vGe: "Give …", vVisa: "Show …", vGeVad: "Give what to {namn}?", vVisaVad: "Show what to {namn}?", vAk: "Travel to {station}",
  vAnvand: "Use …", vAnvandPa: "Use {namn} on what?", vSlapp: "Drop", vGeTill: "Give to …", vGeTillVem: "Give {namn} to whom?",
  vVisaFor: "Show to …", vVisaForVem: "Show {namn} to whom?",
  duBar: "You carry:", duBarInget: "You carry nothing.", gaRubrik: "Go:", akRubrik: "Travel to:",
  bildAria: "Picture: {namn}", sakerAria: "Things you can tap", svarAria: "What do you answer?", splashAria: "{titel}. Click to start playing.",
  sprakBytt: "The language is now English.",
});
const TEXTER = {};
function byggTexter() {
  for (const k of Object.keys(TEXTER)) delete TEXTER[k];
  Object.assign(TEXTER, MOTORTEXTER.sv, MOTORTEXTER[SPRAK] || {}, A.texter || {});
  // I klickläget används <namn>Klick i stället för <namn>, utom när äventyret självt har bytt ut <namn> men inte <namn>Klick
  if (A.lage === "klick") for (const k of Object.keys(TEXTER)) {
    const bas = k.slice(0, -5), egna = A.texter || {};
    if (k.endsWith("Klick") && k !== "hjalpKlick" && !(egna[bas] !== undefined && egna[k] === undefined)) TEXTER[bas] = TEXTER[k];
  }
}

// ---------------------------------------------------------------------------
//  Ordtolkarens ord per språk: riktningar, utfyllnadsord, verb och prepositioner.
//  Verbens kanoniska namn är alltid de svenska (titta, undersök, ge …), så att reglerna fungerar på alla språk.
// ---------------------------------------------------------------------------
const ORD = {
  sv: {
    riktningar: {
      n: "n", norr: "n", nord: "n", s: "s", söder: "s", syd: "s", ö: "ö", öster: "ö", öst: "ö", o: "ö",
      v: "v", väster: "v", väst: "v", upp: "upp", uppåt: "upp", ner: "ner", nedåt: "ner", ned: "ner",
      in: "in", innanför: "in", ut: "ut", utåt: "ut", ute: "ut",
    },
    riktningsord: { n: "norr", s: "söder", ö: "öster", v: "väster", upp: "upp", ner: "ner", in: "in", ut: "ut" },
    riktningsnamn: { n: "norrut", s: "söderut", ö: "österut", v: "västerut", upp: "upp", ner: "ner", in: "in", ut: "ut" },
    utfyllnad: ["den", "det", "de", "en", "ett", "min", "mitt", "mina", "lite", "the", "och", "så", "sedan", "då", "försiktigt", "snabbt"],
    verb: {
      titta: ["titta", "t", "se", "beskriv", "kolla"],
      undersök: ["undersök", "u", "granska", "studera", "inspektera", "betrakta"],
      sök: ["sök", "leta", "rota", "känn"],
      "ta på": ["ta på"],
      ta: ["ta", "plocka", "hämta", "grip", "lyft", "bär"],
      släpp: ["släpp", "lägg", "ställ", "kasta"],
      inventarie: ["i", "inv", "inventarie", "inventering", "ägodelar", "fickor"],
      öppna: ["öppna"], stäng: ["stäng"], läs: ["läs"],
      lyssna: ["lyssna", "spela", "tryck"],
      ge: ["ge", "erbjud", "räck"], mata: ["mata"], visa: ["visa"],
      prata: ["prata", "tala", "fråga", "säg", "hälsa", "förhör"],
      ät: ["ät", "smaka"], klappa: ["klappa", "kela"],
      vänta: ["vänta", "z"], lukta: ["lukta", "nosa", "bli"],
      gå: ["gå", "spring", "promenera", "kliv", "kryp"],
      använd: ["använd", "använda", "nyttja"],
      åk: ["åk", "res"],
    },
    meta: {
      hjälp: ["hjälp", "help", "?", "instruktioner"], ledtråd: ["ledtråd", "tips", "hint"], poäng: ["poäng", "score", "status"],
      spara: ["spara", "save"], ladda: ["ladda", "load", "återställ"], bild: ["bild", "bilder"], ljud: ["ljud"], musik: ["musik"],
      omstart: ["omstart", "restart", "börja om"], språk: ["språk", "language", "english", "engelska"],
    },
    prep: {
      tittaPa: ["på"], tittaI: ["i", "under"], sok: ["i", "igenom", "genom", "efter", "på"], taUpp: ["upp"], slappNer: ["ner"],
      slappI: ["i", "på"], lyssna: ["på", "av", "upp"], ge: ["till", "åt", "för"], mata: ["med"], visa: ["för", "till", "åt"],
      prata: ["med", "till", "på"], prataOm: ["om"], anvand: ["på", "med", "i", "till", "mot"], ak: "till", alla: ["allt", "alla", "allting"],
    },
    kommando: {
      titta: "titta", undersok: "undersök {a}", prata: "prata med {a}", ta: "ta {a}", oppna: "öppna {a}", stang: "stäng {a}",
      las: "läs {a}", ge: "ge {a} till {b}", visa: "visa {a} för {b}", anvand: "använd {a} på {b}", slapp: "släpp {a}", ak: "åk till {a}",
      ledtrad: "ledtråd", poang: "poäng", spara: "spara", ladda: "ladda", ljud: "ljud", musik: "musik", hjalp: "hjälp", omstart: "omstart",
    },
  },
  en: {
    riktningar: {
      n: "n", north: "n", s: "s", south: "s", e: "ö", east: "ö", ö: "ö", w: "v", west: "v", v: "v",
      u: "upp", up: "upp", upp: "upp", upstairs: "upp", d: "ner", down: "ner", ner: "ner", downstairs: "ner",
      in: "in", inside: "in", enter: "in", out: "ut", outside: "ut", ut: "ut", exit: "ut", leave: "ut",
    },
    riktningsord: { n: "north", s: "south", ö: "east", v: "west", upp: "up", ner: "down", in: "in", ut: "out" },
    riktningsnamn: { n: "north", s: "south", ö: "east", v: "west", upp: "up", ner: "down", in: "inside", ut: "outside" },
    utfyllnad: ["the", "a", "an", "my", "some", "this", "that", "carefully", "quickly", "then", "and"],
    verb: {
      titta: ["look", "l"],
      undersök: ["examine", "x", "inspect", "study", "check", "look at"],
      sök: ["search", "rummage", "feel"],
      "ta på": ["wear", "put on"],
      ta: ["take", "get", "grab", "pick up", "pick", "lift", "carry"],
      släpp: ["drop", "put down", "put", "leave", "place", "throw"],
      inventarie: ["i", "inv", "inventory", "pockets"],
      öppna: ["open"], stäng: ["close", "shut"], läs: ["read"],
      lyssna: ["listen", "play", "press"],
      ge: ["give", "offer", "hand"], mata: ["feed"], visa: ["show"],
      prata: ["talk", "speak", "ask", "say", "greet", "question"],
      ät: ["eat", "taste"], klappa: ["pat", "pet", "stroke"],
      vänta: ["wait", "z"], lukta: ["smell", "sniff"],
      gå: ["go", "walk", "run", "climb", "crawl"],
      använd: ["use", "apply"],
      åk: ["travel", "ride", "drive"],
    },
    meta: {
      hjälp: ["help", "?", "instructions"], ledtråd: ["hint", "hints", "clue"], poäng: ["score", "status"],
      spara: ["save"], ladda: ["load", "restore"], bild: ["pictures", "picture", "images"], ljud: ["sound"], musik: ["music"],
      omstart: ["restart", "start again"], språk: ["language", "språk", "svenska", "swedish"],
    },
    prep: {
      tittaPa: ["at"], tittaI: ["in", "inside", "under"], sok: ["in", "through", "for", "on", "at"], taUpp: ["up"], slappNer: ["down"],
      slappI: ["in", "on", "into"], lyssna: ["to", "at"], ge: ["to"], mata: ["with"], visa: ["to"],
      prata: ["to", "with"], prataOm: ["about"], anvand: ["on", "with", "in", "at", "to"], ak: "to", alla: ["all", "everything"],
    },
    kommando: {
      titta: "look", undersok: "examine {a}", prata: "talk to {a}", ta: "take {a}", oppna: "open {a}", stang: "close {a}",
      las: "read {a}", ge: "give {a} to {b}", visa: "show {a} to {b}", anvand: "use {a} on {b}", slapp: "drop {a}", ak: "travel to {a}",
      ledtrad: "hint", poang: "score", spara: "save", ladda: "load", ljud: "sound", musik: "music", hjalp: "help", omstart: "restart",
    },
  },
};
const RIKTNINGAR = {}, VERB = {}, META = {}, P = {}, KOMMANDO = {}, RIKTNINGSORD = {}, RIKTNINGSNAMN = {};
const UTFYLLNAD = new Set();
const fyllI = (mal, kalla) => { for (const k of Object.keys(mal)) delete mal[k]; Object.assign(mal, kalla); };
function laggTillVerb(tabell) {
  for (const [kanon, ord] of Object.entries(tabell)) for (const o of somLista(ord)) VERB[o] = kanon;
}
function byggOrd() {
  const O = ORD[SPRAK] || ORD.sv;
  fyllI(RIKTNINGAR, O.riktningar); fyllI(META, O.meta); fyllI(P, O.prep); fyllI(KOMMANDO, O.kommando);
  fyllI(RIKTNINGSORD, O.riktningsord); fyllI(RIKTNINGSNAMN, O.riktningsnamn);
  UTFYLLNAD.clear(); O.utfyllnad.forEach(o => UTFYLLNAD.add(o));
  fyllI(VERB, {});
  laggTillVerb(O.verb);
  laggTillVerb(A.verb || {});
  if (A.resor && A.resor.verb) laggTillVerb({ "åk": A.resor.verb });
}
const kommando = (namn, a, b) => KOMMANDO[namn].replace("{a}", a || "").replace("{b}", b || "");

// Slår upp "@nyckel" i språkfilerna (det valda språket, annars det första)
function slaUpp(nyckel) {
  const T = TEXTFILER[SPRAK] || {}, F = TEXTFILER[SPRAKLISTA[0]] || {};
  if (T.t && nyckel in T.t) return T.t[nyckel];
  if (F.t && nyckel in F.t) return F.t[nyckel];
  console.warn("Text saknas:", nyckel);
  return "[" + nyckel + "]";
}
function los(v) {
  if (typeof v === "string") return v.charCodeAt(0) === 64 && v.length > 1 && !v.includes(" ") ? los(slaUpp(v.slice(1))) : v;
  if (Array.isArray(v)) return v.map(los);
  if (v && typeof v === "object") { const ut = {}; for (const [k, x] of Object.entries(v)) ut[k] = los(x); return ut; }
  return v;
}
// Bygger om äventyret (på plats, så att alla referenser till A.rum, A.objekt osv. gäller) för det valda språket.
// Rummens och föremålens texter kan också stå direkt i språkfilen: rum.<id>.<fält> och objekt.<id>.<fält>.
function tillampaSprak() {
  const T = TEXTFILER[SPRAK] || {}, F = TEXTFILER[SPRAKLISTA[0]] || {};
  for (const [k, v] of Object.entries(A0)) {
    if (k === "rum" || k === "objekt" || k === "poang") continue;
    A[k] = los(JSON.parse(JSON.stringify(v)));
  }
  for (const k of ["intro", "startskarm", "rangar", "titel"]) if (T[k] !== undefined || F[k] !== undefined) A[k] = los(T[k] !== undefined ? T[k] : F[k]);
  A.texter = los(Object.assign({}, A0.texter || {}, T.texter || {}));
  for (const del of ["rum", "objekt"]) {
    for (const [id, v] of Object.entries(A0[del] || {})) {
      const ny = los(Object.assign({}, JSON.parse(JSON.stringify(v)), (F[del] || {})[id] || {}, (T[del] || {})[id] || {}));
      const mal = A[del][id];
      for (const k of Object.keys(mal)) delete mal[k];
      Object.assign(mal, ny);
    }
  }
  for (const [k, v] of Object.entries(A0.poang || {})) {
    const besk = ((T.poang || {})[k]) || ((F.poang || {})[k]) || v[1];
    A.poang[k] = [v[0], los(besk)];
  }
  if (typeof document !== "undefined") document.documentElement.lang = SPRAK;
  byggTexter();
  byggOrd();
}
const somLista = v => Array.isArray(v) ? v : [v];
tillampaSprak();

// ---------------------------------------------------------------------------
//  Spelets tillstånd
// ---------------------------------------------------------------------------
const RUM = A.rum, OBJ = A.objekt, POANG = A.poang || {};
const MAX = A.maxPoang || Object.values(POANG).reduce((a, p) => a + p[0], 0);
const NYCKEL = A.id || "aventyr";
let S;
function nyttTillstand() {
  const loc = {}, oppen = {};
  for (const [id, o] of Object.entries(OBJ)) { loc[id] = o.plats === undefined ? null : o.plats; if (o.oppen) oppen[id] = true; }
  return { room: A.start, moves: 0, score: 0, loc, f: {}, oppen, scored: {}, over: false, besokt: {}, kortNr: {} };
}

// ---------------------------------------------------------------------------
//  Gränssnittet (byggs av motorn)
// ---------------------------------------------------------------------------
const sk = A.startskarm;
// Bilder kan lånas från ett annat äventyr med A.bildmapp, t.ex. "../annat/bilder/"
const bildvag = p => A.bildmapp && p.startsWith("bilder/") ? A.bildmapp + p.slice(7) : p;
document.title = A.titel;
document.body.insertAdjacentHTML("afterbegin", `
${sk ? `<div class="splash" id="splash" role="button" tabindex="0" aria-label="${esc(mall(TEXTER.splashAria, { titel: A.titel }))}">
  <picture>${sk.bildStaende ? `<source media="(orientation: portrait)" srcset="${esc(bildvag(sk.bildStaende))}">` : ""}
    <img src="${esc(bildvag(sk.bild))}" alt="${esc(sk.alt || "")}"></picture>
  ${sk.regn ? `<canvas id="splashregn" aria-hidden="true"></canvas>` : ""}
  <h1 class="logo" id="splashtitel">${sk.ort ? `<span class="ort">${esc(sk.ort)}</span>` : ""}<span class="titel">${esc(sk.titel || A.titel)}</span>${sk.under ? `<span class="under">${esc(sk.under)}</span>` : ""}</h1>
</div>` : ""}
<header class="status"><div class="wrap">
  <span class="title">${esc(A.titel)}</span><span class="where" id="where">–</span><span class="nums" id="nums"></span>
</div></header>
<figure class="scen" id="scen" hidden><canvas id="scenbild" role="img" aria-label="Bild"></canvas></figure>
<main id="scroller"><div class="wrap"><div id="log" aria-live="polite"></div><div id="fyll" aria-hidden="true"></div></div></main>
<footer class="input"><div class="wrap">
  <form id="f" autocomplete="off"><label for="cmd">&gt;</label>
    <input id="cmd" type="text" spellcheck="false" autocapitalize="off" aria-label="Skriv ett kommando" placeholder="${esc(TEXTER.inmatning)}"></form>
  <div class="quick" id="quick">${(A.snabbknappar || [["Titta", "titta"], ["Ägodelar", "inventarie"], ["Upp", "upp"], ["Ner", "ner"], ["In", "in"], ["Ut", "ut"], ["Ledtråd", "ledtråd"], ["Bild", "bild"], ["Ljud", "ljud"], ["Hjälp", "hjälp"]])
    .map(([t, c]) => `<button type="button" data-c="${esc(c)}"${c === "ljud" ? ' id="ljudknapp"' : ""}>${esc(t)}</button>`).join("")}</div>
</div></footer>`);
function esc(t) { return String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }

const logEl = document.getElementById("log");
const scroller = document.getElementById("scroller");
const fyll = document.getElementById("fyll");
const input = document.getElementById("cmd");
const pekskarm = !!(window.matchMedia && window.matchMedia("(pointer: coarse)").matches);
const rorelseOk = !(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

function out(text, cls) {
  const p = document.createElement("p");
  if (cls) p.className = cls;
  p.textContent = text;
  logEl.appendChild(p);
  return p;
}
function scrollDown() { requestAnimationFrame(() => { scroller.scrollTop = scroller.scrollHeight; }); }
function scrollTill(el) {
  requestAnimationFrame(() => {
    if (!el || !el.isConnected) { fyll.style.height = "0px"; scroller.scrollTop = 0; return; }
    const kvar = logEl.getBoundingClientRect().bottom - el.getBoundingClientRect().top;
    fyll.style.height = Math.max(0, scroller.clientHeight - kvar - 12) + "px";
    scroller.scrollTop += el.getBoundingClientRect().top - scroller.getBoundingClientRect().top - 12;
  });
}
let haller = null;
function hallKvar() { if (haller && performance.now() < haller.tills) scrollTill(haller.el); }
window.addEventListener("resize", hallKvar);
if (window.visualViewport) window.visualViewport.addEventListener("resize", hallKvar);
["touchstart", "wheel"].forEach(ev => scroller.addEventListener(ev, () => { haller = null; }, { passive: true }));

// En liten gul pil till höger när det finns mer text att läsa längre ner
const merPil = document.createElement("div");
merPil.id = "merpil"; merPil.hidden = true;
merPil.setAttribute("aria-hidden", "true");   // bara en visuell indikering, går inte att klicka på
merPil.innerHTML = '<svg viewBox="0 0 9 6" shape-rendering="crispEdges" aria-hidden="true"><path fill="currentColor" d="M0 0h2v1H0zM7 0h2v1H7zM1 1h2v1H1zM6 1h2v1H6zM2 2h2v1H2zM5 2h2v1H5zM3 3h3v1H3zM4 4h1v1H4z"/></svg>';
document.body.appendChild(merPil);
let pilRaf = 0;
function visaMerPil() {
  if (pilRaf) return;
  pilRaf = requestAnimationFrame(() => {
    pilRaf = 0;
    const kvar = scroller.scrollHeight - scroller.clientHeight - scroller.scrollTop - fyll.offsetHeight;
    const mer = kvar > 24;
    merPil.hidden = !mer;
    if (!mer) return;
    const r = scroller.getBoundingClientRect();
    merPil.style.top = (r.bottom - merPil.offsetHeight) + "px";
    merPil.style.left = r.left + "px";
    merPil.style.width = (Math.min(r.right, window.innerWidth) - r.left) + "px";
  });
}
scroller.addEventListener("scroll", visaMerPil, { passive: true });
window.addEventListener("resize", visaMerPil);
if (window.visualViewport) window.visualViewport.addEventListener("resize", visaMerPil);
new MutationObserver(visaMerPil).observe(logEl, { childList: true, subtree: true, characterData: true });
if (window.ResizeObserver) new ResizeObserver(visaMerPil).observe(scroller);

// ---------------------------------------------------------------------------
//  Textmallar och hjälpfunktioner
// ---------------------------------------------------------------------------
function mall(t, ctx = {}) {
  return String(t).replace(/\{(\w+)\}/g, (m, k) => {
    if (k === "objekt" && ctx.objekt) return OBJ[ctx.objekt].kort;
    if (k === "Objekt" && ctx.objekt) return stor(OBJ[ctx.objekt].kort);
    if (k === "mottagare" && ctx.mottagare) return OBJ[ctx.mottagare].kort;
    if (k === "poang") return S.score;
    if (k === "max") return MAX;
    if (k === "drag") return S.moves;
    return ctx[k] !== undefined ? ctx[k] : m;
  });
}
const stor = t => t.replace(/^./, c => c.toUpperCase());
const valj = v => Array.isArray(v) ? v[S.moves % v.length] : v;
function lista(a) { return a.length <= 1 ? a.join("") : a.slice(0, -1).join(", ") + " " + TEXTER.och + " " + a[a.length - 1]; }
// En text kan vara en sträng eller en lista med delar, där varje del kan ha ett villkor.
function text(v, ctx) {
  if (v == null) return "";
  if (typeof v === "string") return mall(v, ctx);
  if (Array.isArray(v)) return v.map(d => typeof d === "string" ? mall(d, ctx) : (uppfyllt(d.om, ctx) ? mall(d.text, ctx) : "")).join("");
  return uppfyllt(v.om, ctx) ? mall(v.text, ctx) : "";
}

// ---------------------------------------------------------------------------
//  Föremål och var de finns
// ---------------------------------------------------------------------------
const har = id => {
  const l = S.loc[id], o = OBJ[id];
  return l === S.room || (o.grupp && l != null && RUM[S.room].grupp === o.grupp);
};
const bar = id => S.loc[id] === "spelare";
const oppen = id => OBJ[id].oppningsbar ? !!S.oppen[id] : true;
function inom(id) {
  if (har(id) || bar(id)) return true;
  const c = S.loc[id];
  return !!(c && OBJ[c] && OBJ[c].behallare && oppen(c) && inom(c));
}
const iNarheten = () => Object.keys(OBJ).filter(inom);
function hitta(fras) {
  if (!fras) return null;
  const p = " " + fras + " ";
  let basta = null, langd = 0;
  for (const id of iNarheten()) for (const n of OBJ[id].namn) if (p.includes(" " + n + " ") && n.length > langd) { basta = id; langd = n.length; }
  return basta;
}
const kandsIgen = fras => { const p = " " + fras + " "; return Object.values(OBJ).some(o => o.namn.some(n => p.includes(" " + n + " "))); };
function inteHar(fras) {
  if (!fras) return out(TEXTER.sagVad);
  if (kandsIgen(fras)) out(TEXTER.inteHar);
  else out(mall(TEXTER.okantObjekt, { ord: fras.split(" ").pop() }));
}
function gissaPerson() {
  return Object.keys(OBJ).find(id => OBJ[id].person && har(id) && S.loc[id] !== "spelare") || null;
}
function listaInnehall(c) {
  const inne = Object.keys(OBJ).filter(id => S.loc[id] === c);
  out(inne.length ? mall(TEXTER.iDenLigger, { lista: lista(inne.map(id => OBJ[id].kort)) }) : TEXTER.denArTom);
}

// ---------------------------------------------------------------------------
//  Villkor
// ---------------------------------------------------------------------------
function uppfyllt(om, ctx = {}) {
  if (!om) return true;
  if (Array.isArray(om)) return om.every(o => uppfyllt(o, ctx));
  for (const [k, v] of Object.entries(om)) {
    let ok;
    switch (k) {
      case "flagga": ok = somLista(v).every(f => S.f[f]); break;
      case "inteFlagga": ok = somLista(v).every(f => !S.f[f]); break;
      case "bar": ok = somLista(v).every(bar); break;
      case "inteBar": ok = somLista(v).every(id => !bar(id)); break;
      case "har": ok = somLista(v).every(har); break;
      case "inteHar": ok = somLista(v).every(id => !har(id)); break;
      case "inom": ok = somLista(v).every(inom); break;
      case "inteInom": ok = somLista(v).every(id => !inom(id)); break;
      case "plats": ok = somLista(v).includes(S.room); break;
      case "intePlats": ok = !somLista(v).includes(S.room); break;
      case "objektPa": ok = S.loc[v[0]] === v[1]; break;
      case "inteObjektPa": ok = S.loc[v[0]] !== v[1]; break;
      case "oppen": ok = !!S.oppen[v]; break;
      case "stangd": ok = !S.oppen[v]; break;
      case "inventarieTom": ok = !Object.keys(OBJ).some(bar) === v; break;
      case "objekt": ok = somLista(v).includes(ctx.objekt); break;
      case "mottagare": ok = somLista(v).includes(ctx.mottagare); break;
      case "fras": ok = !!ctx.fras === v; break;
      case "ord": ok = somLista(v).some(o => (" " + (ctx.fras || "") + " ").includes(" " + o + " ") || (o.endsWith("*") && (ctx.fras || "").includes(o.slice(0, -1)))); break;
      case "inteOrd": ok = !uppfyllt({ ord: v }, ctx); break;
      case "franGrupp": ok = !!ctx.fran && RUM[ctx.fran].grupp === v; break;
      case "inteFranGrupp": ok = !ctx.fran || RUM[ctx.fran].grupp !== v; break;
      case "fran": ok = somLista(v).includes(ctx.fran); break;
      case "poangMinst": ok = S.score >= v; break;
      case "alla": ok = v.every(o => uppfyllt(o, ctx)); break;
      case "nagon": ok = v.some(o => uppfyllt(o, ctx)); break;
      case "inte": ok = !uppfyllt(v, ctx); break;
      default: console.warn("Okänt villkor", k); ok = false;
    }
    if (!ok) return false;
  }
  return true;
}

// ---------------------------------------------------------------------------
//  Handlingar
// ---------------------------------------------------------------------------
let ljudFordrojning = 0;     // väntar med poängljudet tills en längre effekt har spelat klart
let spelOmgang = 0;          // ökar vid omstart, så att gamla repliker inte skriver vidare
let nyScen = false;          // sätts när en platsbeskrivning skrivs ut
let stoppaRorelse = false;   // sätts av en spärr som hindrar förflyttning
let raknaDrag = true;

function gor(handlingar, ctx = {}) {
  for (const h of somLista(handlingar || [])) {
    if (typeof h === "string") { out(mall(h, ctx)); continue; }
    if (h.om && !uppfyllt(h.om, ctx)) continue;
    if (h.text !== undefined) { const t = text(h.text, ctx); if (t) out(t); }
    if (h.texter) out(mall(valj(h.texter), ctx));
    if (h.sys) out(mall(h.sys, ctx), "sys");
    if (h.stampel) out(h.stampel, "stamp");
    if (h.flytta) somLista(h.flytta).forEach(id => { S.loc[id] = h.till === "här" ? S.room : h.till === undefined ? null : h.till; });
    if (h.satt) somLista(h.satt).forEach(f => { S.f[f] = true; });
    if (h.nollstall) somLista(h.nollstall).forEach(f => { delete S.f[f]; });
    if (h.oppna) S.oppen[h.oppna] = true;
    if (h.stang) delete S.oppen[h.stang];
    if (h.lista) listaInnehall(h.lista);
    if (h.ljudFordrojning !== undefined) ljudFordrojning = h.ljudFordrojning;
    if (h.ljud) Ljud.effekt(h.ljud, h.fordrojning || 0);
    if (h.poang) belona(h.poang);
    if (h.ejDrag) raknaDrag = false;
    if (h.ledtrad) ledtrad();
    if (h.beskriv) titta();
    if (h.flyttaSpelare) S.room = h.flyttaSpelare;
    if (h.ga) { S.room = h.ga; titta(true); vidIntrade(); }
    if (h.utfor) utfor(mall(h.utfor, ctx), true);
    if (h.kor) gor(A.handlingar[h.kor], ctx);
    if (h.replik) replik(h);
    if (h.samtal) startaSamtal(h.samtal, h.nod);
    if (h.avslutaSamtal) avslutaSamtal();
    if (h.slutsummering) out(mall(TEXTER.slutsummering));
    if (h.spelSlut) { S.over = true; uppdateraStatus(); }
    if (h.stopp) stoppaRorelse = true;
  }
}
function belona(nyckel) {
  if (S.scored[nyckel] || !POANG[nyckel]) return;
  S.scored[nyckel] = true;
  S.score += POANG[nyckel][0];
  if (ljudFordrojning >= 0) Ljud.effekt("poang", ljudFordrojning);
  out(mall(TEXTER.poangOkade, { n: POANG[nyckel][0] }), "score");
}

// Regler: { verb, objekt, mottagare, om, gor, nar }. Första regeln som passar används.
function provaRegler(ctx, nar = "fore") {
  let traff = false;
  for (const r of A.regler || []) {
    if ((r.nar || "fore") !== nar) continue;
    if (!somLista(r.verb).includes(ctx.verb)) continue;
    if (r.objekt !== undefined && !somLista(r.objekt).includes(ctx.objekt)) continue;
    if (r.mottagare !== undefined && !somLista(r.mottagare).includes(ctx.mottagare)) continue;
    if (!uppfyllt(r.om, ctx)) continue;
    gor(r.gor, ctx);
    traff = true;
    if (nar === "fore") return true;
  }
  return traff;
}

// ---------------------------------------------------------------------------
//  Rum och förflyttning
// ---------------------------------------------------------------------------
// Kort beskrivning vid återbesök. rum.kortBeskrivning är en sträng eller en lista där varje
// del är en sträng eller { om, text }. Delar med villkor som stämmer går före delar utan villkor,
// och bland dem som passar växlar motorn i tur och ordning.
function kortBeskrivning(r) {
  const alla = somLista(r.kortBeskrivning).map(d => typeof d === "string" ? { text: d } : d);
  const passar = alla.filter(d => d.om && uppfyllt(d.om));
  const val = passar.length ? passar : alla.filter(d => !d.om);
  if (!val.length) return null;
  const nr = S.kortNr[S.room] || 0;
  S.kortNr[S.room] = nr + 1;
  return text(val[nr % val.length].text);
}
// vidAnkomst: spelaren har just kommit hit. Har platsen besökts förut och har en kort
// beskrivning visas den. Annars, och när spelaren själv tittar, visas hela beskrivningen.
function titta(vidAnkomst = false) {
  nyScen = true;
  S.besokt = S.besokt || {}; S.kortNr = S.kortNr || {};
  const r = RUM[S.room];
  out(r.namn, "room");
  const kort = vidAnkomst && S.besokt[S.room] && r.kortBeskrivning ? kortBeskrivning(r) : null;
  out(kort || text(r.beskrivning));
  S.besokt[S.room] = true;
  const saker = Object.keys(OBJ).filter(id => har(id) && !OBJ[id].fast && !OBJ[id].person);
  if (saker.length) out(mall(TEXTER.harFinns, { lista: lista(saker.map(id => OBJ[id].kort)) }));
  uppdateraStatus();
}
function vidIntrade() {
  const r = RUM[S.room];
  for (const regel of r.vidIntrade || []) {
    if (!uppfyllt(regel.om)) continue;
    gor(regel.gor);
    if (regel.stopp !== false) break;
  }
}
function ga(dir) {
  const fran = S.room, till = RUM[fran].utgangar[dir];
  if (!till) { out(valj(TEXTER.ingenUtgang)); return; }
  stoppaRorelse = false;
  // passage kan vara en lista med regler eller namnet på en gemensam lista i A.passager
  const passage = typeof RUM[till].passage === "string" ? (A.passager || {})[RUM[till].passage] : RUM[till].passage;
  for (const regel of passage || []) {
    if (!uppfyllt(regel.om, { fran })) continue;
    gor(regel.gor, { fran });
    if (regel.stopp) return;
  }
  S.room = till;
  titta(true);
  vidIntrade();
}
// "gå till restaurangen": hitta en utgång som leder till ett rum med något av orden
function gaTill(ord) {
  const d = ord.find(x => RIKTNINGAR[x]);
  if (d) return ga(RIKTNINGAR[d]);
  const fras = " " + ord.join(" ") + " ";
  for (const [dir, till] of Object.entries(RUM[S.room].utgangar)) {
    const ord = (RUM[till].ord || []).concat([RUM[till].namn.toLowerCase()]);
    if (ord.some(o => fras.includes(" " + o + " "))) return ga(dir);
  }
  out(TEXTER.gaVart);
}

// Resor mellan stationer (t.ex. tunnelbana), om äventyret har det
function resa(fras) {
  const R = A.resor, T = R.texter;
  if (!R.stationer[S.room]) {
    const ner = RUM[S.room].utgangar.ner;
    out(ner && R.stationer[ner] ? T.forstNer : T.ingenStation);
    return;
  }
  if (!fras) { out(T.vart); return; }
  const p = " " + fras + " ";
  const mal = Object.keys(R.stationer).find(id => uppfyllt(R.stationer[id].om) && R.stationer[id].ord.some(w => p.includes(" " + w + " ")));
  if (!mal) { out(T.okand); return; }
  if (mal === S.room) { out(T.redanHar); return; }
  out(valj(R.resetexter));
  if (R.ljud) Ljud.effekt(R.ljud);
  out(mall(T.avstigning, { station: R.stationer[mal].namn }), "sys");
  S.room = mal;
  titta(true);
  vidIntrade();
}

// ---------------------------------------------------------------------------
//  Verb
// ---------------------------------------------------------------------------
function rensa(ord) { return ord.filter(w => !UTFYLLNAD.has(w)).join(" ").trim(); }
function delaVid(ord, prep) {
  const i = ord.findIndex(w => prep.includes(w));
  if (i < 0) return [rensa(ord), ""];
  return [rensa(ord.slice(0, i)), rensa(ord.slice(i + 1))];
}
// Kör regler för ett verb, annars standardbeteendet. Därefter eventuella "efter"-regler.
function verb(ctx, standard) {
  if (provaRegler(ctx)) return;
  standard();
  provaRegler(ctx, "efter");
}
const V = {
  titta(ord) {
    if (P.tittaPa.includes(ord[0])) return V.undersök(ord.slice(1));
    if (P.tittaI.includes(ord[0])) return V.sök(ord.slice(1));
    if (rensa(ord)) return V.undersök(ord);
    verb({ verb: "titta" }, titta);
  },
  undersök(ord) {
    const fras = rensa(ord);
    if (!fras) return titta();
    const id = hitta(fras);
    if (!id) return inteHar(fras);
    verb({ verb: "undersök", objekt: id, fras }, () => {
      out(text(OBJ[id].beskrivning, { objekt: id }));
      if (OBJ[id].behallare && OBJ[id].oppningsbar && oppen(id)) listaInnehall(id);
    });
  },
  sök(ord) {
    const fras = rensa(ord.filter(x => !P.sok.includes(x)));
    const id = hitta(fras);
    if (!id) return out(TEXTER.letarRunt);
    verb({ verb: "sök", objekt: id, fras }, () => {
      if (OBJ[id].behallare) { if (!oppen(id)) out(OBJ[id].stangdText || TEXTER.stangd); else listaInnehall(id); }
      else V.undersök([fras]);
    });
  },
  ta(ord) {
    const fras = rensa(ord.filter(x => !P.taUpp.includes(x)));
    if (fras.split(" ").some(x => P.alla.includes(x))) {
      const saker = iNarheten().filter(id => !bar(id) && !OBJ[id].fast && !OBJ[id].person);
      if (!saker.length) return out(TEXTER.taIngetAtt);
      saker.forEach(id => { out(mall(TEXTER.tagetLista, { objekt: id })); gor(OBJ[id].vidTa, { objekt: id }); S.loc[id] = "spelare"; });
      return;
    }
    const id = hitta(fras);
    if (!id) return inteHar(fras);
    if (bar(id)) return out(TEXTER.redanBuren);
    verb({ verb: "ta", objekt: id, fras }, () => {
      if (OBJ[id].person) return out(TEXTER.taPerson);
      if (OBJ[id].fast) return out(TEXTER.taFast);
      out(TEXTER.taget);
      gor(OBJ[id].vidTa, { objekt: id });
      S.loc[id] = "spelare";
    });
  },
  "ta på"(ord) {
    const fras = rensa(ord), id = hitta(fras);
    verb({ verb: "ta på", objekt: id, fras }, () => out(TEXTER.taPaSig));
  },
  släpp(ord) {
    let r = rensa(ord); const f0 = r.split(" ")[0]; if (P.slappNer.includes(f0)) r = r.slice(f0.length + 1);
    const fras = delaVid(r.split(" "), P.slappI)[0];
    const id = hitta(fras);
    if (!id) return inteHar(fras);
    if (!bar(id)) return out(TEXTER.harInte);
    verb({ verb: "släpp", objekt: id, fras }, () => { S.loc[id] = S.room; out(TEXTER.slappt); });
  },
  inventarie() {
    verb({ verb: "inventarie" }, () => {
      const saker = Object.keys(OBJ).filter(bar);
      out(saker.length ? mall(TEXTER.barPa, { lista: lista(saker.map(id => OBJ[id].kort)) }) : TEXTER.barInget);
    });
  },
  öppna(ord) {
    const fras = rensa(ord), id = hitta(fras);
    if (!id) return inteHar(fras);
    verb({ verb: "öppna", objekt: id, fras }, () => {
      const o = OBJ[id];
      if (!o.oppningsbar) return out(TEXTER.kanInteOppna);
      if (S.oppen[id]) return out(o.redanOppenText || TEXTER.redanOppen);
      S.oppen[id] = true;
      if (o.oppnaLjud) Ljud.effekt(o.oppnaLjud);
      out(mall(o.oppnaText || TEXTER.oppnad, { objekt: id }));
      if (o.behallare) listaInnehall(id);
    });
  },
  stäng(ord) {
    const fras = rensa(ord), id = hitta(fras);
    verb({ verb: "stäng", objekt: id, fras }, () => {
      if (id && OBJ[id].oppningsbar) { delete S.oppen[id]; out(mall(OBJ[id].stangText || TEXTER.stangdNu, { objekt: id })); return; }
      out(id ? TEXTER.kanInteStanga : TEXTER.stangVad);
    });
  },
  läs(ord) {
    const fras = rensa(ord), id = hitta(fras);
    if (!id) return inteHar(fras);
    verb({ verb: "läs", objekt: id, fras }, () => {
      const o = OBJ[id];
      if (o.lasText) out(text(o.lasText, { objekt: id }));
      else if (o.lasbar) out(text(o.beskrivning, { objekt: id }));
      else out(TEXTER.ingetAttLasa);
    });
  },
  lyssna(ord) {
    const fras = rensa(ord.filter(x => !P.lyssna.includes(x)));
    verb({ verb: "lyssna", objekt: hitta(fras), fras }, () => out(text(TEXTER.lyssna)));
  },
  ge(ord, rad, delar) {
    const [a, b] = delar || delaVid(ord, P.ge);
    const id = hitta(a);
    if (!id) return inteHar(a);
    if (!bar(id)) return out(TEXTER.harInte);
    const t = b ? hitta(b) : gissaPerson();
    if (!t) return out(TEXTER.geVem);
    verb({ verb: "ge", objekt: id, mottagare: t, fras: a }, () => out(TEXTER.geIngen));
  },
  mata(ord) {
    const [vem, med] = delaVid(ord, P.mata);
    if (!med) return out(TEXTER.mataMed);
    V.ge([], null, [med, vem]);
  },
  visa(ord) {
    const [a, b] = delaVid(ord, P.visa);
    const id = hitta(a);
    if (!id) return inteHar(a);
    if (!bar(id)) return out(TEXTER.harInte);
    const t = b ? hitta(b) : gissaPerson();
    if (!t) return out(TEXTER.visaIngen);
    verb({ verb: "visa", objekt: id, mottagare: t, fras: a }, () => out(TEXTER.visaReaktion));
  },
  prata(ord) {
    const fras = delaVid(ord, P.prata)[1] || rensa(ord.filter(x => !P.prataOm.includes(x)));
    const t = hitta(fras) || gissaPerson();
    if (!t || !OBJ[t].person) return out(TEXTER.prataSjalv);
    verb({ verb: "prata", objekt: t, mottagare: t, fras }, () => out(TEXTER.prataInget));
  },
  ät(ord) {
    const fras = rensa(ord), id = hitta(fras);
    if (!id) return inteHar(fras);
    verb({ verb: "ät", objekt: id, fras }, () => out(TEXTER.at));
  },
  // "använd dyrken på dörren": äventyrets regler bestämmer vad som händer
  använd(ord) {
    const [a, b] = delaVid(ord, P.anvand);
    const id = hitta(a);
    if (!id) return inteHar(a);
    const t = b ? hitta(b) : null;
    if (b && !t) return inteHar(b);
    verb({ verb: "använd", objekt: id, mottagare: t, fras: a }, () => out(TEXTER.anvand));
  },
  klappa(ord) {
    const fras = rensa(ord);
    verb({ verb: "klappa", objekt: hitta(fras), fras }, () => out(TEXTER.klappa));
  },
  vänta() { verb({ verb: "vänta" }, () => out(valj(TEXTER.vanta))); },
  lukta() { verb({ verb: "lukta" }, () => out(text(RUM[S.room].lukt || TEXTER.lukta))); },
  gå(ord) { gaTill(ord); },
  åk(ord, rad) { const m = rad.match(new RegExp("\\b" + P.ak + "\\b (.+)$")); resa(m ? m[1] : rensa(ord || [])); },
};
// Verb som bara äventyret känner till: regler, annars "Det går inte."
function egetVerb(kanon, ord) {
  const fras = rensa(ord);
  verb({ verb: kanon, objekt: hitta(fras), fras }, () => out(TEXTER.ejMojligt));
}

// ---------------------------------------------------------------------------
//  Ordtolkaren
// ---------------------------------------------------------------------------
// intern = kommandot kommer från en regel (t.ex. "öppna skrivbordet" som öppnar lådan) och räknas inte som ett nytt drag.
function utfor(rad, intern = false) {
  let s = rad.toLowerCase().replace(/[.,!?;:"'()]/g, " ").replace(/\s+/g, " ").trim();
  if (!s) return out(TEXTER.tomtKommando);
  if (A.alias) for (const [fran, till] of Object.entries(A.alias)) if (s === fran || s.startsWith(fran + " ")) s = till + s.slice(fran.length);
  const w = s.split(" ");
  // Metakommandon räknas inte som drag
  if (!intern) {
    for (const [m, ord] of Object.entries(META)) if (ord.includes(w[0]) || ord.includes(s)) return meta(m, s);
    if (S.over) return out(TEXTER.spelSlut, "sys");
    S.moves++;
    raknaDrag = true;
  }
  if (RIKTNINGAR[w[0]] && w.length === 1) return ga(RIKTNINGAR[w[0]]);
  // Verb på två ord först (t.ex. "ta på", "lås upp"), sedan ett ord
  let kanon = VERB[w[0] + " " + w[1]], resten = w.slice(2);
  if (!kanon) { kanon = VERB[w[0]]; resten = w.slice(1); }
  if (kanon) {
    if (V[kanon]) V[kanon](resten, s);
    else egetVerb(kanon, resten);
    if (!raknaDrag && !intern) { S.moves--; raknaDrag = true; }
    return;
  }
  if (!intern) S.moves--;
  out(mall(TEXTER.okantOrd, { ord: w[0] }));
}

// ---------------------------------------------------------------------------
//  Metakommandon: hjälp, ledtråd, poäng, spara, ladda, bild, ljud, omstart
// ---------------------------------------------------------------------------
function meta(m, rad) {
  switch (m) {
    case "hjälp":
      if (klicklage) { TEXTER.hjalpKlick.forEach(t => out(t)); return; }
      TEXTER.hjalp.forEach(t => out(t)); out(TEXTER.hjalpOvrigt, "sys"); return;
    case "ledtråd": return ledtrad();
    case "poäng": return poangRapport();
    case "spara": return spara();
    case "ladda": return ladda();
    case "bild": return vaxlaBilder();
    case "ljud": { const pa = Ljud.vaxlaLjud(); visaLjudknapp(); return out(pa ? TEXTER.ljudPa : TEXTER.ljudAv, "sys"); }
    case "musik": { const pa = Ljud.vaxlaMusik(); return out(pa ? TEXTER.musikPa : TEXTER.musikAv, "sys"); }
    case "omstart": return fragaOmstart();
    case "språk": {
      const w = (rad || "").split(" ").pop();
      return bytSprak(["english", "engelska"].includes(w) ? "en" : ["svenska", "swedish"].includes(w) ? "sv" : null);
    }
  }
}
// Byter språk mitt i spelet (eller till ett visst språk). Tillståndet är detsamma på alla språk.
function bytSprak(till, tyst) {
  if (SPRAKLISTA.length < 2) return;
  const i = SPRAKLISTA.indexOf(SPRAK);
  SPRAK = till && SPRAKLISTA.includes(till) ? till : SPRAKLISTA[(i + 1) % SPRAKLISTA.length];
  try { localStorage.setItem(SPRAKNYCKEL, SPRAK); } catch (e) {}
  tillampaSprak();
  uppdateraGranssnitt();
  if (tyst) return;
  out(TEXTER.sprakBytt, "sys");
  titta();
}
function uppdateraGranssnitt() {
  document.title = A.titel;
  const t = document.querySelector("header.status .title"); if (t) t.textContent = A.titel;
  const mk = document.getElementById("menyknapp"); if (mk) mk.textContent = TEXTER.meny;
  input.placeholder = TEXTER.inmatning;
  samtalsval.setAttribute("aria-label", TEXTER.svarAria);
  if (omstartDialog) { omstartDialog.remove(); omstartDialog = null; }
  scen.senaste = "";
  visaLjudknapp();
  uppdateraStatus();
}
function ledtrad() {
  const l = (A.ledtradar || []).find(x => uppfyllt(x.om));
  if (l) out(mall(TEXTER.ledtrad, { text: text(l.text) }), "sys");
}
function poangRapport() {
  out(mall(TEXTER.poangRapport));
  const fatt = Object.keys(S.scored).filter(k => POANG[k]).map(k => POANG[k][1]);
  if (fatt.length) out(mall(TEXTER.poangHittills, { lista: lista(fatt) }), "sys");
  const r = (A.rangar || []).find(([min]) => S.score >= min);
  if (r) out(mall(TEXTER.rang, { rang: r[1] }), "sys");
}
const SPARNYCKEL = NYCKEL + "-sparning";
// Spelet sparas också automatiskt efter varje drag, så att man fortsätter där man var när sidan laddas om.
// SPARA och LADDA är en separat sparning som spelaren själv styr över.
const PAGAR_NYCKEL = NYCKEL + "-pagar";
let autosparaPa = false;
function autospara() {
  if (!autosparaPa) return;
  try {
    if (S.over) localStorage.removeItem(PAGAR_NYCKEL);
    else localStorage.setItem(PAGAR_NYCKEL, JSON.stringify(S));
  } catch (e) {}
}
function pagaendeSpel() {
  try {
    const raw = localStorage.getItem(PAGAR_NYCKEL);
    return raw ? Object.assign(nyttTillstand(), JSON.parse(raw)) : null;
  } catch (e) { return null; }
}
function spara() {
  try { localStorage.setItem(SPARNYCKEL, JSON.stringify(S)); out(TEXTER.sparat, "sys"); }
  catch (e) { out(TEXTER.kanInteSpara, "sys"); }
}
function ladda() {
  try {
    const raw = localStorage.getItem(SPARNYCKEL);
    if (!raw) return out(TEXTER.ingetSparat, "sys");
    S = Object.assign(nyttTillstand(), JSON.parse(raw));
    spelOmgang++;
    out(TEXTER.laddat, "sys");
    titta();
  } catch (e) { out(TEXTER.kanInteLadda, "sys"); }
}
function intro() {
  for (const d of A.intro || []) {
    if (typeof d === "string") out(d);
    else out(d.text, d.klass);
  }
  titta();
}
// Fråga innan spelet börjar om, utom när det inte finns något att förlora
let omstartDialog = null;
function fragaOmstart() {
  if (S.over || S.moves === 0 || typeof HTMLDialogElement === "undefined") return omstart();
  if (!omstartDialog) {
    omstartDialog = document.createElement("dialog");
    omstartDialog.className = "bekrafta";
    omstartDialog.setAttribute("aria-labelledby", "bekrafta-rubrik");
    omstartDialog.innerHTML = `<h2 id="bekrafta-rubrik"></h2><p></p>
      <div class="knappar"><button type="button" class="nej"></button><button type="button" class="ja"></button></div>`;
    omstartDialog.querySelector(".nej").addEventListener("click", () => omstartDialog.close("nej"));
    omstartDialog.querySelector(".ja").addEventListener("click", () => omstartDialog.close("ja"));
    omstartDialog.querySelector("h2").textContent = TEXTER.omstartRubrik;
    omstartDialog.querySelector("p").textContent = TEXTER.omstartFraga;
    omstartDialog.querySelector(".nej").textContent = TEXTER.omstartNej;
    omstartDialog.querySelector(".ja").textContent = TEXTER.omstartJa;
    omstartDialog.addEventListener("click", e => { if (e.target === omstartDialog) omstartDialog.close("nej"); });   // tryck utanför rutan
    omstartDialog.addEventListener("close", () => {
      if (omstartDialog.returnValue === "ja") { omstart(); uppdateraStatus(); scrollTill(null); }
      else { out(TEXTER.omstartAvbruten, "sys"); }
      if (!pekskarm && !klicklage) input.focus();
    });
    document.body.appendChild(omstartDialog);
  }
  omstartDialog.returnValue = "";
  omstartDialog.showModal();
  omstartDialog.querySelector(".nej").focus();
}
function omstart() {
  spelOmgang++;
  S = nyttTillstand();
  logEl.innerHTML = "";
  intro();
}
function uppdateraStatus() {
  uppdateraScen();
  Ljud.miljo(S.room);
  document.getElementById("where").textContent = RUM[S.room].namn;
  document.getElementById("nums").textContent = mall(TEXTER.status);
  uppdateraAgodelar();
  ritaSamtalsval();
  autospara();
}

// ---------------------------------------------------------------------------
//  Repliker: orden skrivs ut i takt med rösten
// ---------------------------------------------------------------------------
function replik(h) {
  const el = out("", "replik pratar");
  const omgang = spelOmgang;
  const tt = D.texttider || {}, rnamn = tt[h.replik + "_" + SPRAK] ? h.replik + "_" + SPRAK : h.replik;
  const delar = tt[rnamn] || [];
  if (!delar.length) { el.textContent = "””"; gor(h.sedan); return; }
  const ord = [];
  for (const [t0, t1, mening] of delar) {
    let acc = 0;
    for (const o of mening.split(" ")) { ord.push([t0 + (t1 - t0) * acc / mening.length, o]); acc += o.length + 1; }
  }
  const slut = delar[delar.length - 1][1] + 0.4;
  Ljud.effekt(h.ljud || rnamn).then(f => {
    const t0 = performance.now() + (f == null ? -(delar[0][0] - 0.4) : f) * 1000;
    let i = 0;
    const steg = () => {
      if (omgang !== spelOmgang) return;
      const t = (performance.now() - t0) / 1000;
      let nytt = false;
      while (i < ord.length && ord[i][0] <= t) { i++; nytt = true; }
      if (nytt) {
        el.textContent = "”" + ord.slice(0, i).map(o => o[1]).join(" ") + (i === ord.length ? "”" : "");
        if (!pekskarm) scroller.scrollTop = scroller.scrollHeight;
      }
      if (t >= slut) {
        el.classList.remove("pratar");
        ljudFordrojning = 0;
        gor(h.sedan);
        uppdateraStatus();
        if (!pekskarm) scrollDown();
        return;
      }
      setTimeout(steg, 40);
    };
    steg();
  });
}

// ---------------------------------------------------------------------------
//  Bilder och animationer
// ---------------------------------------------------------------------------
const BD = Object.assign({ palett: [], bilder: {}, foto: {} }, D.bilder || {});
const BREDD = BD.bredd || 192, HOJD = BD.hojd || 120;
const FARG = BD.palett.map(([r, g, b]) => `rgb(${r},${g},${b})`);
for (const anims of Object.values(BD.bilder)) {
  for (const a of anims) {
    a.ramar = a.ramar.map(str => {
      if (typeof str !== "string") return str;
      const bin = atob(str), ut = new Uint16Array(bin.length);
      for (let i = 0; i < bin.length; i += 3) {
        const pos = (bin.charCodeAt(i) << 8) | bin.charCodeAt(i + 1);
        ut[i] = pos % BREDD; ut[i + 1] = Math.floor(pos / BREDD); ut[i + 2] = bin.charCodeAt(i + 2);
      }
      return ut;
    });
  }
}
const cv = document.getElementById("scenbild");
cv.width = BREDD; cv.height = HOJD;
const scen = { namn: null, bas: null, klar: false, start: 0, senaste: "", raf: 0 };
const BILD_KEY = NYCKEL + "-bilder";
let visaBilder = true;
try { visaBilder = localStorage.getItem(BILD_KEY) !== "av"; } catch (e) {}

// Fotoläget: högupplösta bilder (BD.foto) med lager som läggs ovanpå grundbilden när de syns
const FOTO = BD.foto || {};
const fotoCache = {};
function laddaFoto(fil) {
  if (!fotoCache[fil]) {
    fotoCache[fil] = new Promise(ok => {
      const img = new Image();
      img.onload = () => ok(img);
      img.onerror = () => ok(null);
      img.src = bildvag("bilder/" + fil);
    });
  }
  return fotoCache[fil];
}
// Ett lager syns om rummets lager-villkor stämmer, annars om föremålet med samma namn finns här (och inte bärs)
function lagerSyns(namn) {
  const v = (RUM[S.room].lager || {})[namn];
  if (v !== undefined) return uppfyllt(v);
  return !!(OBJ[namn] && inom(namn) && !bar(namn));
}
function synligaLager(namn) {
  return (FOTO[namn].lager || []).filter(l => lagerSyns(l.namn));
}
function uppdateraScen() {
  const fig = document.getElementById("scen");
  const namn = RUM[S.room].bild;
  if (!namn || !visaBilder) { fig.hidden = true; stoppaAnim(); Effekter.stoppa(); scen.namn = null; return; }
  fig.hidden = false;
  const foto = FOTO[namn];
  cv.classList.toggle("foto", !!foto);
  if (foto) {
    stoppaAnim();
    if (cv.width !== foto.bredd || cv.height !== foto.hojd) { cv.width = foto.bredd; cv.height = foto.hojd; }
    anpassaScen();
    const lager = synligaLager(namn);
    const nyckel = namn + "|" + lager.map(l => l.namn).join(",");
    Effekter.satt(RUM[S.room].effekter, A.effekter);
    if (scen.senaste === nyckel) return;
    const ny = scen.namn !== namn;
    scen.namn = namn; scen.senaste = nyckel;
    cv.setAttribute("aria-label", RUM[S.room].namn);
    cv.dataset.bild = namn;
    Promise.all([laddaFoto(foto.fil), ...lager.map(l => laddaFoto(l.fil))]).then(([bas, ...bilder]) => {
      if (scen.senaste !== nyckel || !bas) return;
      const ctx = cv.getContext("2d");
      ctx.drawImage(bas, 0, 0, foto.bredd, foto.hojd);
      lager.forEach((l, i) => { if (bilder[i]) ctx.drawImage(bilder[i], l.x, l.y); });
      scen.klar = true;
      if (ny) { cv.classList.remove("tona"); void cv.offsetWidth; cv.classList.add("tona"); }
    });
    return;
  }
  Effekter.stoppa();
  if (cv.width !== BREDD || cv.height !== HOJD) { cv.width = BREDD; cv.height = HOJD; }
  anpassaScen();
  if (scen.namn !== namn) {
    scen.namn = namn; scen.klar = false; scen.senaste = "";
    cv.setAttribute("aria-label", mall(TEXTER.bildAria, { namn: RUM[S.room].namn }));
    cv.dataset.bild = namn;   // för automatiska tester
    const img = new Image();
    img.onload = () => {
      if (scen.namn !== namn) return;
      scen.bas = img; scen.klar = true; scen.start = performance.now();
      ritaScen(true); startaAnim();
    };
    img.src = bildvag("bilder/" + namn + ".png");
    cv.classList.remove("ritar"); void cv.offsetWidth; cv.classList.add("ritar");
  } else { ritaScen(true); startaAnim(); }
}
function ramIndex(anim, t) {
  const n = anim.slinga || anim.ms.length;
  let r = t % anim.ms.slice(0, n).reduce((a, b) => a + b, 0);
  for (let i = 0; i < n; i++) { if (r < anim.ms[i]) return i; r -= anim.ms[i]; }
  return 0;
}
// Rummets "animationer" kan låsa en animation på en viss ruta: { namn: [{ om, ram }] }
function lastRam(namn) {
  const regler = (RUM[S.room].animationer || {})[namn];
  if (!regler) return null;
  const r = regler.find(x => uppfyllt(x.om));
  return r ? r.ram : null;
}
function ritaScen(tvinga) {
  if (!scen.klar) return;
  const anims = BD.bilder[scen.namn] || [];
  const t = performance.now() - scen.start;
  const val = anims.map(a => {
    const fast = lastRam(a.namn);
    if (fast !== null && fast !== undefined) return fast;
    return rorelseOk ? ramIndex(a, t) : -1;
  });
  const nyckel = val.join(",");
  if (!tvinga && nyckel === scen.senaste) return;
  scen.senaste = nyckel;
  const ctx = cv.getContext("2d");
  ctx.drawImage(scen.bas, 0, 0);
  anims.forEach((a, i) => {
    if (val[i] < 0) return;
    const p = a.ramar[val[i]];
    for (let k = 0; k < p.length; k += 3) { ctx.fillStyle = FARG[p[k + 2]]; ctx.fillRect(p[k], p[k + 1], 1, 1); }
  });
}
function startaAnim() {
  if (scen.raf || !rorelseOk) return;
  const loop = () => { ritaScen(); scen.raf = requestAnimationFrame(loop); };
  scen.raf = requestAnimationFrame(loop);
}
function stoppaAnim() { cancelAnimationFrame(scen.raf); scen.raf = 0; }
// Heltalsskalning så att alla pixlar blir lika stora. På mobil i stående läge fyller bilden bredden.
function anpassaScen() {
  const vw = document.documentElement.clientWidth || window.innerWidth;
  const bw = cv.width, bh = cv.height;
  if (vw < 700 && window.innerHeight > window.innerWidth) {
    cv.style.width = vw + "px";
    cv.style.height = Math.round(vw * bh / bw) + "px";
    Effekter.storlek();
    return;
  }
  if (cv.classList.contains("foto")) {
    // Foton skalas fritt (ingen heltalsskalning), men får inte ta mer än en del av höjden
    const maxW = Math.min(vw, 1280), maxH = window.innerHeight * (A.bildhojd || 0.36);
    const w = Math.round(Math.min(maxW, maxH * bw / bh));
    cv.style.width = w + "px";
    cv.style.height = Math.round(w * bh / bw) + "px";
    Effekter.storlek();
    return;
  }
  const maxW = Math.min(window.innerWidth, 1200), maxH = window.innerHeight * 0.36;
  let k = Math.floor(Math.min(maxW / BREDD, maxH / HOJD));
  if (k < 1) k = 1;
  if (k < 2 && maxW >= BREDD * 2) k = 2;
  cv.style.width = BREDD * k + "px";
  cv.style.height = HOJD * k + "px";
}
window.addEventListener("resize", anpassaScen);
function vaxlaBilder() {
  visaBilder = !visaBilder;
  try { localStorage.setItem(BILD_KEY, visaBilder ? "pa" : "av"); } catch (e) {}
  out(visaBilder ? TEXTER.bilderPa : TEXTER.bilderAv, "sys");
  uppdateraScen();
}

// ---------------------------------------------------------------------------
//  Effekter i bilden (fotoläget): snö, regn, dimma, flimmer och filmkorn.
//  rum.effekter (och A.effekter för alla rum) är en lista med namn eller { typ, mangd, omrade: [x0, y0, x1, y1] }
//  där omrade är andelar av bilden (t.ex. bara utsikten genom ett fönster).
// ---------------------------------------------------------------------------
const Effekter = (() => {
  const fx = document.createElement("canvas");
  fx.id = "scenfx"; fx.setAttribute("aria-hidden", "true");
  document.getElementById("scen").appendChild(fx);
  const c = fx.getContext("2d");
  let lista = [], nyckel = "", raf = 0, senast = 0, partiklar = [], korn = [];
  function storlek() {
    const r = cv.getBoundingClientRect(), f = document.getElementById("scen").getBoundingClientRect();
    fx.style.left = (r.left - f.left) + "px"; fx.style.top = (r.top - f.top) + "px";
    fx.style.width = r.width + "px"; fx.style.height = r.height + "px";
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    fx.width = Math.max(1, Math.round(r.width * dpr)); fx.height = Math.max(1, Math.round(r.height * dpr));
  }
  function skapaKorn() {
    korn = [];
    for (let k = 0; k < 4; k++) {
      const n = document.createElement("canvas"); n.width = n.height = 128;
      const nc = n.getContext("2d"), d = nc.createImageData(128, 128);
      for (let i = 0; i < d.data.length; i += 4) { const v = Math.random() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
      nc.putImageData(d, 0, 0); korn.push(n);
    }
  }
  function normal(e) {
    const o = typeof e === "string" ? { typ: e } : Object.assign({}, e);
    o.mangd = o.mangd === undefined ? 1 : o.mangd;
    o.omrade = o.omrade || [0, 0, 1, 1];
    return o;
  }
  function satt(egna, alla) {
    const ny = [...(alla || []), ...(egna || [])].map(normal);
    const k = JSON.stringify(ny);
    if (k === nyckel) { if (!raf && ny.length && rorelseOk) starta(); return; }
    nyckel = k; lista = ny;
    partiklar = lista.map(e => {
      const n = e.typ === "sno" ? Math.round(160 * e.mangd) : e.typ === "regn" ? Math.round(220 * e.mangd) : e.typ === "dimma" ? Math.round(7 * e.mangd) : 0;
      return Array.from({ length: n }, () => ({ x: Math.random(), y: Math.random(), z: 0.3 + Math.random() * 0.7, f: Math.random() * 6.28 }));
    });
    storlek();
    if (lista.length && rorelseOk) starta(); else { stoppa(); }
  }
  function rita(nu) {
    const dt = Math.min(0.05, (nu - senast) / 1000 || 0); senast = nu;
    const W = fx.width, H = fx.height;
    c.clearRect(0, 0, W, H);
    lista.forEach((e, i) => {
      const [x0, y0, x1, y1] = e.omrade, ox = x0 * W, oy = y0 * H, ow = (x1 - x0) * W, oh = (y1 - y0) * H;
      c.save(); c.beginPath(); c.rect(ox, oy, ow, oh); c.clip();
      if (e.typ === "sno") {
        c.fillStyle = "rgba(235, 238, 245, 0.75)";
        for (const p of partiklar[i]) {
          p.y += dt * 0.05 * (0.4 + p.z); p.f += dt * (0.6 + p.z);
          p.x += dt * 0.01 * Math.sin(p.f) + dt * 0.006;
          if (p.y > 1.02) { p.y = -0.02; p.x = Math.random(); }
          if (p.x > 1.02) p.x = -0.02;
          const r = (0.6 + p.z * 1.8) * W / 900;
          c.globalAlpha = 0.25 + p.z * 0.55;
          c.beginPath(); c.arc(ox + p.x * ow, oy + p.y * oh, r, 0, 6.283); c.fill();
        }
      } else if (e.typ === "regn") {
        c.strokeStyle = "rgba(200, 205, 215, 0.28)"; c.lineWidth = Math.max(1, W / 1200);
        c.beginPath();
        for (const p of partiklar[i]) {
          p.y += dt * 1.4 * (0.5 + p.z); p.x -= dt * 0.12;
          if (p.y > 1.05) { p.y = -0.05; p.x = Math.random() * 1.1; }
          const l = 0.02 + p.z * 0.03;
          c.moveTo(ox + p.x * ow, oy + p.y * oh); c.lineTo(ox + (p.x - l * 0.15) * ow, oy + (p.y + l) * oh);
        }
        c.stroke();
      } else if (e.typ === "dimma") {
        for (const p of partiklar[i]) {
          p.x += dt * 0.008 * (0.5 + p.z);
          if (p.x > 1.4) p.x = -0.4;
          const cx = ox + p.x * ow, cy = oy + (0.35 + p.y * 0.6) * oh, r = (0.25 + p.z * 0.35) * ow;
          const g = c.createRadialGradient(cx, cy, 0, cx, cy, r);
          g.addColorStop(0, `rgba(205, 210, 220, ${0.10 * e.mangd})`); g.addColorStop(1, "rgba(205, 210, 220, 0)");
          c.fillStyle = g; c.fillRect(cx - r, cy - r, 2 * r, 2 * r);
        }
      } else if (e.typ === "flimmer") {
        const v = Math.max(0, Math.sin(nu / 97) * Math.sin(nu / 23) * 0.5 + (Math.random() - 0.5) * 0.4) * 0.12 * e.mangd;
        c.fillStyle = `rgba(0, 0, 0, ${v})`; c.fillRect(ox, oy, ow, oh);
      } else if (e.typ === "korn") {
        if (!korn.length) skapaKorn();
        c.globalAlpha = 0.07 * e.mangd; c.globalCompositeOperation = "overlay";
        const k = korn[Math.floor(nu / 60) % korn.length];
        const pat = c.createPattern(k, "repeat");
        c.translate(Math.random() * 128, Math.random() * 128);
        c.fillStyle = pat; c.fillRect(-128, -128, W + 256, H + 256);
      }
      c.restore();
    });
    raf = requestAnimationFrame(rita);
  }
  function starta() { if (!raf) { senast = performance.now(); raf = requestAnimationFrame(rita); } }
  function stoppa() { cancelAnimationFrame(raf); raf = 0; c.clearRect(0, 0, fx.width, fx.height); }
  document.addEventListener("visibilitychange", () => { if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else if (lista.length && rorelseOk && !document.getElementById("scen").hidden) starta(); });
  return { satt, stoppa, storlek };
})();

// ---------------------------------------------------------------------------
//  Ljud: musik, miljöljud och effekter (filer i ljud/, spelas med Web Audio)
// ---------------------------------------------------------------------------
const Ljud = (() => {
  const L = A.ljud || {};
  const KEY = NYCKEL + "-ljud-v2";
  const inst = { ljud: true, musik: true };
  try { Object.assign(inst, JSON.parse(localStorage.getItem(KEY)) || {}); } catch (e) {}
  const sparaInst = () => { try { localStorage.setItem(KEY, JSON.stringify(inst)); } catch (e) {} };
  const AC = window.AudioContext || window.webkitAudioContext;
  const MUSIKNIVA = L.musikniva || 0.42;
  const MILJO = L.miljo || {};
  const EFFEKTVOLYM = L.effektvolym || {};
  const SLINGOR = D.slingor || {};
  let ctx = null, master, musikBus, miljoBus, sfxBus;
  let rum = null, lager = [], handelser = [], musikKalla = null;
  const buffertar = {}, langder = {};
  const slump = (a, b) => a + Math.random() * (b - a);
  function bygg() {
    try { if (navigator.audioSession) navigator.audioSession.type = "playback"; } catch (e) {}
    ctx = new AC();
    master = ctx.createGain(); master.gain.value = inst.ljud ? 1 : 0; master.connect(ctx.destination);
    musikBus = ctx.createGain(); musikBus.gain.value = 0; musikBus.connect(master);
    miljoBus = ctx.createGain(); miljoBus.gain.value = 0.85; miljoBus.connect(master);
    sfxBus = ctx.createGain(); sfxBus.gain.value = 1; sfxBus.connect(master);
  }
  function ladda(namn) {
    if (!buffertar[namn]) {
      buffertar[namn] = fetch(D.ljudfiler ? (D.ljudfiler[namn] || "ljud/" + namn + ".mp3") : (A.ljudmapp || "ljud/") + namn + ".mp3")
        .then(r => { if (!r.ok) throw new Error(r.status); return r.arrayBuffer(); })
        .then(data => new Promise((ok, fel) => ctx.decodeAudioData(data, ok, fel)))
        .then(buf => { langder[namn] = buf.duration; return buf; })
        .catch(() => null);
    }
    return buffertar[namn];
  }
  // mp3 kan ha lite tystnad i början; loopa exakt den längd generatorn angav.
  function slingpunkter(buf, namn) {
    const n44 = SLINGOR[namn] || 0;
    if (!n44) return [0, buf.duration];
    const n = Math.round(n44 * buf.sampleRate / 44100);
    if (buf.length < n) return [0, buf.duration];
    const d = buf.getChannelData(0);
    let start = 0;
    const max = Math.min(buf.length - n, 4096);
    while (start < max && Math.abs(d[start]) < 1e-4) start++;
    return [start / buf.sampleRate, (start + n) / buf.sampleRate];
  }
  function spelaSlinga(namn, buss, vol, fadein = 1.2) {
    const g = ctx.createGain(); g.gain.value = 0; g.connect(buss);
    const post = { g, kalla: null, stoppad: false };
    ladda(namn).then(buf => {
      if (!buf || post.stoppad) return;
      const s = ctx.createBufferSource();
      s.buffer = buf; s.loop = true;
      const [a, b] = slingpunkter(buf, namn);
      s.loopStart = a; s.loopEnd = b;
      s.connect(g);
      s.start(ctx.currentTime + 0.05, a + (buss === musikBus ? 0 : Math.random() * Math.max(0, b - a - 1)));
      g.gain.setTargetAtTime(vol, ctx.currentTime, fadein / 3);
      post.kalla = s;
    });
    return post;
  }
  function stoppaSlinga(post, fadeut = 1.2) {
    post.stoppad = true;
    const nu = ctx.currentTime;
    post.g.gain.cancelScheduledValues(nu);
    post.g.gain.setTargetAtTime(0, nu, fadeut / 3);
    if (post.kalla) post.kalla.stop(nu + fadeut + 0.5);
  }
  function spelaEn(namn, vid, vol, buss = sfxBus) {
    return ladda(namn).then(buf => {
      if (!buf) return null;
      const s = ctx.createBufferSource(), g = ctx.createGain();
      s.buffer = buf; g.gain.value = vol;
      s.connect(g); g.connect(buss);
      const nar = Math.max(ctx.currentTime + 0.02, vid);
      s.start(nar);
      return nar;
    });
  }
  const musikNiva = () => !inst.musik ? 0 : (MILJO[rum] && MILJO[rum].dampaMusik ? MUSIKNIVA * 0.15 : MUSIKNIVA);
  function startaMusik() {
    if (!L.musik) return;
    if (!musikKalla) musikKalla = spelaSlinga(L.musik, musikBus, 1, 0.5);
    musikBus.gain.setTargetAtTime(musikNiva(), ctx.currentTime, 0.8);
  }
  function bytMiljo(id) {
    if (id === rum) return;
    rum = id;
    lager.forEach(l => stoppaSlinga(l));
    const m = MILJO[id] || {};
    lager = (m.slingor || []).map(([namn, vol]) => spelaSlinga(namn, miljoBus, vol));
    const nu = ctx.currentTime;
    handelser = (m.handelser || []).map(([namn, mellan, vol, om]) => ({ namn, mellan, vol, om, nasta: nu + slump(1.5, mellan) }));
    handelser.forEach(h => ladda(h.namn));
    musikBus.gain.setTargetAtTime(musikNiva(), nu, 0.8);
  }
  function tick() {
    if (!ctx || ctx.state !== "running") return;
    const nu = ctx.currentTime;
    for (const h of handelser) {
      if (nu >= h.nasta) {
        if (!h.om || uppfyllt(h.om)) spelaEn(h.namn, nu, h.vol * slump(0.7, 1), miljoBus);
        h.nasta = nu + h.mellan * slump(0.6, 1.4);
      }
    }
  }
  return {
    vakna() {
      if (!AC) return;
      if (!ctx) {
        try { bygg(); } catch (e) { return; }
        setInterval(tick, 250);
        (L.forladda || Object.keys(EFFEKTVOLYM)).forEach(ladda);
      }
      if (ctx.state === "suspended" && inst.ljud && !document.hidden) ctx.resume();
      startaMusik();
      if (S) bytMiljo(S.room);
    },
    miljo(id) { if (ctx) bytMiljo(id); },
    // Svarar med hur många sekunder det dröjer innan ljudet börjar, eller null om inget spelas.
    effekt(namn, fordrojning = 0) {
      if (!ctx || !inst.ljud || ctx.state !== "running") return Promise.resolve(null);
      return spelaEn(namn, ctx.currentTime + 0.03 + fordrojning, EFFEKTVOLYM[namn] || 0.8)
        .then(nar => nar == null ? null : Math.max(0, nar - ctx.currentTime));
    },
    langd(namn, reserv) { return langder[namn] || reserv; },
    vaxlaLjud() {
      inst.ljud = !inst.ljud; sparaInst(); this.vakna();
      if (ctx) { master.gain.setTargetAtTime(inst.ljud ? 1 : 0, ctx.currentTime, 0.1); if (inst.ljud) ctx.resume(); }
      return inst.ljud;
    },
    vaxlaMusik() {
      inst.musik = !inst.musik; sparaInst(); this.vakna();
      if (ctx) musikBus.gain.setTargetAtTime(musikNiva(), ctx.currentTime, 0.4);
      return inst.musik;
    },
    get pa() { return inst.ljud; },
    get musik() { return inst.musik; },
    pausa(p) { if (!ctx) return; if (p) ctx.suspend(); else if (inst.ljud) ctx.resume(); },
    get status() { return ctx ? { tillstand: ctx.state, rum, slingor: lager.length, musik: !!(musikKalla && musikKalla.kalla) } : null; },
  };
})();
let startskarmVisas = false;
["pointerdown", "touchend", "click", "keydown"].forEach(ev => document.addEventListener(ev, () => { if (!startskarmVisas) Ljud.vakna(); }, { passive: true }));
document.addEventListener("visibilitychange", () => Ljud.pausa(document.hidden));
function visaLjudknapp() {
  const b = document.getElementById("ljudknapp");
  if (!b) return;
  b.textContent = Ljud.pa ? TEXTER.ljudknappPa : TEXTER.ljudknappAv;
  b.setAttribute("aria-pressed", String(Ljud.pa));
}

// ---------------------------------------------------------------------------
//  Startskärmen
// ---------------------------------------------------------------------------
// Långa titlar krymps så att de får plats i bredden (t.ex. på en smal mobil)
function anpassaTitel() {
  const t = document.querySelector("#splashtitel .titel");
  if (!t) return;
  t.style.fontSize = "";
  const max = Math.min(window.innerWidth, document.documentElement.clientWidth || window.innerWidth) * 0.92;
  let fs = parseFloat(getComputedStyle(t).fontSize);
  for (let i = 0; i < 40 && t.scrollWidth > max && fs > 12; i++) { fs *= 0.95; t.style.fontSize = fs + "px"; }
}
function visaStartskarm() {
  const sp = document.getElementById("splash");
  startskarmVisas = true;
  anpassaTitel();
  window.addEventListener("resize", anpassaTitel);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(anpassaTitel);
  let stangd = false, raf = 0;
  const cvr = document.getElementById("splashregn");
  if (cvr && rorelseOk && cvr.getContext) {
    const c = cvr.getContext("2d");
    const droppar = Array.from({ length: 140 }, () => ({ x: Math.random(), y: Math.random(), v: 0.6 + Math.random() * 0.8, l: 0.02 + Math.random() * 0.03 }));
    let senast = performance.now();
    const rita = nu => {
      const dt = Math.min(0.05, (nu - senast) / 1000); senast = nu;
      const dpr = window.devicePixelRatio || 1;
      const w = cvr.width = cvr.clientWidth * dpr, h = cvr.height = cvr.clientHeight * dpr;
      c.clearRect(0, 0, w, h);
      c.strokeStyle = "rgba(210, 205, 195, 0.22)"; c.lineWidth = Math.max(1, dpr * 0.8);
      c.beginPath();
      for (const d of droppar) {
        d.y += d.v * dt * 1.6; d.x -= d.v * dt * 0.25;
        if (d.y > 1.05) { d.y = -0.05; d.x = Math.random() * 1.1; }
        c.moveTo(d.x * w, d.y * h); c.lineTo((d.x - d.l * 0.2) * w, (d.y + d.l) * h);
      }
      c.stroke();
      raf = requestAnimationFrame(rita);
    };
    raf = requestAnimationFrame(rita);
  }
  const stang = () => {
    if (stangd) return;
    stangd = true; startskarmVisas = false;
    Ljud.vakna();
    sp.classList.add("borta");
    setTimeout(() => { sp.hidden = true; cancelAnimationFrame(raf); }, 950);
    if (!pekskarm) input.focus();
  };
  // Språkval på startskärmen när äventyret finns på flera språk
  if (SPRAKLISTA.length > 1 && !sp.querySelector(".sprakval")) {
    const rad = document.createElement("div");
    rad.className = "sprakval";
    for (const l of SPRAKLISTA) {
      const b = document.createElement("button");
      b.type = "button"; b.textContent = SPRAKNAMN[l] || l; b.lang = l;
      b.setAttribute("aria-pressed", String(l === SPRAK));
      b.addEventListener("click", e => {
        e.stopPropagation();
        if (l !== SPRAK) {
          bytSprak(l, true);
          // skriv om det som redan står i loggen på det nya språket
          logEl.innerHTML = "";
          if (S.moves === 0) intro(); else { out(TEXTER.fortsatter, "sys"); titta(); }
          uppdateraStatus(); scrollTill(null);
          const tt = sp.querySelector(".titel"); if (tt && A.startskarm) tt.textContent = A.startskarm.titel || A.titel;
          const u = sp.querySelector(".under"); if (u && A.startskarm) u.textContent = A.startskarm.under || "";
          const o = sp.querySelector(".ort"); if (o && A.startskarm) o.textContent = A.startskarm.ort || "";
        }
        stang();
      });
      rad.appendChild(b);
    }
    sp.appendChild(rad);
  }
  // Bilden ligger kvar tills man klickar på den. Klicket startar också musiken.
  sp.addEventListener("click", stang);
  sp.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); stang(); } });
}

// ---------------------------------------------------------------------------
//  Klickläge (peka och klicka)
//  Ett klick bygger bara ett vanligt kommando ("öppna lådan", "ge dollarn till sal")
//  som går genom ordtolkaren och reglerna. Klicket har ingen egen spellogik, så
//  pusslen fungerar precis som när man skriver.
// ---------------------------------------------------------------------------
const YTOR = {};   // bildnamn -> { namn: [...], bredd, hojd, karta: Uint8Array(bredd * hojd) }
function laggTillYta(namn, y) {
  const b = y.bredd || BREDD, h = y.hojd || HOJD;
  const bin = atob(y.karta), karta = new Uint8Array(b * h);
  let p = 0;
  for (let i = 0; i < bin.length; i += 2) { karta.fill(bin.charCodeAt(i), p, p + bin.charCodeAt(i + 1)); p += bin.charCodeAt(i + 1); }
  YTOR[namn] = { namn: y.namn, bredd: b, hojd: h, karta };
}
for (const [namn, y] of Object.entries(BD.ytor || {})) laggTillYta(namn, y);
for (const [namn, f] of Object.entries(FOTO)) if (f.yta) laggTillYta(namn, f.yta);
// Läget bestäms av äventyret, inte av spelaren: "text" (skriv kommandon) eller "klick" (peka och klicka)
const klicklage = A.lage === "klick";

// Det namn som används i kommandon och etiketter, t.ex. "lådan"
const kallas = id => OBJ[id].klicknamn || OBJ[id].namn[1] || OBJ[id].namn[0];
const etikett = id => stor(kallas(id));

const scenFig = document.getElementById("scen");
const agodelar = document.createElement("div");
agodelar.className = "agodelar"; agodelar.id = "agodelar";
document.getElementById("quick").before(agodelar);
const namnskylt = document.createElement("div");
namnskylt.className = "namnskylt"; namnskylt.hidden = true;
scenFig.appendChild(namnskylt);
const meny = document.createElement("div");
meny.className = "klickmeny"; meny.hidden = true; meny.setAttribute("role", "menu");
document.body.appendChild(meny);

// Vad finns under en punkt i bilden?
function traff(e) {
  const y = YTOR[scen.namn];
  if (!y || !klicklage) return null;
  const r = cv.getBoundingClientRect();
  const px = Math.floor((e.clientX - r.left) / r.width * y.bredd), py = Math.floor((e.clientY - r.top) / r.height * y.hojd);
  if (px < 0 || py < 0 || px >= y.bredd || py >= y.hojd) return null;
  const v = y.karta[py * y.bredd + px];
  if (!v) return null;
  const namn = y.namn[v - 1];
  if (namn.startsWith("utgang:")) {
    const dir = namn.slice(7);
    return RUM[S.room].utgangar[dir] ? { utgang: dir } : null;
  }
  // Det man bär nås via ägodelsraden, inte via bilden
  return OBJ[namn] && inom(namn) && !bar(namn) ? { objekt: namn } : null;
}

function visaMeny(val, x, y, rubrik) {
  meny.innerHTML = "";
  if (rubrik) { const h = document.createElement("div"); h.className = "rubrik"; h.textContent = rubrik; meny.appendChild(h); }
  for (const [text, gor] of val) {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = text; b.setAttribute("role", "menuitem");
    b.addEventListener("click", ev => { ev.stopPropagation(); gor(); });
    meny.appendChild(b);
  }
  meny.hidden = false;
  const mw = meny.offsetWidth, mh = meny.offsetHeight;
  meny.style.left = Math.max(8, Math.min(window.innerWidth - mw - 8, x - mw / 2)) + "px";
  meny.style.top = Math.max(8, Math.min(window.innerHeight - mh - 8, y + 12)) + "px";
  const forsta = meny.querySelector("button");
  if (forsta && !pekskarm) forsta.focus({ preventScroll: true });
}
function stangMeny() { meny.hidden = true; }
const kor = cmd => () => { stangMeny(); skicka(cmd); };
const personerHar = () => Object.keys(OBJ).filter(id => OBJ[id].person && har(id) && !bar(id));

// Verben i menyn är allmänna för sorten av sak, aldrig lösningen på ett pussel.
function menyFor(id, x, y) {
  const o = OBJ[id], n = kallas(id), val = [[TEXTER.vUndersok, kor(kommando("undersok", n))]];
  // Föremål som också är en utgång, t.ex. en dörr: "Gå in"
  if (o.utgang && RUM[S.room].utgangar[o.utgang]) val.push([mall(TEXTER.vGa, { riktning: RIKTNINGSNAMN[o.utgang] }), kor(RIKTNINGSORD[o.utgang])]);
  if (o.person) val.push([TEXTER.vPrata, kor(kommando("prata", n))]);
  if (!bar(id) && !o.ejTa) val.push([TEXTER.vTa, kor(kommando("ta", n))]);
  if (o.oppningsbar) val.push(S.oppen[id] ? [TEXTER.vStang, kor(kommando("stang", n))] : [TEXTER.vOppna, kor(kommando("oppna", n))]);
  if (o.lasbar || o.lasText) val.push([TEXTER.vLas, kor(kommando("las", n))]);
  for (const v of o.klickverb || []) val.push([stor(v), kor(v + " " + n)]);
  if (o.behallare && (!o.oppningsbar || S.oppen[id])) {
    for (const inne of Object.keys(OBJ).filter(k => S.loc[k] === id)) val.push([mall(TEXTER.vTaSak, { sak: kallas(inne) }), kor(kommando("ta", kallas(inne)))]);
  }
  const saker = Object.keys(OBJ).filter(bar);
  if (o.person && saker.length) {
    val.push([TEXTER.vGe, () => visaMeny(saker.map(s => [etikett(s), kor(kommando("ge", kallas(s), n))]), x, y, mall(TEXTER.vGeVad, { namn: n }))]);
    val.push([TEXTER.vVisa, () => visaMeny(saker.map(s => [etikett(s), kor(kommando("visa", kallas(s), n))]), x, y, mall(TEXTER.vVisaVad, { namn: n }))]);
  }
  if (A.resor && A.resor.karta === id && A.resor.stationer[S.room]) {
    for (const [st, info] of Object.entries(A.resor.stationer)) if (st !== S.room && uppfyllt(info.om)) val.push([mall(TEXTER.vAk, { station: info.namn }), kor(kommando("ak", info.ord[0]))]);
  }
  if (bar(id)) {
    const mal = Object.keys(OBJ).filter(k => k !== id && (har(k) || bar(k) || (inom(k) && S.loc[k] !== "spelare")));
    if (mal.length) val.push([TEXTER.vAnvand, () => visaMeny(mal.map(m => [etikett(m), kor(kommando("anvand", n, kallas(m)))]), x, y, mall(TEXTER.vAnvandPa, { namn: n }))]);
    if (!o.ejSlapp) val.push([TEXTER.vSlapp, kor(kommando("slapp", n))]);
    const folk = personerHar();
    if (folk.length) {
      val.push([TEXTER.vGeTill, () => visaMeny(folk.map(p => [etikett(p), kor(kommando("ge", n, kallas(p)))]), x, y, mall(TEXTER.vGeTillVem, { namn: n }))]);
      val.push([TEXTER.vVisaFor, () => visaMeny(folk.map(p => [etikett(p), kor(kommando("visa", n, kallas(p)))]), x, y, mall(TEXTER.vVisaForVem, { namn: n }))]);
    }
  }
  visaMeny(val, x, y, etikett(id));
}

cv.addEventListener("click", e => {
  const t = traff(e);
  if (!t) {
    // Ett tryck på en tom del av bilden betyder "titta" (eller stänger en öppen meny)
    if (!meny.hidden) { stangMeny(); return; }
    if (klicklage) { e.stopPropagation(); skicka(KOMMANDO.titta); }
    return;
  }
  e.stopPropagation();
  if (t.utgang) { stangMeny(); skicka(RIKTNINGSORD[t.utgang]); return; }
  menyFor(t.objekt, e.clientX, e.clientY);
});
cv.addEventListener("pointermove", e => {
  if (e.pointerType !== "mouse") return;
  const t = traff(e);
  cv.style.cursor = t ? "pointer" : "";
  if (!t) { namnskylt.hidden = true; return; }
  namnskylt.textContent = t.utgang ? stor(mall(TEXTER.vGa, { riktning: RIKTNINGSNAMN[t.utgang] })) : etikett(t.objekt);
  namnskylt.hidden = false;
  const r = scenFig.getBoundingClientRect();
  namnskylt.style.left = (e.clientX - r.left) + "px";
  namnskylt.style.top = (e.clientY - r.top) + "px";
});
cv.addEventListener("pointerleave", () => { namnskylt.hidden = true; cv.style.cursor = ""; });
document.addEventListener("click", e => { if (!meny.hidden && !meny.contains(e.target)) stangMeny(); });
document.addEventListener("keydown", e => { if (e.key === "Escape") stangMeny(); });

// Utgångar som inte finns som klickytor i bilden visas som knappar, så att man aldrig fastnar.
function utgangarUtanYta() {
  const y = YTOR[RUM[S.room].bild];
  const iBilden = new Set((y ? y.namn : []).map(n => n.startsWith("utgang:") ? n.slice(7) : OBJ[n] && OBJ[n].utgang).filter(Boolean));
  const sedda = new Set(), ut = [];
  for (const [dir, till] of Object.entries(RUM[S.room].utgangar)) {
    if (iBilden.has(dir) || sedda.has(till)) continue;
    if ([...iBilden].some(d => RUM[S.room].utgangar[d] === till)) continue;
    sedda.add(till); ut.push(dir);
  }
  return ut;
}
const lasbarLista = document.createElement("div");
lasbarLista.className = "las-endast";
scenFig.appendChild(lasbarLista);
function uppdateraAgodelar() {
  document.body.classList.toggle("klicklage", klicklage);
  agodelar.hidden = !klicklage;
  if (!klicklage) { stangMeny(); return; }
  agodelar.innerHTML = "";
  const rad = (rubrik, knappar) => {
    const r = document.createElement("div"); r.className = "klickrad";
    const h = document.createElement("span"); h.className = "rubrik"; h.textContent = rubrik; r.appendChild(h);
    for (const [text, gor] of knappar) {
      const b = document.createElement("button"); b.type = "button"; b.textContent = text;
      b.addEventListener("click", e => { e.stopPropagation(); gor(b); });
      r.appendChild(b);
    }
    agodelar.appendChild(r);
  };
  const saker = Object.keys(OBJ).filter(bar);
  const vidKnapp = id => b => { const r = b.getBoundingClientRect(); menyFor(id, r.left + r.width / 2, r.top - 8); };
  lasbarLista.setAttribute("aria-label", TEXTER.sakerAria);
  rad(saker.length ? TEXTER.duBar : TEXTER.duBarInget, saker.map(id => [etikett(id), vidKnapp(id)]));
  const utg = utgangarUtanYta();
  if (utg.length) rad(TEXTER.gaRubrik, utg.map(d => [stor(RIKTNINGSNAMN[d]), () => { stangMeny(); skicka(RIKTNINGSORD[d]); }]));
  // Resor: om linjekartan inte är klickbar i bilden visas stationerna som knappar
  const yt = YTOR[RUM[S.room].bild];
  if (A.resor && A.resor.stationer[S.room] && !(yt && yt.namn.includes(A.resor.karta))) {
    rad(TEXTER.akRubrik, Object.entries(A.resor.stationer).filter(([st, info]) => st !== S.room && uppfyllt(info.om)).map(([, info]) => [info.namn, () => { stangMeny(); skicka(kommando("ak", info.ord[0])); }]));
  }
  // Saker i bilden, för skärmläsare (syns inte)
  const y = YTOR[RUM[S.room].bild];
  lasbarLista.innerHTML = "";
  for (const n of (y ? y.namn : [])) {
    const ok = n.startsWith("utgang:") ? RUM[S.room].utgangar[n.slice(7)] : (OBJ[n] && inom(n) && !bar(n));
    if (!ok) continue;
    const b = document.createElement("button"); b.type = "button";
    b.textContent = n.startsWith("utgang:") ? stor(mall(TEXTER.vGa, { riktning: RIKTNINGSNAMN[n.slice(7)] })) : etikett(n);
    b.addEventListener("click", e => { e.stopPropagation(); if (n.startsWith("utgang:")) skicka(RIKTNINGSORD[n.slice(7)]); else { const r = cv.getBoundingClientRect(); menyFor(n, r.left + r.width / 2, r.top + r.height / 2); } });
    lasbarLista.appendChild(b);
  }
}
// I klickläget ersätts inmatningsfältet och knappraden av en menyknapp.
if (klicklage) {
  document.body.classList.add("klicklage");
  document.getElementById("quick").remove();
  document.querySelector("header.status .wrap").insertAdjacentHTML("beforeend", '<button type="button" id="menyknapp" aria-haspopup="menu"></button>');
  document.getElementById("menyknapp").textContent = TEXTER.meny;
  document.getElementById("menyknapp").addEventListener("click", e => {
    e.stopPropagation();
    const r = e.currentTarget.getBoundingClientRect();
    const val = [
      [TEXTER.mLedtrad, kor(KOMMANDO.ledtrad)], [TEXTER.mPoang, kor(KOMMANDO.poang)], [TEXTER.mSpara, kor(KOMMANDO.spara)], [TEXTER.mLadda, kor(KOMMANDO.ladda)],
      [Ljud.pa ? TEXTER.mLjudAv : TEXTER.mLjudPa, kor(KOMMANDO.ljud)], [Ljud.musik ? TEXTER.mMusikAv : TEXTER.mMusikPa, kor(KOMMANDO.musik)],
    ];
    if (SPRAKLISTA.length > 1) val.push([TEXTER.mSprak, () => { stangMeny(); bytSprak(); }]);
    val.push([TEXTER.mHjalp, kor(KOMMANDO.hjalp)], [TEXTER.mOmstart, kor(KOMMANDO.omstart)]);
    visaMeny(val, r.left + r.width / 2, r.bottom, TEXTER.menyRubrik);
  });
}

// ---------------------------------------------------------------------------
//  Samtal: personer som man pratar med genom att välja vad man svarar
//  A.samtal = { id: { start: "nod", noder: { nod: { text, gor, val: [{ text, om, engang, gor, till }] } } } }
//  Handlingen { samtal: "id" } (eller { samtal: "id", nod: "nod" }) startar ett samtal. Ett val utan
//  "till" avslutar samtalet. Svaren visas som knappar, och i textläget också som en numrerad lista.
// ---------------------------------------------------------------------------
const samtalsval = document.createElement("div");
samtalsval.className = "samtalsval"; samtalsval.hidden = true; samtalsval.setAttribute("role", "group");
samtalsval.setAttribute("aria-label", TEXTER.svarAria);
logEl.after(samtalsval);   // svaren hamnar direkt efter texten, i den rullbara textytan
const samtalsNod = () => S.samtal && A.samtal && A.samtal[S.samtal.id] && A.samtal[S.samtal.id].noder[S.samtal.nod];
// En nod kan låna en annan nods svar med val: "nodnamn". Då visas svaren direkt efter
// nodens text, utan något "Något mer?" emellan, och redan ställda frågor (engang) är borta.
const valNyckel = (kalla, i) => S.samtal.id + "/" + kalla + "/" + i;
function samtalsAlternativ() {
  const n = samtalsNod();
  if (!n) return [];
  S.valda = S.valda || {};
  const kalla = typeof n.val === "string" ? n.val : S.samtal.nod;
  const lista = typeof n.val === "string" ? (A.samtal[S.samtal.id].noder[n.val] || {}).val : n.val;
  return (lista || []).map((v, i) => ({ v, i, kalla })).filter(({ v, i }) => (!v.om || uppfyllt(v.om)) && !(v.engang && S.valda[valNyckel(kalla, i)]));
}
function startaSamtal(id, nod) {
  if (!A.samtal || !A.samtal[id]) return;
  S.samtal = { id, nod: nod || A.samtal[id].start };
  visaNod();
}
function visaNod() {
  const n = samtalsNod(), dettaSamtal = S.samtal;
  if (!n) return avslutaSamtal();
  if (n.text !== undefined) { const t = text(n.text); if (t) out(t); }
  if (n.gor) gor(n.gor);
  if (S.samtal !== dettaSamtal) return;          // handlingarna startade eller avslutade ett samtal
  const alt = samtalsAlternativ();
  if (!alt.length) return avslutaSamtal();
  ritaSamtalsval();
}
function avslutaSamtal() { S.samtal = null; ritaSamtalsval(); }
function ritaSamtalsval() {
  const alt = S && S.samtal ? samtalsAlternativ() : [];
  samtalsval.innerHTML = "";
  samtalsval.hidden = !alt.length;
  document.body.classList.toggle("samtal-pagar", alt.length > 0);
  alt.forEach((a, k) => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = (klicklage ? "" : (k + 1) + ". ") + a.v.text;
    b.addEventListener("click", e => { e.stopPropagation(); valjSvar(k); if (pekskarm) b.blur(); });
    samtalsval.appendChild(b);
  });
}
function valjSvar(k) {
  const a = samtalsAlternativ()[k];
  if (!a) return;
  fyll.style.height = "0px";
  ljudFordrojning = 0;
  nyScen = false;
  const rad = out(a.v.text, "cmd");
  if (a.v.engang) S.valda[valNyckel(a.kalla, a.i)] = true;
  const nasta = a.v.till ? { id: S.samtal.id, nod: a.v.till } : null;
  S.samtal = nasta;
  gor(a.v.gor || []);
  if (nasta && S.samtal === nasta) visaNod(); else ritaSamtalsval();
  uppdateraStatus();
  rullaTill(rad);
}

// ---------------------------------------------------------------------------
//  Inmatning och start
// ---------------------------------------------------------------------------
const historik = []; let hIdx = 0;
function rullaTill(rad) {
  if (pekskarm || nyScen) { scrollTill(rad); haller = { el: rad, tills: performance.now() + 1200 }; }
  else scrollDown();
}
function skicka(t) {
  t = t.trim();
  if (!t) return;
  if (S.samtal) {
    // I textläget väljer en siffra ett svar. Allt annat avslutar samtalet.
    if (/^\d+$/.test(t)) { valjSvar(+t - 1); historik.push(t); hIdx = historik.length; return; }
    avslutaSamtal();
  }
  fyll.style.height = "0px";
  ljudFordrojning = 0;
  const rad = out(t, "cmd");
  historik.push(t); hIdx = historik.length;
  nyScen = false;
  utfor(t);
  uppdateraStatus();
  rullaTill(rad);
}
document.getElementById("f").addEventListener("submit", e => {
  e.preventDefault();
  skicka(input.value);
  input.value = "";
  if (pekskarm) input.blur();
});
input.addEventListener("keydown", e => {
  if (e.key === "ArrowUp" && hIdx > 0) { hIdx--; input.value = historik[hIdx]; e.preventDefault(); }
  else if (e.key === "ArrowDown") { hIdx = Math.min(historik.length, hIdx + 1); input.value = historik[hIdx] || ""; e.preventDefault(); }
});
document.getElementById("quick")?.addEventListener("click", e => {
  const b = e.target.closest("button");
  if (b) { skicka(b.dataset.c); if (pekskarm) b.blur(); else input.focus(); }
});

function start(data) {
  visaLjudknapp();
  const medStartskarm = !!sk && !(data && data.state);
  if (medStartskarm) visaStartskarm();
  else if (sk) document.getElementById("splash").hidden = true;
  const pagar = data && data.state ? null : pagaendeSpel();
  if (data && data.state) { S = data.state; out(TEXTER.tillbaka, "sys"); titta(); }
  else if (pagar && pagar.moves > 0) {
    S = pagar;
    const banner = (A.intro || []).find(d => d && d.klass === "banner");
    if (banner) out(banner.text, "banner");
    out(TEXTER.fortsatter, "sys");
    titta();
  }
  else { S = nyttTillstand(); intro(); }
  autosparaPa = true;
  uppdateraStatus();
  scrollTill(null);
  window.claude?.hot?.snapshot?.(() => ({ state: S }));
  if (!pekskarm && !medStartskarm) input.focus();
}
window.claude?.hot?.ready ? window.claude.hot.ready(start) : start(window.claude?.hot?.data ?? {});

// För tester och felsökning
window.Spelmotor = { utfor: t => { utfor(t); uppdateraStatus(); }, skicka, samtal: (id, nod) => { startaSamtal(id, nod); uppdateraStatus(); }, get tillstand() { return S; }, Ljud };
window.Ljud = Ljud;
}
// Starta när sidan är redo (skripten kan ligga i <head> eller sist i <body>)
if (document.body) startaSpelmotorn();
else document.addEventListener("DOMContentLoaded", startaSpelmotorn);
