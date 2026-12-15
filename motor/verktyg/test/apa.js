// Slumpspel: trycker slumpmässigt i bilden, menyerna, ägodelarna och samtalen, och hoppar ibland
// till en slumpvis plats (alla körningar utom den första). Letar efter fel och trasiga texter.
// Kör: node motor/verktyg/test/apa.js <äventyr> [antal körningar] [steg per körning]   (kräver Playwright)
const { chromium } = require('playwright');
const path = require('path');
const [SPEL, KORNINGAR, STEG] = [process.argv[2], +(process.argv[3] || 6), +(process.argv[4] || 600)];
if (!SPEL) { console.error('Ange äventyret'); process.exit(2); }
(async () => {
  global.window = {}; require(path.resolve(__dirname, '../../../aventyr', SPEL, 'aventyr.js'));
  if (window.AVENTYR.lage !== 'klick') { console.log('Slumpspelet gäller klickäventyr. ' + SPEL + ' är ett textäventyr.'); return; }
  const b = await chromium.launch(); const totalt = { fel: [], konstigt: new Set(), rum: new Set(), samtal: new Set(), menyval: 0 };
  for (let k = 0; k < KORNINGAR; k++) {
    const m = await b.newPage({ viewport: { width: 900, height: 900 } });
    m.on('pageerror', e => totalt.fel.push(e.message)); m.on('console', x => { if (/Okänt|error/i.test(x.text()) && !x.text().includes('URL scheme')) totalt.fel.push(x.text()); });
    await m.goto(`file://${path.resolve(__dirname, '../../../aventyr', SPEL, 'index.html')}`); await m.waitForTimeout(300); await m.click('#splash'); await m.waitForTimeout(600);
    const res = await m.evaluate(async ([seed, STEG]) => {
      let x = seed * 9301 + 49297; const r = n => { x = (x * 9301 + 49297) % 233280; return Math.floor(x / 233280 * n); };
      const vila = ms => new Promise(f => setTimeout(f, ms));
      const D = window.AVENTYRSDATA.bilder.ytor || {}, cv = document.getElementById('scenbild'), ut = { konstigt: [], rum: [], samtal: [], menyval: 0 };
      const synlig = sel => [...document.querySelectorAll(sel)].filter(e => e.offsetParent !== null);
      for (let i = 0; i < STEG; i++) {
        if (window.Spelmotor.tillstand.over) break;
        if (seed > 1 && i % 30 === 0 && !window.Spelmotor.tillstand.samtal) { const rum = Object.keys(window.AVENTYR.rum); window.Spelmotor.tillstand.room = rum[r(rum.length)]; window.Spelmotor.skicka('titta'); }
        const fore = document.querySelectorAll('#log p').length;
        const svar = synlig('.samtalsval button'), meny = synlig('.klickmeny:not([hidden]) button').filter(b => !/Börja om|Ladda|Spara/.test(b.textContent));
        if (window.Spelmotor.tillstand.samtal) ut.samtal.push(window.Spelmotor.tillstand.samtal.id + '/' + window.Spelmotor.tillstand.samtal.nod);
        if (meny.length && r(10) < 9) { meny[r(meny.length)].click(); ut.menyval++; }
        else if (svar.length && r(10) < 8) svar[r(svar.length)].click();
        else {
          const val = r(10);
          if (val < 7) {
            const bild = cv.dataset.bild, y = D[bild]; if (!y) continue;
            const bin = atob(y.karta), karta = new Uint8Array(192 * 120); let p = 0;
            for (let j = 0; j < bin.length; j += 2) { karta.fill(bin.charCodeAt(j), p, p + bin.charCodeAt(j + 1)); p += bin.charCodeAt(j + 1); }
            const v = 1 + r(y.namn.length), pts = []; for (let j = 0; j < karta.length; j++) if (karta[j] === v) pts.push(j);
            if (!pts.length) continue;
            const pix = pts[r(pts.length)], rc = cv.getBoundingClientRect();
            cv.dispatchEvent(new MouseEvent('click', { bubbles: true, clientX: rc.left + ((pix % 192) + 0.5) * rc.width / 192, clientY: rc.top + (Math.floor(pix / 192) + 0.5) * rc.height / 120 }));
          } else if (val < 9) { const c = synlig('#agodelar button'); if (c.length) c[r(c.length)].click(); }
          else { const rc = cv.getBoundingClientRect(); cv.dispatchEvent(new MouseEvent('click', { bubbles: true, clientX: rc.left + 1, clientY: rc.top + 1 })); }
        }
        await vila(5);
        ut.rum.push(window.Spelmotor.tillstand.room);
        for (const p of [...document.querySelectorAll('#log p')].slice(fore)) if (/undefined|null|NaN|\{[a-z]+\}|\[object/.test(p.textContent)) ut.konstigt.push(p.textContent.slice(0, 120));
      }
      return ut;
    }, [k + 1, STEG]);
    res.konstigt.forEach(t => totalt.konstigt.add(t)); res.rum.forEach(t => totalt.rum.add(t)); res.samtal.forEach(t => totalt.samtal.add(t)); totalt.menyval += res.menyval;
    await m.close();
  }
  console.log('Platser besökta:', totalt.rum.size, '| samtalsnoder:', totalt.samtal.size, '| menyval:', totalt.menyval);
  console.log('Konstiga texter:', [...totalt.konstigt]); console.log('Fel:', [...new Set(totalt.fel)]);
  await b.close();
})();
