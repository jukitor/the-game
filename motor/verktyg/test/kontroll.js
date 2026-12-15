#!/usr/bin/env node
// Statisk kontroll av ett äventyr (ingen webbläsare behövs).
// Kör: node motor/verktyg/test/kontroll.js <äventyr>
// Hittar: klickytor utan föremål eller utgång, namnkrockar i menyerna, utgångar utan klickyta (klickläget),
// samtal som pekar på noder som inte finns, okända villkor, saknade handlingar och poängnycklar.
const path = require('path'), fs = require('fs');
const namn = process.argv[2];
if (!namn) { console.error('Ange äventyret, t.ex. kalsongerna'); process.exit(2); }
const rot = path.resolve(__dirname, '../../..'), mapp = path.join(rot, 'aventyr', namn);
global.window = {}; require(path.join(mapp, 'aventyr.js'));
const A = window.AVENTYR;
// Språkfiler (text/*.js): namnen kontrolleras för varje språk
const textmapp = path.join(mapp, 'text');
if (fs.existsSync(textmapp)) for (const f of fs.readdirSync(textmapp).filter(f => f.endsWith('.js')).sort()) require(path.join(textmapp, f));
const SPRAK = A.sprak || [null], TEXT = window.AVENTYRSTEXT || {};
const objektFor = sp => { const T = (sp && TEXT[sp] && TEXT[sp].objekt) || {}; const ut = {}; for (const [id, o] of Object.entries(A.objekt)) ut[id] = Object.assign({}, o, T[id] || {}); return ut; };
let O = objektFor(SPRAK[0]);
const bildmapp = A.bildmapp ? path.resolve(mapp, A.bildmapp) : path.join(mapp, 'bilder');
const ytor = fs.existsSync(path.join(bildmapp, 'bilddata.json')) ? (d => Object.assign({}, d.ytor || {}, Object.fromEntries(Object.entries(d.foto || {}).filter(([, f]) => f.yta).map(([n, f]) => [n, f.yta]))))(JSON.parse(fs.readFileSync(path.join(bildmapp, 'bilddata.json')))) : {};
const VILLKOR = new Set(['flagga', 'inteFlagga', 'bar', 'inteBar', 'har', 'inteHar', 'inom', 'inteInom', 'plats', 'intePlats', 'objektPa', 'inteObjektPa', 'oppen', 'stangd', 'inventarieTom', 'objekt', 'mottagare', 'fras', 'ord', 'inteOrd', 'franGrupp', 'inteFranGrupp', 'fran', 'poangMinst', 'alla', 'nagon', 'inte']);
let fel = 0, varn = 0;
const F = m => { console.log('FEL  ' + m); fel++; }, V = m => { console.log('OBS  ' + m); varn++; };
const kallas = id => O[id].klicknamn || O[id].namn[1] || O[id].namn[0];
for (const sp of SPRAK) { O = objektFor(sp); const pre = sp && SPRAK.length > 1 ? `[${sp}] ` : '';
for (const [rid, r] of Object.entries(A.rum)) {
  if (!r.bild) continue;
  if (!O[Object.keys(O)[0]].namn) { F('föremålen saknar namn' + (sp ? ' på ' + sp : '')); break; }
  const y = ytor[r.bild];
  if (!y) { if (A.lage === 'klick' && sp === SPRAK[0]) V(`${rid}: bilden ${r.bild} har inga klickytor`); continue; }
  const har = Object.keys(O).filter(id => O[id].plats === rid || (O[id].plats === 'överallt' && O[id].grupp === r.grupp) || (O[O[id].plats] && O[O[id].plats].plats === rid));
  for (const n of y.namn) {
    if (n.startsWith('utgang:')) { if (!r.utgangar[n.slice(7)]) F(`${rid}: klickytan ${n} men ingen sådan utgång`); continue; }
    if (!O[n]) { V(`${rid}: klickytan ${n} har inget föremål (går inte att klicka)`); continue; }
    if (O[n].plats !== rid && O[n].plats !== 'överallt' && O[n].plats !== null && !(O[O[n].plats] && O[O[n].plats].plats === rid)) V(`${rid}: ${n} har plats ${O[n].plats}`);
    const p = ' x ' + kallas(n).toLowerCase() + ' '; let b = null, l = 0;
    for (const id of har.concat([n])) for (const w of O[id].namn.map(x => x.toLowerCase())) if (p.includes(' ' + w + ' ') && w.length > l) { b = id; l = w.length; }
    if (b !== n) F(`${pre}${rid}: menynamnet "${kallas(n)}" för ${n} pekar på ${b} (sätt klicknamn eller ändra namn)`);
  }
  if (A.lage === 'klick') for (const [d, till] of Object.entries(r.utgangar)) {
    const syns = n => n === 'utgang:' + d || (O[n] && O[n].utgang === d) || Object.entries(r.utgangar).some(([d2, t2]) => t2 === till && n === 'utgang:' + d2);
    if (pre === '' || sp === SPRAK[0]) if (!y.namn.some(syns)) V(`${rid}: utgången ${d} syns inte i bilden (visas som knapp)`);
  }
}
}
const kolla = (om, var_) => { for (const o of [].concat(om)) if (o && typeof o === 'object') for (const k of Object.keys(o)) { if (!VILLKOR.has(k)) F(`okänt villkor ${k} i ${var_}`); if (['alla', 'nagon'].includes(k)) kolla(o[k], var_); if (k === 'inte') kolla(o[k], var_); } };
const handl = (g, var_) => { for (const h of [].concat(g || [])) { if (!h || typeof h !== 'object') continue; if (h.om) kolla(h.om, var_); if (h.kor && !(A.handlingar || {})[h.kor]) F(`handlingen ${h.kor} saknas (${var_})`); if (h.samtal && !(A.samtal || {})[h.samtal]) F(`samtalet ${h.samtal} saknas (${var_})`); if (h.poang && !(A.poang || {})[h.poang]) F(`poängnyckeln ${h.poang} saknas (${var_})`); if (h.sedan) handl(h.sedan, var_); } };
(A.regler || []).forEach((r, i) => { if (r.om) kolla(r.om, 'regel ' + i); handl(r.gor, 'regel ' + i); });
for (const [k, h] of Object.entries(A.handlingar || {})) handl(h, 'handling ' + k);
for (const [rid, r] of Object.entries(A.rum)) { for (const p of [].concat(r.passage && typeof r.passage !== 'string' ? r.passage : [], r.vidIntrade || [])) { if (p.om) kolla(p.om, 'rum ' + rid); handl(p.gor, 'rum ' + rid); } }
(A.ledtradar || []).forEach((l, i) => { if (l.om) kolla(l.om, 'ledtråd ' + i); });
for (const [sid, s] of Object.entries(A.samtal || {})) for (const [nid, n] of Object.entries(s.noder)) {
  handl(n.gor, `samtal ${sid}/${nid}`);
  if (typeof n.val === 'string') { if (!s.noder[n.val]) F(`samtal ${sid}/${nid}: val "${n.val}" saknas`); continue; }
  for (const v of n.val || []) { if (v.till && !s.noder[v.till]) F(`samtal ${sid}/${nid}: till "${v.till}" saknas`); if (v.om) kolla(v.om, `samtal ${sid}/${nid}`); handl(v.gor, `samtal ${sid}/${nid}`); }
  if (!s.noder[s.start]) F(`samtal ${sid}: startnoden saknas`);
}
// Flaggor som läses men aldrig sätts (t.ex. en ledtråd som aldrig kan försvinna)
const satta = new Set(), lasta = new Set();
JSON.stringify(A, (k, v) => { if (k === 'satt') [].concat(v).forEach(f => satta.add(f)); if (k === 'flagga' || k === 'inteFlagga') [].concat(v).forEach(f => lasta.add(f)); return v; });
for (const f of lasta) if (!satta.has(f)) V(`flaggan "${f}" läses men sätts aldrig`);
console.log(`\n${fel} fel, ${varn} observationer`); process.exit(fel ? 1 : 0);
