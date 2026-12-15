#!/usr/bin/env node
// Startar varje nod i varje samtal och väljer varje svar, både utan och med alla flaggor och föremål.
// Kör: node motor/verktyg/test/samtal.js <äventyr>      (kräver Playwright)
const { chromium } = require('playwright'), path = require('path');
const namn = process.argv[2]; if (!namn) { console.error('Ange äventyret'); process.exit(2); }
const url = 'file://' + path.resolve(__dirname, '../../../aventyr', namn, 'index.html');
(async () => {
  const b = await chromium.launch(), m = await b.newPage(), fel = [];
  m.on('pageerror', e => fel.push(e.message)); m.on('console', x => { if (/Okänt/.test(x.text())) fel.push(x.text()); });
  await m.goto(url); await m.waitForTimeout(300); if (await m.$('#splash')) await m.click('#splash'); await m.waitForTimeout(400);
  const r = await m.evaluate(() => {
    const A = window.AVENTYR, SM = window.Spelmotor, ut = { noder: 0, svar: 0, konstigt: [] };
    if (!A.samtal) return ut;
    const flaggor = new Set(); JSON.stringify(A, (k, v) => { if (k === 'satt') [].concat(v).forEach(f => flaggor.add(f)); return v; });
    const saker = Object.keys(A.objekt).filter(id => !A.objekt[id].fast);
    for (const lage of ['inga', 'alla']) for (const [id, s] of Object.entries(A.samtal)) for (const [nod, n] of Object.entries(s.noder)) {
      const antal = Array.isArray(n.val) ? n.val.length : 6;
      for (let i = -1; i < Math.max(antal, 1); i++) {
        const S = SM.tillstand; S.f = {}; S.over = false; S.valda = {};
        for (const o of saker) S.loc[o] = lage === 'alla' ? 'spelare' : (S.loc[o] === 'spelare' ? null : S.loc[o]);
        if (lage === 'alla') flaggor.forEach(f => S.f[f] = true);
        const fore = document.querySelectorAll('#log p').length;
        SM.samtal(id, nod); ut.noder++;
        const k = [...document.querySelectorAll('.samtalsval button')];
        if (i >= 0 && k[i]) { k[i].click(); ut.svar++; }
        for (const p of [...document.querySelectorAll('#log p')].slice(fore)) if (!p.textContent.trim() || /undefined|NaN|\{[a-z]+\}|\[object/.test(p.textContent)) ut.konstigt.push(`${id}/${nod}: ${p.textContent.slice(0, 90)}`);
        SM.skicka('titta');
      }
    }
    return ut;
  });
  console.log(`Noder startade: ${r.noder} | svar valda: ${r.svar}`); console.log('Konstiga:', r.konstigt, '| Fel:', fel);
  await b.close(); process.exit(fel.length || r.konstigt.length ? 1 : 0);
})();
