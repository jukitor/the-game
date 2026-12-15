// Spelar hela Orfeusakten i klickläget på en simulerad iPhone, bara med tryck, på svenska eller engelska.
// VARNING: innehåller lösningen.
// Kör: node aventyr/orfeus/verktyg/klicktest.js [sv|en] [mapp för skärmbilder]  (kräver Playwright)
const { chromium, devices } = require('playwright');
const path = require('path');
const SPRAK = process.argv[2] || 'sv', BILDER = process.argv[3];
const URL = 'file://' + path.resolve(__dirname, '../index.html');
global.window = {};
require('../text/sv.js'); require('../text/en.js');
const T = window.AVENTYRSTEXT[SPRAK];
const MENY = {
  sv: { undersok: 'Undersök', ta: 'Ta', oppna: 'Öppna', prata: 'Prata med', anvand: 'Använd …', getill: 'Ge till …', visafor: 'Visa för …', tasak: 'Ta {sak}', ak: 'Åk till {station}', klivpa: 'Kliv på', anvandfast: 'Använd' },
  en: { undersok: 'Examine', ta: 'Take', oppna: 'Open', prata: 'Talk to', anvand: 'Use …', getill: 'Give to …', visafor: 'Show to …', tasak: 'Take {sak}', ak: 'Travel to {station}', klivpa: 'Board', anvandfast: 'Use' },
}[SPRAK];
const stor = s => s.charAt(0).toUpperCase() + s.slice(1);
const namn = id => T.objekt[id].klicknamn || T.objekt[id].namn[1] || T.objekt[id].namn[0];

(async () => {
  const b = await chromium.launch(); const fel = [];
  const ctx = await b.newContext({ ...devices['iPhone 13'], locale: SPRAK === 'sv' ? 'sv-SE' : 'en-GB' });
  const m = await ctx.newPage();
  m.on('pageerror', e => fel.push(e.message));
  m.on('console', x => { if (x.type() === 'error' && !/scheme|ERR_FILE_NOT_FOUND/.test(x.text())) fel.push(x.text()); });
  await m.goto(URL); await m.evaluate(() => localStorage.clear()); await m.reload(); await m.waitForTimeout(500);
  await m.tap('#splash'); await m.waitForTimeout(1500);
  let steg = 0, bildnr = 0;
  const rum = () => m.evaluate(() => document.querySelector('#scenbild').dataset.bild || '');
  const sista = (n = 2) => m.evaluate(n => [...document.querySelectorAll('#log p')].slice(-n).map(e => e.textContent.slice(0, 110)), n);
  // En punkt mitt i en klickyta i fotots klickkarta (den punkt som ligger längst från ytans kant)
  const punkt = id => m.evaluate(id => {
    const bild = document.querySelector('#scenbild').dataset.bild;
    const f = window.AVENTYRSDATA.bilder.foto && window.AVENTYRSDATA.bilder.foto[bild];
    const y = f && f.yta; if (!y) return null;
    const W = y.bredd, H = y.hojd, bin = atob(y.karta), k = new Uint8Array(W * H); let p = 0;
    for (let i = 0; i < bin.length; i += 2) { k.fill(bin.charCodeAt(i), p, p + bin.charCodeAt(i + 1)); p += bin.charCodeAt(i + 1); }
    const v = y.namn.indexOf(id) + 1; if (!v) return null;
    let bast = null, bd = -1;
    for (let yy = 0; yy < H; yy += 2) for (let xx = 0; xx < W; xx += 2) {
      if (k[yy * W + xx] !== v) continue;
      let d = 0; while (d < 60) { d++; const ok = [[d, 0], [-d, 0], [0, d], [0, -d]].every(([dx, dy]) => { const X = xx + dx, Y = yy + dy; return X >= 0 && Y >= 0 && X < W && Y < H && k[Y * W + X] === v; }); if (!ok) break; }
      if (d > bd) { bd = d; bast = [(xx + 0.5) / W, (yy + 0.5) / H, d]; }
    }
    return bast;
  }, id);
  const tryck = async id => {
    const pt = await punkt(id); if (!pt) throw new Error('Ingen klickyta ' + id + ' i ' + await rum());
    const r = await m.locator('#scenbild').boundingBox();
    await m.tap('#scenbild', { position: { x: pt[0] * r.width, y: pt[1] * r.height } });
    await m.waitForTimeout(350); steg++;
  };
  const knapp = async (sel, text) => {
    const esc = text.replace(/[.?*+()[\]]/g, '\\$&');
    const k = m.locator(sel, { hasText: new RegExp('^\\s*' + esc + '\\s*$', 'i') }).first();
    if (!await k.count()) throw new Error(`Inget val "${text}". Finns: ` + JSON.stringify(await m.evaluate(s => [...document.querySelectorAll(s)].map(e => e.textContent), sel)));
    await k.tap(); await m.waitForTimeout(400); steg++;
  };
  const valj = text => knapp('.klickmeny:not([hidden]) button', text);
  const v = (nyckel, fyll = {}) => valj(MENY[nyckel].replace(/\{(\w+)\}/g, (_, k) => fyll[k]));
  const pa = id => valj(stor(namn(id)));                                  // ett föremål i en undermeny
  const sak = async id => { await knapp('#agodelar button', stor(namn(id))); };
  const svara = async nyckel => { await knapp('.samtalsval:not([hidden]) button', T.t[nyckel]); };
  const svarAlla = async (...k) => { for (const x of k) await svara(x); };
  const logg = async (vad, n = 1) => console.log(('[' + await rum() + ']').padEnd(14), vad.padEnd(26), '→', (await sista(n)).join(' | '));
  const bild = async () => { if (BILDER) await m.screenshot({ path: path.join(BILDER, `klick_${SPRAK}_${String(++bildnr).padStart(2, '0')}_${await rum()}.png`) }); };
  const ak = async station => { await tryck('taxi'); await v('ak', { station: T.t['st.' + station] }); await m.waitForTimeout(500); };
  const anvand = async (a, b) => { await sak(a); await v('anvand'); await pa(b); };
  const ge = async (a, p) => { await sak(a); await v('getill'); await pa(p); };
  const visa = async (a, p) => { await sak(a); await v('visafor'); await pa(p); };

  try {
    // Lägenheten
    await bild();
    await tryck('vykort'); await v('undersok'); await tryck('vykort'); await v('ta');
    await anvand('vykort', 'vattenkokare'); await logg('ångan', 2);
    await tryck('bokhylla'); await v('tasak', { sak: namn('kim') });
    await anvand('kim', 'vykort'); await logg('chiffret');
    await tryck('skrivbord'); await v('oppna');
    for (const s of ['passerkort', 'krita', 'passfoton']) { await tryck('skrivbord'); await v('tasak', { sak: namn(s) }); }
    await tryck('rock'); await v('ta'); await tryck('tidning'); await v('ta');
    await tryck('utgang:ut'); await bild();
    // Parken
    await ak('park'); await bild();
    await tryck('merrion'); await v('prata');
    await svarAlla('sm.merrion.a2', 'sm.merrion.q1', 'sm.merrion.q2', 'sm.merrion.q3', 'sm.merrion.q4', 'sm.merrion.q5', 'sm.merrion.slut'); await logg('Merrion');
    // Departmentet
    await ak('avd'); await bild();
    await tryck('anslagstavla'); await v('undersok');
    await tryck('portier'); await v('prata'); await svarAlla('sm.portier.q1', 'sm.portier.slut');
    await tryck('utgang:ner'); await bild();
    await tryck('liggare'); await v('undersok');
    await tryck('pargeter'); await v('prata'); await svarAlla('sm.pargeter.q2', 'sm.pargeter.q3', 'sm.pargeter.slut');
    await tryck('kortregister'); await v('undersok'); await tryck('fichelador'); await v('undersok');
    await anvand('fiche', 'lasapparat'); await logg('fichen');
    await tryck('utgang:upp');
    // Hem: skriv meddelandet
    await ak('gata'); await tryck('utgang:in'); await tryck('skrivmaskin'); await v('anvandfast');
    await logg('lappen'); await tryck('utgang:ut');
    // Gömstället
    await ak('kyrk'); await bild(); await anvand('lapp', 'losa_stenen'); await logg('gömstället');
    await ak('gata'); await anvand('krita', 'lyktstolpe'); await logg('kritstrecket');
    await ak('kyrk'); await tryck('losa_stenen'); await v('oppna'); await tryck('losa_stenen'); await v('tasak', { sak: namn('kuvert') });
    await sak('kuvert'); await v('oppna'); await logg('kuvertet');
    // Kessler
    await ak('bok'); await bild(); await visa('kort_halva', 'kessler'); await visa('passfoton', 'kessler'); await logg('passet');
    // Berlin
    await ak('flyg'); await bild(); await tryck('utgang:upp'); await bild();
    await svarAlla('sm.lowe.q1', 'sm.lowe.q2', 'sm.lowe.q3', 'sm.lowe.slut');
    await tryck('skap'); await v('oppna'); await tryck('skap'); await v('tasak', { sak: namn('mynt') }); await tryck('skap'); await v('tasak', { sak: namn('tandsticksask') });
    await tryck('gastbok'); await v('undersok'); await logg('gästboken');
    await tryck('utgang:ut'); await bild(); await tryck('utgang:ö'); await svara('sm.grans.a3'); await bild();
    await tryck('pelargon'); await v('undersok'); await tryck('hallplats'); await v('klivpa'); await logg('spårvagnen');
    await tryck('utgang:in'); await bild();
    await tryck('kypare'); await v('prata'); await svara('sm.kypare.a3');
    await ge('tandsticksask', 'ilse'); await logg('bytet'); await bild();
    await tryck('utgang:ut'); await sak('ilses_ask'); await v('oppna');
    // Ta filmen ur asken (asken bärs, så dess innehåll visas i menyn för asken)
    await sak('ilses_ask'); await v('tasak', { sak: namn('mikrofilm') });
    await anvand('mikrofilm', 'mynt'); await logg('myntet');
    await tryck('utgang:v'); await logg('gränsen'); await tryck('utgang:v');
    await anvand('mynt', 'filmlasare'); await logg('filmen');
    await tryck('lowe'); await v('prata'); await svara('sm.lowe.q5'); await bild();
    await tryck('vane'); await v('prata'); await svarAlla('sm.vane.a1', 'sm.vane.fane', 'sm.vane.bevis'); await logg('slutet', 3); await bild();
  } catch (e) { fel.push(e.message.split('\n')[0]); }
  const st = await m.evaluate(() => ({ p: window.Spelmotor.tillstand.score, slut: window.Spelmotor.tillstand.over }));
  const ok = st.p === 180 && st.slut && !fel.length;
  console.log(`${SPRAK}: ${ok ? 'PASS' : 'FAIL'} ${st.p}/180 poäng, ${steg} tryck, slut=${st.slut}`);
  console.log('FEL', fel);
  await b.close();
  process.exit(ok ? 0 : 1);
})();
