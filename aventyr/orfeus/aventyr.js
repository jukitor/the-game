/* ==========================================================================
   ORFEUSAKTEN / THE ORPHEUS FILE
   Ett spionäventyr i London och Berlin, januari 1963. Klickäventyr för
   spelmotorn i motor/, med fotorealistiska bilder (motorns fotoläge) och
   texter på två språk: text/sv.js och text/en.js. Här finns bara logiken;
   "@nyckel" slås upp i språkfilerna, och rummens och föremålens texter
   (namn, kort, beskrivning …) står direkt i språkfilerna.
   VARNING: den här filen innehåller lösningen.
   ========================================================================== */
window.AVENTYR = {
  id: "orfeus",
  titel: "@titel",
  lage: "klick",
  sprak: ["sv", "en"],
  tema: "dark",
  bildhojd: 0.5,
  ljudmapp: ["../mopsen/ljud/", "../papegojan/ljud/"],   // lånar tick, sorl, regn_ute, lada och klick
  start: "lagenhet",
  effekter: [{ typ: "korn", mangd: 1 }],

  startskarm: {
    bild: "bilder/splash.jpg",
    bildStaende: "bilder/splash_staende.jpg",
    alt: "@splash.alt",
    ort: "@splash.ort",
    titel: "@titel",
    under: "@splash.under",
  },
  intro: [
    { text: "@titel", klass: "banner" },
    { text: "@intro.under", klass: "sys" },
    "@intro.1",
    "@intro.2",
    { text: "@intro.hjalp", klass: "sys" },
  ],

  verb: {
    "kliv på": "@verb.klivpa",
  },

  // ------------------------------------------------------------------ taxi i London
  resor: {
    verb: "@verb.ak",
    karta: "taxi",
    ljud: "taxi",
    stationer: {
      gata:        { namn: "@st.gata", ord: "@st.gata.ord" },
      park:        { namn: "@st.park", ord: "@st.park.ord" },
      avdelningen: { namn: "@st.avd", ord: "@st.avd.ord" },
      kyrkogard:   { namn: "@st.kyrk", ord: "@st.kyrk.ord", om: { flagga: "merrion" } },
      bokhandel:   { namn: "@st.bok", ord: "@st.bok.ord", om: { flagga: "kessler_kand" } },
      flygplats:   { namn: "@st.flyg", ord: "@st.flyg.ord", om: { bar: "biljett" } },
    },
    resetexter: "@resa.texter",
    texter: {
      forstNer: "@resa.ingen", ingenStation: "@resa.ingen", vart: "@resa.vart", okand: "@resa.okand",
      redanHar: "@resa.redan", avstigning: "@resa.av",
    },
  },

  // ------------------------------------------------------------------ platser
  rum: {
    lagenhet: {
      utgangar: { ut: "gata" }, bild: "lagenhet",
      effekter: [{ typ: "sno", mangd: 0.5, omrade: [0.31, 0.2, 0.45, 0.53] }],
    },
    gata: {
      utgangar: { in: "lagenhet" }, bild: "gata", grupp: "london",
      effekter: [{ typ: "sno", mangd: 0.8 }, { typ: "dimma", mangd: 0.8 }],
      passage: [{ om: { fran: "lagenhet", inteBar: "rock" }, stopp: true, gor: ["@gata.kallt"] }],
    },
    park: {
      utgangar: {}, bild: "park", grupp: "london",
      effekter: [{ typ: "dimma", mangd: 1.2 }, { typ: "sno", mangd: 0.3 }],
      vidIntrade: [
        { om: { har: "merrion", inteFlagga: "sett_merrion" }, gor: [{ satt: "sett_merrion" }, "@park.serhonom"] },
      ],
    },
    avdelningen: {
      utgangar: { ner: "registret" }, bild: "avdelningen", grupp: "london",
      effekter: [{ typ: "dimma", mangd: 0.4 }],
    },
    registret: {
      utgangar: { upp: "avdelningen" }, bild: "registret",
      effekter: [{ typ: "flimmer", mangd: 0.5 }],
      passage: [
        { om: { inteBar: "passerkort" }, stopp: true, gor: ["@reg.ingetkort"] },
        { om: { inteFlagga: "visat_kort" }, gor: [{ satt: "visat_kort" }, "@reg.visarkort"] },
      ],
    },
    kyrkogard: {
      utgangar: {}, bild: "kyrkogard", grupp: "london",
      effekter: [{ typ: "dimma", mangd: 1.3 }],
      vidIntrade: [
        { om: { flagga: ["drop_laddad", "kritstreck"], inteFlagga: "drop_svar" },
          gor: [{ satt: "drop_svar" }, { flytta: "kuvert", till: "losa_stenen" }, { stang: "losa_stenen" }, "@kyrk.svar"] },
      ],
    },
    bokhandel: {
      utgangar: {}, bild: "bokhandel", grupp: "london",
      effekter: [{ typ: "dimma", mangd: 0.3 }],
    },
    flygplats: {
      utgangar: { upp: "skyddshuset" }, bild: "flygplats", grupp: "london",
      effekter: [{ typ: "regn", mangd: 0.5 }, { typ: "dimma", mangd: 0.8 }],
      vidIntrade: [{ om: { inteFlagga: "sett_flyg" }, gor: [{ satt: "sett_flyg" }, "@flyg.forsta"] }],
    },
    skyddshuset: {
      utgangar: { ut: "checkpoint" }, bild: "skyddshuset",
      passage: [
        { om: { fran: "flygplats", inteBar: "biljett" }, stopp: true, gor: ["@flyg.ingenbiljett"] },
        { om: { fran: "flygplats", inteBar: "pass" }, stopp: true, gor: ["@flyg.ingetpass"] },
        { om: { fran: "flygplats" }, gor: [{ flytta: "biljett" }, { satt: "flyg", ljud: "flyg" }, "@flyg.resan", { poang: "flyg" }] },
      ],
      vidIntrade: [{ om: { inteFlagga: "lowe_hej" }, gor: [{ satt: "lowe_hej" }, { samtal: "lowe", nod: "forsta" }] }],
    },
    checkpoint: {
      utgangar: { "ö": "ostberlin", v: "skyddshuset" }, bild: "checkpoint",
      effekter: [{ typ: "sno", mangd: 1 }],
      passage: [
        { om: { fran: "ostberlin", bar: "mikrofilm" }, stopp: true, gor: ["@cp.visitation"] },
        { om: { fran: "ostberlin", bar: "ilses_ask", objektPa: ["mikrofilm", "ilses_ask"] }, stopp: true, gor: ["@cp.visitation_ask"] },
        { om: { fran: "ostberlin", objektPa: ["mikrofilm", "mynt"], inteFlagga: "smugglat" }, gor: [{ satt: "smugglat" }, "@cp.myntet", { poang: "smuggel" }] },
        { om: { fran: "ostberlin" }, gor: ["@cp.tillbaka"] },
      ],
    },
    ostberlin: {
      utgangar: { v: "checkpoint", in: "kafe" }, bild: "ostberlin",
      effekter: [{ typ: "sno", mangd: 0.9 }, { typ: "dimma", mangd: 0.5 }],
      passage: [
        { om: { fran: "checkpoint", inteBar: "pass" }, stopp: true, gor: ["@cp.utanpass"] },
        { om: { fran: "checkpoint", inteFlagga: "grans_ok" }, stopp: true, gor: [{ samtal: "grans" }] },
        { om: { fran: "checkpoint" }, gor: ["@cp.igen"] },
      ],
    },
    kafe: {
      utgangar: { ut: "ostberlin" }, bild: "kafe",
      effekter: [{ typ: "dimma", mangd: 0.5 }],
      passage: [{ om: { har: "bevakare" }, stopp: true, gor: ["@ost.skugga_stopp"] }],
    },
    bron: {
      utgangar: {}, bild: "bron",
      effekter: [{ typ: "dimma", mangd: 1.4 }],
    },
  },

  // ------------------------------------------------------------------ föremål och personer
  objekt: {
    taxi: { plats: "överallt", grupp: "london", fast: true, ejTa: true },

    // lägenheten
    rock: { plats: "lagenhet", ejSlapp: true },
    vykort: { plats: "lagenhet", lasbar: true, ejSlapp: true },
    tidning: { plats: "lagenhet", lasbar: true, ejSlapp: true },
    bokhylla: { plats: "lagenhet", fast: true, behallare: true },
    kim: { plats: "bokhylla", lasbar: true, ejSlapp: true },
    skrivbord: { plats: "lagenhet", fast: true, behallare: true, oppningsbar: true, oppnaLjud: "lada" },
    krita: { plats: "skrivbord", ejSlapp: true },
    passfoton: { plats: "skrivbord", ejSlapp: true },
    passerkort: { plats: "skrivbord", lasbar: true, ejSlapp: true },
    skrivmaskin: { plats: "lagenhet", fast: true, klickverb: ["@kv.anvand"] },
    radio: { plats: "lagenhet", fast: true, klickverb: ["@kv.anvand"] },
    vattenkokare: { plats: "lagenhet", fast: true, klickverb: ["@kv.anvand"] },
    fonster: { plats: "lagenhet", fast: true },
    bordslampa: { plats: "lagenhet", fast: true },
    fatolj: { plats: "lagenhet", fast: true },
    kladhangare: { plats: "lagenhet", fast: true },
    lapp: { plats: null, lasbar: true, ejSlapp: true },

    // gatan
    lyktstolpe: { plats: "gata", fast: true },
    telefonkiosk: { plats: "gata", fast: true, klickverb: ["@kv.anvand"] },

    // parken
    merrion: { plats: null, person: true, ejTa: true },
    bank: { plats: "park", fast: true },
    sjon: { plats: "park", fast: true },

    // Departmentet
    portier: { plats: "avdelningen", person: true, ejTa: true },
    disk: { plats: "avdelningen", fast: true },
    anslagstavla: { plats: "avdelningen", fast: true, lasbar: true },
    klocka: { plats: "avdelningen", fast: true },
    pargeter: { plats: "registret", person: true, ejTa: true },
    liggare: { plats: "registret", fast: true, lasbar: true },
    kortregister: { plats: "registret", fast: true },
    fichelador: { plats: "registret", fast: true },
    lasapparat: { plats: "registret", fast: true, klickverb: ["@kv.anvand"] },
    galler: { plats: "registret", fast: true },
    fiche: { plats: null, ejSlapp: true },

    // kyrkogården
    angel: { plats: "kyrkogard", fast: true },
    losa_stenen: { plats: "kyrkogard", fast: true, behallare: true, oppningsbar: true, oppnaLjud: "sten" },
    grind: { plats: "kyrkogard", fast: true },
    kuvert: { plats: null, ejSlapp: true },
    kort_halva: { plats: null, ejSlapp: true },
    biljett: { plats: null, lasbar: true, ejSlapp: true },

    // antikvariatet
    kessler: { plats: "bokhandel", person: true, ejTa: true },
    bokdisk: { plats: "bokhandel", fast: true },
    montern: { plats: "bokhandel", fast: true },
    gardinen: { plats: "bokhandel", fast: true },
    hyllorna: { plats: "bokhandel", fast: true },
    pass: { plats: null, lasbar: true, ejSlapp: true },

    // flygplatsen
    flygplanet: { plats: "flygplats", fast: true },
    terminalen: { plats: "flygplats", fast: true },

    // skyddshuset
    lowe: { plats: "skyddshuset", person: true, ejTa: true },
    filmlasare: { plats: "skyddshuset", fast: true, klickverb: ["@kv.anvand"] },
    skap: { plats: "skyddshuset", fast: true, behallare: true, oppningsbar: true, oppnaLjud: "lada" },
    mynt: { plats: "skap", behallare: true, ejSlapp: true },
    tandsticksask: { plats: "skap", ejSlapp: true },
    gastbok: { plats: "skyddshuset", fast: true, lasbar: true },
    sh_fonster: { plats: "skyddshuset", fast: true },
    telefon: { plats: "skyddshuset", fast: true, klickverb: ["@kv.anvand"] },

    // Checkpoint Charlie
    vaktkur: { plats: "checkpoint", fast: true },
    skylt: { plats: "checkpoint", fast: true, lasbar: true },
    grensvakt: { plats: "checkpoint", person: true, ejTa: true },

    // Östberlin
    hallplats: { plats: "ostberlin", fast: true, klickverb: ["@kv.klivpa"] },
    bevakare: { plats: "ostberlin", person: true, ejTa: true },
    pelargon: { plats: "ostberlin", fast: true },
    bilen_ost: { plats: "ostberlin", fast: true },

    // kaféet
    ilse: { plats: "kafe", person: true, ejTa: true },
    bordet: { plats: "kafe", fast: true },
    kypare: { plats: "kafe", person: true, ejTa: true },
    kafedisk: { plats: "kafe", fast: true },
    portratt: { plats: "kafe", fast: true },
    ilses_ask: { plats: null, behallare: true, oppningsbar: true, ejSlapp: true },
    mikrofilm: { plats: "ilses_ask", ejSlapp: true },

    // bron
    vane: { plats: "bron", person: true, ejTa: true },
    fane: { plats: "bron", person: true, ejTa: true },
    stroud: { plats: "bron", person: true, ejTa: true },
    bilen_bro: { plats: "bron", fast: true },
    bron_obj: { plats: "bron", fast: true },
  },

  // ------------------------------------------------------------------ regler
  regler: [
    // --- lägenheten ---
    { verb: "undersök", objekt: "vykort", om: { inteFlagga: "frimarke" }, gor: [{ satt: "frimarke" }, "@vykort.u1"] },
    { verb: "använd", objekt: "vattenkokare", mottagare: undefined, om: { bar: "vykort", inteFlagga: "anga" }, gor: [{ kor: "anga" }] },
    { verb: ["använd", "öppna"], objekt: "vattenkokare", mottagare: undefined, om: { inteFlagga: "anga" }, gor: [{ ljud: "vissla" }, "@kittel.kokar"] },
    { verb: "använd", objekt: "vykort", mottagare: "vattenkokare", om: { inteFlagga: "anga" }, gor: [{ kor: "anga" }] },
    { verb: "använd", objekt: "vattenkokare", mottagare: "vykort", om: { inteFlagga: "anga" }, gor: [{ kor: "anga" }] },
    { verb: "använd", objekt: ["vykort", "vattenkokare"], mottagare: ["vattenkokare", "vykort"], gor: ["@kittel.redan"] },
    { verb: "använd", objekt: "vattenkokare", gor: ["@kittel.igen"] },
    { verb: "använd", objekt: ["kim", "vykort"], mottagare: ["vykort", "kim"], om: { flagga: "anga", inteFlagga: "avkodat" }, gor: [{ kor: "avkoda" }] },
    { verb: "använd", objekt: ["kim", "vykort"], mottagare: ["vykort", "kim"], om: { flagga: "avkodat" }, gor: ["@kim.redan"] },
    { verb: "använd", objekt: ["kim", "vykort"], mottagare: ["vykort", "kim"], gor: ["@kim.inget"] },
    { verb: "läs", objekt: "kim", om: { flagga: "anga", inteFlagga: "avkodat" }, gor: [{ kor: "avkoda" }] },
    { verb: "använd", objekt: "skrivmaskin", om: { flagga: "merrion", inteFlagga: "skrivit" }, gor: [{ satt: "skrivit", ljud: "skrivmaskin" }, { flytta: "lapp", till: "spelare" }, "@sm.skriver"] },
    { verb: "använd", objekt: "skrivmaskin", om: { flagga: "skrivit" }, gor: ["@sm.redan"] },
    { verb: "använd", objekt: "skrivmaskin", gor: ["@sm.inget"] },
    { verb: ["lyssna", "använd"], objekt: "radio", gor: [{ ljud: "radio" }, { texter: "@radio.nyheter" }] },
    { verb: "ta", objekt: ["skrivmaskin", "radio", "bordslampa", "fatolj", "vattenkokare"], gor: ["@lgh.tainte"] },
    { verb: "ta", objekt: "rock", gor: [{ flytta: "rock", till: "spelare" }, "@rock.ta"] },
    { verb: "ta på", objekt: "rock", gor: [{ flytta: "rock", till: "spelare" }, "@rock.tapa"] },
    { verb: "ta", objekt: "tidning", gor: [{ flytta: "tidning", till: "spelare" }, "@tidning.ta"] },

    // --- gatan ---
    { verb: "använd", objekt: "krita", mottagare: "lyktstolpe", om: { flagga: "drop_laddad", inteFlagga: "kritstreck" }, gor: [{ satt: "kritstreck" }, "@krita.streck", { poang: "krita" }] },
    { verb: "använd", objekt: "krita", mottagare: "lyktstolpe", om: { flagga: "kritstreck" }, gor: ["@krita.redan"] },
    { verb: "använd", objekt: "krita", mottagare: "lyktstolpe", om: { flagga: "merrion" }, gor: ["@krita.forst"] },
    { verb: "använd", objekt: "krita", mottagare: "lyktstolpe", gor: ["@krita.varfor"] },
    { verb: "använd", objekt: "krita", gor: ["@krita.annat"] },
    { verb: "undersök", objekt: "lyktstolpe", om: { flagga: "kritstreck" }, gor: ["@lykta.streck"] },
    { verb: ["använd", "öppna"], objekt: "telefonkiosk", gor: ["@kiosk.anvand"] },

    // --- parken ---
    { verb: "prata", objekt: "merrion", om: { inteBar: "tidning" }, gor: ["@merrion.ingentidning"] },
    { verb: "prata", objekt: "merrion", om: { flagga: "merrion_bona" }, gor: [{ samtal: "merrion", nod: "igen" }] },
    { verb: "prata", objekt: "merrion", gor: [{ samtal: "merrion" }] },
    { verb: ["ge", "visa"], objekt: "tidning", mottagare: "merrion", gor: ["@merrion.tidning"] },
    { verb: ["ge", "visa"], mottagare: "merrion", gor: ["@merrion.visa"] },

    // --- Departmentet ---
    { verb: "prata", objekt: "portier", gor: [{ samtal: "portier" }] },
    { verb: ["visa", "ge"], objekt: "passerkort", mottagare: "portier", gor: ["@portier.kort"] },
    { verb: ["visa", "ge"], mottagare: "portier", gor: ["@portier.visa"] },
    { verb: ["läs", "undersök"], objekt: "anslagstavla", gor: [{ satt: "anslag" }, "@tavla.las", { poang: "anslag" }] },
    { verb: "prata", objekt: "pargeter", gor: [{ samtal: "pargeter" }] },
    { verb: ["visa", "ge"], mottagare: "pargeter", gor: ["@pargeter.visa"] },
    { verb: ["läs", "undersök"], objekt: "liggare", gor: [{ satt: "liggare" }, "@liggare.las", { poang: "liggare" }] },
    { verb: ["undersök", "sök", "öppna", "använd"], objekt: "kortregister", om: { inteFlagga: "kortet" }, gor: [{ satt: "kortet" }, "@kreg.kestrel", { poang: "kortet" }] },
    { verb: ["undersök", "sök", "öppna", "använd"], objekt: "kortregister", gor: ["@kreg.igen"] },
    { verb: ["undersök", "sök", "öppna", "använd"], objekt: "fichelador", om: { inteFlagga: "kortet" }, gor: ["@fiche.utan"] },
    { verb: ["undersök", "sök", "öppna", "använd"], objekt: "fichelador", om: { flagga: "kortet", inteFlagga: "fiche_tagen" }, gor: [{ satt: "fiche_tagen" }, { flytta: "fiche", till: "spelare" }, "@fiche.hittar"] },
    { verb: ["undersök", "sök", "öppna", "använd"], objekt: "fichelador", gor: ["@fiche.igen"] },
    { verb: "använd", objekt: "fiche", mottagare: "lasapparat", om: { inteFlagga: "fiche_last" }, gor: [{ satt: "fiche_last", ljud: "klick" }, "@fiche.las", { poang: "fiche" }] },
    { verb: "använd", objekt: "fiche", mottagare: "lasapparat", gor: ["@fiche.lasigen"] },
    { verb: "använd", objekt: "lasapparat", gor: ["@lasapparat.anvand"] },
    { verb: ["öppna", "använd"], objekt: "galler", gor: ["@galler.last"] },

    // --- kyrkogården ---
    { verb: "öppna", objekt: "losa_stenen", om: { inteFlagga: "merrion" }, gor: ["@sten.vetinte"] },
    { verb: "använd", objekt: "lapp", mottagare: "losa_stenen", om: { inteFlagga: "drop_laddad" }, gor: [{ satt: "drop_laddad", ljud: "sten" }, { flytta: "lapp" }, { stang: "losa_stenen" }, "@sten.laddar", { poang: "drop" }] },
    { verb: "släpp", objekt: "lapp", om: { plats: "kyrkogard", inteFlagga: "drop_laddad" }, gor: [{ utfor: "använd lapp på losa_stenen" }] },
    { verb: "använd", mottagare: "losa_stenen", gor: ["@sten.annat"] },
    { verb: "ta", objekt: "kuvert", gor: [{ flytta: "kuvert", till: "spelare" }, "@kuvert.ta", { poang: "kuvert" }] },
    { verb: "öppna", objekt: "kuvert", gor: [{ flytta: "kuvert" }, { flytta: ["kort_halva", "biljett"], till: "spelare" }, { satt: "kessler_kand" }, "@kuvert.oppna"] },
    { verb: "ta", objekt: ["angel", "grind"], gor: ["@kyrk.tainte"] },

    // --- antikvariatet ---
    { verb: "prata", objekt: "kessler", gor: [{ samtal: "kessler" }] },
    { verb: ["visa", "ge"], objekt: "kort_halva", mottagare: "kessler", om: { inteFlagga: "kessler_ok" }, gor: [{ satt: "kessler_ok" }, "@kessler.kort", { poang: "kessler" }] },
    { verb: ["visa", "ge"], objekt: "passfoton", mottagare: "kessler", om: { inteFlagga: "kessler_ok" }, gor: ["@kessler.fotoforst"] },
    { verb: ["visa", "ge"], objekt: "passfoton", mottagare: "kessler", om: { flagga: "kessler_ok" }, gor: [{ flytta: "passfoton" }, { flytta: "pass", till: "spelare" }, { ljud: "stampel" }, "@kessler.pass", { poang: "pass" }] },
    { verb: ["visa", "ge"], mottagare: "kessler", gor: ["@kessler.visa"] },

    // --- skyddshuset ---
    { verb: "prata", objekt: "lowe", gor: [{ samtal: "lowe" }] },
    { verb: ["visa", "ge"], objekt: "mikrofilm", mottagare: "lowe", gor: ["@lowe.film"] },
    { verb: ["visa", "ge"], mottagare: "lowe", gor: ["@lowe.visa"] },
    { verb: ["läs", "undersök"], objekt: "gastbok", gor: [{ satt: "gastbok" }, "@gastbok.las", { poang: "gastbok" }] },
    { verb: "använd", objekt: "mikrofilm", mottagare: "mynt", om: { inteObjektPa: ["mikrofilm", "mynt"] }, gor: [{ flytta: "mikrofilm", till: "mynt" }, "@mynt.gom"] },
    { verb: "använd", objekt: "mynt", mottagare: "mikrofilm", gor: [{ utfor: "använd mikrofilm på mynt" }] },
    { verb: "öppna", objekt: "mynt", om: { objektPa: ["mikrofilm", "mynt"] }, gor: [{ flytta: "mikrofilm", till: "spelare" }, "@mynt.oppna"] },
    { verb: "öppna", objekt: "mynt", gor: ["@mynt.tomt"] },
    { verb: "använd", objekt: ["mikrofilm", "mynt", "ilses_ask"], mottagare: "filmlasare", om: { inteFlagga: "film_last", nagon: [{ bar: "mikrofilm" }, { objektPa: ["mikrofilm", "mynt"] }, { objektPa: ["mikrofilm", "ilses_ask"] }] },
      gor: [{ flytta: "mikrofilm", till: "spelare" }, { satt: "film_last", ljud: "klick" }, "@film.las", { poang: "film" }] },
    { verb: "använd", objekt: ["mikrofilm", "mynt", "ilses_ask"], mottagare: "filmlasare", om: { flagga: "film_last" }, gor: ["@film.igen"] },
    { verb: "använd", objekt: "filmlasare", gor: ["@filmlasare.tom"] },
    { verb: ["använd", "lyssna"], objekt: "telefon", gor: ["@telefon.anvand"] },

    // --- Checkpoint Charlie ---
    { verb: "prata", objekt: "grensvakt", gor: ["@vakt.prata"] },
    { verb: ["visa", "ge"], objekt: "pass", mottagare: "grensvakt", gor: ["@vakt.pass"] },
    { verb: ["visa", "ge"], mottagare: "grensvakt", gor: ["@vakt.visa"] },

    // --- Östberlin ---
    { verb: ["kliv på", "använd"], objekt: "hallplats", om: { har: "bevakare" }, gor: [{ flytta: "bevakare" }, { satt: "skakat", ljud: "sparvagn" }, "@ost.sparvagn", { poang: "skugga" }] },
    { verb: ["kliv på", "använd"], objekt: "hallplats", gor: [{ ljud: "sparvagn" }, "@ost.sparvagn_igen"] },
    { verb: "prata", objekt: "bevakare", gor: ["@ost.bevakare_prata"] },
    { verb: ["visa", "ge"], mottagare: "bevakare", gor: ["@ost.bevakare_prata"] },
    { verb: "undersök", objekt: "pelargon", gor: [{ satt: "pelargon" }, "@ost.pelargon"] },

    // --- kaféet ---
    { verb: "prata", objekt: "kypare", gor: [{ samtal: "kypare" }] },
    { verb: "prata", objekt: "ilse", om: { inteFlagga: "te" }, gor: ["@ilse.inte"] },
    { verb: "prata", objekt: "ilse", gor: [{ samtal: "ilse" }] },
    { verb: ["ge", "visa", "använd"], objekt: "tandsticksask", mottagare: ["ilse", "bordet"], om: { har: "ilse", inteFlagga: "te" }, gor: ["@ilse.inteannu"] },
    { verb: ["ge", "visa", "använd"], objekt: "tandsticksask", mottagare: ["ilse", "bordet"], om: { har: "ilse" },
      gor: [{ flytta: "tandsticksask" }, { flytta: "ilses_ask", till: "spelare" }, { flytta: "ilse" }, { satt: "bytt" }, "@ilse.byte", { poang: "byte" }] },
    { verb: ["ge", "visa"], mottagare: "ilse", gor: ["@ilse.visa"] },
    { verb: ["ge", "visa"], mottagare: "kypare", gor: ["@kypare.visa"] },
    { verb: "öppna", objekt: "ilses_ask", om: { objektPa: ["mikrofilm", "ilses_ask"], plats: "kafe" }, gor: ["@ask.intehar"] },
    { verb: "öppna", objekt: "ilses_ask", om: { inteFlagga: "ask_oppnad" }, gor: [{ satt: "ask_oppnad" }, { oppna: "ilses_ask" }, "@ask.oppna"] },

    // --- bron ---
    { verb: "prata", objekt: "vane", gor: [{ samtal: "vane" }] },
    { verb: "prata", objekt: "fane", gor: ["@fane.prata"] },
    { verb: "prata", objekt: "stroud", gor: ["@stroud.prata"] },
    { verb: ["visa", "ge"], objekt: ["mikrofilm", "mynt"], mottagare: "vane", gor: [{ samtal: "vane", nod: "namn" }] },
    { verb: ["visa", "ge"], mottagare: ["vane", "fane", "stroud"], gor: ["@bro.visa"] },

    // allmänt
    { verb: "ta", objekt: "taxi", gor: ["@taxi.ta"] },
    { verb: ["använd", "öppna"], objekt: "taxi", gor: ["@taxi.anvand"] },
  ],

  handlingar: {
    anga: [{ satt: "anga", ljud: "vissla" }, "@kittel.anga", { poang: "anga" }],
    avkoda: [{ satt: "avkodat" }, { flytta: "merrion", till: "park" }, "@kim.avkoda", { poang: "avkodat" }],
  },

  // ------------------------------------------------------------------ samtal
  samtal: {
    merrion: { start: "a", noder: {
      a: { text: "@sm.merrion.a", val: [
        { text: "@sm.merrion.a1", till: "fel1" },
        { text: "@sm.merrion.a2", till: "ratt" },
        { text: "@sm.merrion.a3", till: "fel2" },
      ] },
      fel1: { text: "@sm.merrion.fel1", val: [] },
      fel2: { text: "@sm.merrion.fel2", val: [] },
      ratt: { text: "@sm.merrion.ratt", gor: [{ satt: "merrion_bona" }, { poang: "merrion" }], val: "fragor" },
      igen: { text: "@sm.merrion.igen", val: "fragor" },
      fragor: { val: [
        { text: "@sm.merrion.q1", engang: true, till: "s1" },
        { text: "@sm.merrion.q2", engang: true, till: "s2" },
        { text: "@sm.merrion.q3", engang: true, till: "s3" },
        { text: "@sm.merrion.q4", engang: true, till: "s4" },
        { text: "@sm.merrion.q5", engang: true, om: { flagga: "kontakt" }, till: "s5" },
        { text: "@sm.merrion.slut", om: { flagga: "kontakt" }, till: "hejda" },
        { text: "@sm.merrion.slut", om: { inteFlagga: "kontakt" }, till: "vanta" },
      ] },
      s1: { text: "@sm.merrion.s1", gor: [{ satt: "misstankta" }], val: "fragor" },
      s2: { text: "@sm.merrion.s2", val: "fragor" },
      s3: { text: "@sm.merrion.s3", gor: [{ satt: "kontakt" }, { satt: "merrion" }], val: "fragor" },
      s4: { text: "@sm.merrion.s4", val: "fragor" },
      s5: { text: "@sm.merrion.s5", val: "fragor" },
      vanta: { text: "@sm.merrion.vanta", val: "fragor" },
      hejda: { text: "@sm.merrion.hejda", gor: [{ flytta: "merrion" }, { satt: "merrion_gatt" }], val: [] },
    } },
    portier: { start: "a", noder: {
      a: { text: "@sm.portier.a", val: "fragor" },
      fragor: { val: [
        { text: "@sm.portier.q1", engang: true, till: "s1" },
        { text: "@sm.portier.q2", engang: true, till: "s2" },
        { text: "@sm.portier.q3", engang: true, till: "s3" },
        { text: "@sm.portier.slut" },
      ] },
      s1: { text: "@sm.portier.s1", val: "fragor" },
      s2: { text: "@sm.portier.s2", val: "fragor" },
      s3: { text: "@sm.portier.s3", val: "fragor" },
    } },
    pargeter: { start: "a", noder: {
      a: { text: "@sm.pargeter.a", val: "fragor" },
      fragor: { val: [
        { text: "@sm.pargeter.q1", engang: true, till: "s1" },
        { text: "@sm.pargeter.q2", engang: true, om: { flagga: "liggare" }, till: "s2" },
        { text: "@sm.pargeter.q3", engang: true, om: { flagga: "misstankta" }, till: "s3" },
        { text: "@sm.pargeter.q4", engang: true, om: { flagga: "misstankta" }, till: "s4" },
        { text: "@sm.pargeter.q5", engang: true, till: "s5" },
        { text: "@sm.pargeter.slut" },
      ] },
      s1: { text: "@sm.pargeter.s1", val: "fragor" },
      s2: { text: "@sm.pargeter.s2", gor: [{ satt: "stroud_bonn" }, { poang: "bonn" }], val: "fragor" },
      s3: { text: "@sm.pargeter.s3", val: "fragor" },
      s4: { text: "@sm.pargeter.s4", val: "fragor" },
      s5: { text: "@sm.pargeter.s5", val: "fragor" },
    } },
    kessler: { start: "a", noder: {
      a: { text: [{ om: { flagga: "kessler_ok" }, text: "@sm.kessler.a2" }, { om: { inteFlagga: "kessler_ok" }, text: "@sm.kessler.a" }], val: "fragor" },
      fragor: { val: [
        { text: "@sm.kessler.q1", engang: true, till: "s1" },
        { text: "@sm.kessler.q2", engang: true, om: { flagga: "kessler_ok" }, till: "s2" },
        { text: "@sm.kessler.q3", engang: true, om: { bar: "pass" }, till: "s3" },
        { text: "@sm.kessler.slut" },
      ] },
      s1: { text: [{ om: { flagga: "kessler_ok" }, text: "@sm.kessler.s1b" }, { om: { inteFlagga: "kessler_ok" }, text: "@sm.kessler.s1" }], val: "fragor" },
      s2: { text: "@sm.kessler.s2", val: "fragor" },
      s3: { text: "@sm.kessler.s3", val: "fragor" },
    } },
    lowe: { start: "a", noder: {
      forsta: { text: "@sm.lowe.forsta", gor: [{ satt: "lowe_brief" }], val: "fragor" },
      a: { text: "@sm.lowe.a", val: "fragor" },
      fragor: { val: [
        { text: "@sm.lowe.q1", engang: true, till: "s1" },
        { text: "@sm.lowe.q2", engang: true, till: "s2" },
        { text: "@sm.lowe.q3", engang: true, om: { flagga: "misstankta" }, till: "s3" },
        { text: "@sm.lowe.q4", engang: true, till: "s4" },
        { text: "@sm.lowe.q5", om: { flagga: ["film_last", "gastbok"] }, till: "bro" },
        { text: "@sm.lowe.q6", om: { flagga: "film_last", inteFlagga: "gastbok" }, till: "inteannu" },
        { text: "@sm.lowe.slut" },
      ] },
      s1: { text: "@sm.lowe.s1", val: "fragor" },
      s2: { text: "@sm.lowe.s2", val: "fragor" },
      s3: { text: "@sm.lowe.s3", val: "fragor" },
      s4: { text: "@sm.lowe.s4", val: "fragor" },
      inteannu: { text: "@sm.lowe.inteannu", val: "fragor" },
      bro: { text: "@sm.lowe.bro", gor: [{ ljud: "bil" }, { ga: "bron" }], val: [] },
    } },
    grans: { start: "a", noder: {
      a: { text: "@sm.grans.a", val: [
        { text: "@sm.grans.a1", till: "fel1" },
        { text: "@sm.grans.a2", till: "fel2" },
        { text: "@sm.grans.a3", till: "ratt" },
      ] },
      fel1: { text: "@sm.grans.fel1", val: [] },
      fel2: { text: "@sm.grans.fel2", val: [] },
      ratt: { text: "@sm.grans.ratt", gor: [{ satt: "grans_ok", ljud: "stampel" }, { poang: "grans" }, { ga: "ostberlin" }], val: [] },
    } },
    kypare: { start: "a", noder: {
      a: { text: [{ om: { flagga: "te" }, text: "@sm.kypare.a2" }, { om: { inteFlagga: "te" }, text: "@sm.kypare.a" }], val: [
        { text: "@sm.kypare.a1", om: { inteFlagga: "te" }, till: "kaffe" },
        { text: "@sm.kypare.a2v", om: { inteFlagga: "te" }, till: "ol" },
        { text: "@sm.kypare.a3", om: { inteFlagga: "te" }, till: "te" },
        { text: "@sm.kypare.slut" },
      ] },
      kaffe: { text: "@sm.kypare.kaffe", val: [] },
      ol: { text: "@sm.kypare.ol", val: [] },
      te: { text: [{ om: { har: "ilse" }, text: "@sm.kypare.te" }, { om: { inteHar: "ilse" }, text: "@sm.kypare.te_tomt" }],
        gor: [{ om: { har: "ilse" }, satt: "te" }, { om: { har: "ilse" }, poang: "te" }], val: [] },
    } },
    ilse: { start: "a", noder: {
      a: { text: "@sm.ilse.a", val: "fragor" },
      fragor: { val: [
        { text: "@sm.ilse.q1", engang: true, till: "s1" },
        { text: "@sm.ilse.q2", engang: true, till: "s2" },
        { text: "@sm.ilse.slut" },
      ] },
      s1: { text: "@sm.ilse.s1", val: "fragor" },
      s2: { text: "@sm.ilse.s2", val: "fragor" },
    } },
    vane: { start: "a", noder: {
      a: { text: "@sm.vane.a", val: [
        { text: "@sm.vane.a1", till: "namn" },
        { text: "@sm.vane.a2", till: "vadare" },
        { text: "@sm.vane.slut" },
      ] },
      vadare: { text: "@sm.vane.vadare", val: [{ text: "@sm.vane.a1", till: "namn" }, { text: "@sm.vane.slut" }] },
      namn: { text: "@sm.vane.namn", val: [
        { text: "@sm.vane.stroud", till: "stroud" },
        { text: "@sm.vane.ashby", till: "ashby" },
        { text: "@sm.vane.fane", till: "fane" },
        { text: "@sm.vane.tyst" },
      ] },
      stroud: { text: [{ om: { flagga: "stroud_bonn" }, text: "@sm.vane.stroud_bonn" }, { om: { inteFlagga: "stroud_bonn" }, text: "@sm.vane.stroud_svar" }], val: [] },
      ashby: { text: "@sm.vane.ashby_svar", val: [] },
      fane: { text: "@sm.vane.fane_svar", val: [
        { text: "@sm.vane.bevis", om: { flagga: ["film_last", "gastbok"] }, till: "seger" },
        { text: "@sm.vane.kansla", till: "kansla" },
      ] },
      kansla: { text: "@sm.vane.kansla_svar", val: [] },
      seger: { text: "@sm.vane.seger", gor: [
        { poang: "orfeus" }, { ljud: "slut" },
        { om: { flagga: "stroud_bonn" }, text: "@sm.vane.extra_bonn" },
        { om: { flagga: "anslag" }, text: "@sm.vane.extra_etui" },
        "@slut.1", "@slut.2", { stampel: "@slut.stampel" }, { slutsummering: true }, { spelSlut: true }, { avslutaSamtal: true },
      ], val: [] },
    } },
  },

  // ------------------------------------------------------------------ poäng och ledtrådar
  poang: {
    anga: [5], avkodat: [10], merrion: [10], kortet: [5], fiche: [5], liggare: [5], bonn: [10], anslag: [5],
    drop: [10], krita: [5], kuvert: [5], kessler: [10], pass: [5], flyg: [5], gastbok: [5], grans: [10],
    skugga: [10], te: [5], byte: [10], smuggel: [10], film: [10], orfeus: [25],
  },
  rangar: "@rangar",
  ledtradar: [
    { om: { inteBar: "vykort", inteFlagga: "anga" }, text: "@led.vykort" },
    { om: { inteFlagga: "frimarke" }, text: "@led.frimarke" },
    { om: { inteFlagga: "anga" }, text: "@led.anga" },
    { om: { inteBar: "kim", inteFlagga: "avkodat" }, text: "@led.kim" },
    { om: { inteFlagga: "avkodat" }, text: "@led.avkoda" },
    { om: { inteBar: "rock" }, text: "@led.rock" },
    { om: { inteBar: "tidning", inteFlagga: "merrion_bona" }, text: "@led.tidning" },
    { om: { inteFlagga: "merrion_bona" }, text: "@led.park" },
    { om: { inteFlagga: "kontakt" }, text: "@led.kontakt" },
    { om: { inteBar: "passerkort", inteFlagga: "visat_kort" }, text: "@led.passerkort" },
    { om: { inteFlagga: "liggare" }, text: "@led.registry" },
    { om: { inteFlagga: "stroud_bonn" }, text: "@led.pargeter" },
    { om: { inteFlagga: "skrivit" }, text: "@led.skriv" },
    { om: { inteFlagga: "drop_laddad" }, text: "@led.drop" },
    { om: { inteFlagga: "kritstreck" }, text: "@led.krita" },
    { om: { inteFlagga: "drop_svar" }, text: "@led.tillbaka" },
    { om: { inteFlagga: "kessler_kand" }, text: "@led.kuvert" },
    { om: { inteFlagga: "kessler_ok" }, text: "@led.kessler" },
    { om: { inteBar: "pass", inteFlagga: "flyg" }, text: "@led.foton" },
    { om: { inteFlagga: "kortet" }, text: "@led.kortregister" },
    { om: { inteFlagga: "fiche_last" }, text: "@led.fiche" },
    { om: { inteFlagga: "flyg" }, text: "@led.flyg" },
    { om: { inteFlagga: "grans_ok" }, text: [{ om: { inteBar: "tandsticksask" }, text: "@led.skap" }, { om: { bar: "tandsticksask" }, text: "@led.grans" }] },
    { om: { inteFlagga: "skakat" }, text: "@led.skugga" },
    { om: { inteFlagga: "te" }, text: "@led.te" },
    { om: { inteFlagga: "bytt" }, text: "@led.byte" },
    { om: { inteFlagga: "smugglat" }, text: "@led.smuggla" },
    { om: { inteFlagga: "film_last" }, text: "@led.film" },
    { om: { inteFlagga: "gastbok" }, text: "@led.gastbok" },
    { om: { plats: "skyddshuset" }, text: "@led.lowe" },
    { text: "@led.vane" },
  ],

  // ------------------------------------------------------------------ ljud
  ljud: {
    musik: "tema",
    effektvolym: { vissla: 0.5, skrivmaskin: 0.7, radio: 0.6 },
    forladda: ["poang", "klick"],
    miljo: {
      lagenhet: { slingor: [["tick", 0.35], ["vind_inne", 0.3]] },
      gata: { slingor: [["vind", 0.5], ["stad", 0.25]] },
      park: { slingor: [["vind", 0.45]], handelser: [["kraka", 14, 0.35]] },
      avdelningen: { slingor: [["tick", 0.4], ["sal", 0.3]] },
      registret: { slingor: [["lysror", 0.3], ["sal", 0.2]] },
      kyrkogard: { slingor: [["vind", 0.5]], handelser: [["kraka", 9, 0.45]] },
      bokhandel: { slingor: [["tick", 0.3]] },
      flygplats: { slingor: [["propeller", 0.5], ["regn_ute", 0.3]] },
      skyddshuset: { slingor: [["vind_inne", 0.35], ["tick", 0.25]] },
      checkpoint: { slingor: [["vind", 0.55], ["brum", 0.3]] },
      ostberlin: { slingor: [["vind", 0.45]], handelser: [["sparvagnsklocka", 20, 0.3]] },
      kafe: { slingor: [["sorl", 0.35], ["tick", 0.2]] },
      bron: { slingor: [["vind", 0.5], ["vatten", 0.35]], handelser: [["kraka", 16, 0.3]] },
    },
  },
};
