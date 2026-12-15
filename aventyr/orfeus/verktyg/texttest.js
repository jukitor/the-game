// Spelar hela Orfeusakten med textkommandon, på svenska och på engelska, och kontrollerar full poäng.
// VARNING: innehåller lösningen.
// Kör: node aventyr/orfeus/verktyg/texttest.js [sv|en]   (kräver Playwright)
const { chromium } = require('playwright');
const path = require('path');
const URL = 'file://' + path.resolve(__dirname, '../index.html');

// Varje steg: "svenska|engelska" (ett kommando) eller ">nyckel" (tryck på svarsknappen med texten t[nyckel])
const STEG = `
undersök vykortet|examine postcard
ta vykortet|take postcard
använd vykortet på vattenkokaren|use postcard on kettle
ta kim|take kim
använd kim på vykortet|use kim on postcard
öppna skrivbordet|open desk
ta passerkortet|take security pass
ta kritan|take chalk
ta passfotona|take photos
ta rocken|take overcoat
ta tidningen|take newspaper
ut|out
åk till parken|travel to park
prata med merrion|talk to merrion
>sm.merrion.a2
>sm.merrion.q1
>sm.merrion.q2
>sm.merrion.q3
>sm.merrion.q4
>sm.merrion.q5
>sm.merrion.slut
åk till departmentet|travel to department
läs anslagstavlan|read noticeboard
prata med portvakten|talk to porter
>sm.portier.q1
>sm.portier.slut
ner|down
läs liggaren|read ledger
prata med pargeter|talk to pargeter
>sm.pargeter.q2
>sm.pargeter.q3
>sm.pargeter.slut
undersök kortregistret|examine card index
öppna ficheskåpet|open fiche cabinet
använd fichen på läsapparaten|use microfiche on fiche reader
upp|up
åk hem|travel home
in|in
använd skrivmaskinen|use typewriter
ut|out
åk till brompton|travel to brompton
använd lappen på den lösa stenen|use note on loose stone
åk hem|travel home
använd kritan på lyktstolpen|use chalk on lamp post
åk till brompton|travel to brompton
öppna stenen|open loose stone
ta kuvertet|take envelope
öppna kuvertet|open envelope
åk till kessler|travel to kessler
visa spelkortet för kessler|show half card to kessler
visa passfotona för kessler|show photos to kessler
åk till heathrow|travel to heathrow
upp|up
>sm.lowe.q1
>sm.lowe.q2
>sm.lowe.q3
>sm.lowe.slut
öppna skåpet|open cabinet
ta myntet|take coin
ta tändsticksasken|take matchbox
läs gästboken|read visitors' book
ut|out
ö|east
>sm.grans.a3
undersök pelargonen|examine geranium
kliv på spårvagnen|board tram
in|in
prata med kyparen|talk to waiter
>sm.kypare.a3
ge tändsticksasken till kvinnan|give matchbox to woman
ut|out
öppna asken|open her matchbox
ta mikrofilmen|take microfilm
använd mikrofilmen på myntet|use microfilm on coin
v|west
v|west
använd myntet på filmläsaren|use coin on film reader
prata med lowe|talk to lowe
>sm.lowe.q5
prata med vane|talk to vane
>sm.vane.a1
>sm.vane.fane
>sm.vane.bevis
`.trim().split('\n');

async function spela(b, sprak) {
  const p = await b.newPage({ viewport: { width: 1000, height: 900 }, locale: sprak === 'sv' ? 'sv-SE' : 'en-GB' });
  const fel = [];
  p.on('pageerror', e => fel.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/scheme|ERR_FILE_NOT_FOUND/.test(m.text())) fel.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(500);
  await p.evaluate(() => localStorage.clear());
  await p.reload(); await p.waitForTimeout(500);
  if (await p.locator('#splash').count()) { await p.click('#splash'); await p.waitForTimeout(1000); }
  const vilket = await p.evaluate(() => document.documentElement.lang);
  if (vilket !== sprak) fel.push('fel språk vid start: ' + vilket);
  const misstankt = /förstår inte ordet|känner jag inte till|ser du inte här|don't know the word|I don't know|you don't see|can't see that/i;
  for (const rad of STEG) {
    const fore = await p.evaluate(() => document.querySelectorAll('#log p').length);
    let vad;
    if (rad.startsWith('>')) {
      const nyckel = rad.slice(1); vad = '[' + nyckel + ']';
      const ok = await p.evaluate(nyckel => {
        const t = window.AVENTYRSTEXT[document.documentElement.lang].t[nyckel];
        const k = [...document.querySelectorAll('.samtalsval button')].find(b => b.textContent.trim() === t.trim());
        if (!k) return [...document.querySelectorAll('.samtalsval button')].map(b => b.textContent);
        k.click(); return true;
      }, nyckel);
      if (ok !== true) { fel.push(`Inget svar ${nyckel}. Svaren: ${JSON.stringify(ok)}`); break; }
    } else {
      vad = rad.split('|')[sprak === 'sv' ? 0 : 1];
      await p.evaluate(c => window.Spelmotor.skicka(c), vad);
    }
    await p.waitForTimeout(60);
    const ny = await p.evaluate(n => [...document.querySelectorAll('#log p')].slice(n).map(e => e.textContent), fore);
    const svar = ny.filter(t => t.trim() !== vad).join(' ¦ ');
    if (process.env.VISA) console.log(vad.padEnd(36), '→', svar.slice(0, 150));
    if (misstankt.test(svar)) fel.push(`"${vad}" → ${svar.slice(0, 160)}`);
  }
  const st = await p.evaluate(() => ({ poang: window.Spelmotor.tillstand.score, slut: window.Spelmotor.tillstand.over, drag: window.Spelmotor.tillstand.moves, saknas: Object.keys(window.AVENTYR.poang).filter(k => !window.Spelmotor.tillstand.scored[k]) }));
  await p.close();
  return { st, fel };
}

(async () => {
  const b = await chromium.launch();
  let allt = true;
  for (const sprak of (process.argv[2] ? [process.argv[2]] : ['sv', 'en'])) {
    const { st, fel } = await spela(b, sprak);
    const ok = st.poang === 180 && st.slut && !fel.length;
    allt = allt && ok;
    console.log(`${sprak}: ${ok ? 'PASS' : 'FAIL'} ${st.poang}/180 poäng, ${st.drag} drag, slut=${st.slut}${st.saknas.length ? ' saknas: ' + st.saknas : ''}`);
    fel.forEach(f => console.log('  FEL', f));
  }
  await b.close();
  process.exit(allt ? 0 : 1);
})();
