#!/usr/bin/env node
// Provar alla menyverb på alla klickbara föremål på alla platser och letar efter konstiga svar.
// Kör: node motor/verktyg/test/svep.js <äventyr>      (kräver Playwright)
const { chromium } = require('playwright'), path = require('path');
const namn = process.argv[2]; if (!namn) { console.error('Ange äventyret'); process.exit(2); }
const url = 'file://' + path.resolve(__dirname, '../../../aventyr', namn, 'index.html');
(async () => {
  const b = await chromium.launch(), m = await b.newPage(), fel = [];
  m.on('pageerror', e => fel.push(e.message)); m.on('console', x => { if (/Okänt/.test(x.text())) fel.push(x.text()); });
  await m.goto(url); await m.waitForTimeout(300); if (await m.$('#splash')) await m.click('#splash'); await m.waitForTimeout(400);
  const res = await m.evaluate(() => {
    const A = window.AVENTYR, Y = window.AVENTYRSDATA.bilder.ytor || {}, ut = [], SM = window.Spelmotor;
    const kallas = id => A.objekt[id].klicknamn || A.objekt[id].namn[1] || A.objekt[id].namn[0];
    const loggen = () => [...document.querySelectorAll('#log p')];
    for (const [rid, r] of Object.entries(A.rum)) for (const n of ((Y[r.bild] || {}).namn || [])) {
      if (n.startsWith('utgang:') || !A.objekt[n] || (A.objekt[n].plats !== rid && A.objekt[n].plats !== 'överallt')) continue;
      for (const v of ['undersök', 'ta', 'läs', 'öppna', 'prata med'].concat(A.objekt[n].klickverb || [])) {
        SM.tillstand.room = rid; SM.tillstand.over = false;
        const fore = loggen().length; SM.skicka(v + ' ' + kallas(n));
        const svar = loggen().slice(fore + 1).map(p => p.textContent).join(' | ');
        if (/förstår inte|känner jag inte|ser du inte här|undefined|NaN|\{[a-z]+\}|\[object/.test(svar)) ut.push(`${rid} / ${v} ${kallas(n)} → ${svar.slice(0, 110)}`);
        SM.skicka('titta');
      }
    }
    return ut;
  });
  console.log(res.join('\n') || '(inga konstiga svar)'); console.log('Antal:', res.length, '| Fel:', fel);
  await b.close(); process.exit(fel.length ? 1 : 0);
})();
