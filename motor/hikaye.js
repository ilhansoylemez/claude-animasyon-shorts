// hikaye.js — "Yamuk Kule": çekimler, kamera, oyuncular. Her şey t'nin (saniye) fonksiyonu: aynı t, aynı kare.
import * as T from 'three';
import { malzeme, D, G, egri, rast } from './boya.js';
import { kuleYap } from './kule.js';
import { karakter, esya } from './karakter.js';
export const SURE = 60.4, FPS = 30;
export const kis = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ara = (t, a, b) => { const x = kis((t - a) / (b - a)); return x * x * x * (x * (x * 6 - 15) + 10); }, kar = (a, b, x) => a + (b - a) * x;
const v3 = (...a) => new T.Vector3(...a);

// ---- ışık ----
const ISIK = {
  gunduz: { g: [-.55, .72, .62], i: [1.12, 1.06, .95], k: [.52, .58, .84], u: '#2f7fdc', a: '#bfe0f7', s: [55, 460] },
  aksam: { g: [.8, .34, .5], i: [1.28, .98, .66], k: [.47, .38, .72], u: '#5a5fae', a: '#ffc27d', s: [45, 380] },
  gece: { g: [-.45, .62, .6], i: [.86, .98, 1.34], k: [.27, .32, .68], u: '#14246a', a: '#4f74cc', s: [40, 330] },
};
function isikAyarla(w, a, b = a, x = 0) {
  const A = ISIK[a], B = ISIK[b], m = (p, q) => v3(...p).lerp(v3(...q), x); G.uGunes.value.copy(m(A.g, B.g).normalize()); G.uIsik.value.copy(m(A.i, B.i)); G.uGolge.value.copy(m(A.k, B.k));
  const u = new T.Color(A.u).lerp(new T.Color(B.u), x), l = new T.Color(A.a).lerp(new T.Color(B.a), x); w.gok.material.uniforms.uU.value.set(u.r, u.g, u.b); w.gok.material.uniforms.uA.value.set(l.r, l.g, l.b); G.uSis.value.set(l.r, l.g, l.b); G.uSisA.value.set(kar(A.s[0], B.s[0], x), kar(A.s[1], B.s[1], x));
}
// ---- dünya ----
export function dunyaKur(sahne) {
  const w = { set: {}, kart: [] }, kutu = new T.BoxGeometry(1, 1, 1);
  const grup = (ad, x) => { const g = new T.Group(); g.position.x = x; sahne.add(g); w.set[ad] = g; return g; };
  const ek = (g, geo, m, p = [0, 0, 0], o = [1, 1, 1], ry = 0) => { const a = new T.Mesh(geo, m); a.position.set(...p); a.scale.set(...o); a.rotation.y = ry; g.add(a); return a; };
  w.gok = new T.Mesh(new T.SphereGeometry(900, 32, 24), new T.ShaderMaterial({ glslVersion: T.GLSL3, side: T.BackSide, depthWrite: false, uniforms: { uMod: G.uMod, uU: { value: v3() }, uA: { value: v3() } }, vertexShader: 'out vec3 p; void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'precision highp float; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; in vec3 p; uniform vec3 uU,uA; uniform int uMod; void main(){ if(uMod==1) discard; float h=normalize(p).y; o0=vec4(mix(uA,uU,smoothstep(-.02,.55,h)),1.); o1=vec4(.5,.5,.5,0.); }' })); w.gok.renderOrder = -10; w.gok.frustumCulled = false; sahne.add(w.gok);
  const cim = D.cim(), tas = D.tas(), ahsap = D.ahsap(), kiremit = D.kiremit();
  const cephe = [[40, 62, 72], [18, 58, 63], [28, 66, 67], [6, 48, 62], [46, 50, 80], [200, 26, 68]].map(a => D.cephe(...a));
  const cati = new T.CylinderGeometry(.02, .74, 1, 4, 1); cati.rotateY(Math.PI / 4);
  // --- meydan
  const m = grup('meydan', 0); w.sars = egri(0, 13);
  ek(m, new T.PlaneGeometry(1600, 1600).rotateX(-Math.PI / 2), malzeme({ doku: cim, tek: [110, 110] }));
  ek(m, new T.CylinderGeometry(15, 15.4, .3, 64), malzeme({ doku: tas, tek: [1, 1], renk: '#fff4e2' }), [0, .02, 0]);
  ek(m, new T.PlaneGeometry(9, 120).rotateX(-Math.PI / 2), malzeme({ doku: tas, tek: [1, 13] }), [0, .1, 74]);
  w.kule = kuleYap(); m.add(w.kule);
  const kat = new T.Group(); m.add(kat); w.katedral = kat; const kd = D.katedral(); ek(kat, kutu, malzeme({ doku: kd, tek: [2, 1] }), [-46, 11, -34], [48, 22, 22]); ek(kat, kutu, malzeme({ doku: kd, tek: [2, .5] }), [-46, 25, -34], [48, 9, 10]);
  const ucgen = new T.Shape([[-.5, 0], [.5, 0], [0, .5]].map(a => new T.Vector2(...a))), prizma = new T.ExtrudeGeometry(ucgen, { depth: 1, bevelEnabled: false }); prizma.translate(0, 0, -.5); prizma.rotateY(Math.PI / 2);
  for (const [y, d] of [[29.5, 11.5], [22, 23.6]]) ek(kat, prizma, malzeme({ doku: kiremit, tek: d > 20 ? [9, 5] : [9, 4] }), [-46, y, -34], [50, d > 20 ? 7 : 9, d]);
  const r = rast(77); w.evler = [];
  for (let i = 0; i < 46; i++) { const a = -Math.PI * (.03 + .94 * i / 45), R = 88 + r() * 52, x = Math.cos(a) * R * 1.15, z = Math.sin(a) * R, h = 9 + r() * 9, g = 10 + r() * 6; if (x < -18 && x > -76 && z > -60) continue;
    ek(m, kutu, malzeme({ doku: cephe[i % 6], egri: w.sars }), [x, h / 2, z], [g, h, g], -a + Math.PI / 2 + r() * .4); ek(m, cati, malzeme({ doku: kiremit, tek: [6, 2], egri: w.sars }), [x, h + 2.1, z], [g * 1.08, 4.4, g * 1.08], -a + Math.PI / 2); }
  const servi = new T.SphereGeometry(1, 12, 10), top = new T.IcosahedronGeometry(1, 2), govde = new T.CylinderGeometry(.35, .5, 1, 8), gM = malzeme({ renk: '#7a4a2b' });
  for (let i = 0; i < 40; i++) { const a = -Math.PI * r(), R = 48 + r() * 34, x = Math.cos(a) * R * 1.2, z = Math.sin(a) * R; if ((x < -14 && x > -78) || Math.abs(x) < 13) continue; const h = 8 + r() * 7; if (i % 3) { ek(m, servi, malzeme({ renk: i % 2 ? '#2f7a43' : '#3c8a48' }), [x, h / 2 + 1, z], [1.7, h / 2, 1.7]); ek(m, govde, gM, [x, .8, z], [1, 1.6, 1]); } else { ek(m, govde, gM, [x, 3, z], [1, 6, 1]); ek(m, top, malzeme({ renk: '#58a044' }), [x, 7.4, z], [4.6, 2, 4.6]); } }
  for (let i = 0; i < 9; i++) ek(m, servi, malzeme({ renk: ['#5d9f56', '#6aa866', '#4f9160'][i % 3] }), [-330 + i * 84, -8, -260 - r() * 60], [80, 34 + r() * 26, 40]);
  // iskele
  w.iskele = new T.Group(); m.add(w.iskele); const am = malzeme({ doku: ahsap }), n = 14; w.iskeleKat = [];
  for (let k = 0; k < 4; k++) { const g = new T.Group(); w.iskele.add(g); w.iskeleKat.push(g); const y0 = k ? 10.6 + (k - 1) * 6.1 : 0, h = k ? 6.1 : 10.6; for (let i = 0; i < n; i++) { const a = i / n * 6.283, b = (i + 1) / n * 6.283; ek(g, govde, am, [Math.cos(a) * 11, y0 + h / 2, Math.sin(a) * 11], [.5, h + .6, .5]); const o = ek(g, kutu, am, [Math.cos((a + b) / 2) * 10.4, y0 + h, Math.sin((a + b) / 2) * 10.4], [5.1, .28, 1.9], -(a + b) / 2 + Math.PI / 2); if (i % 3 === 0) { const c = ek(g, govde, am, [Math.cos((a + b) / 2) * 11, y0 + h / 2, Math.sin((a + b) / 2) * 11], [.35, h * 1.05, .35], -(a + b) / 2 + Math.PI / 2); c.rotation.z = .55; } } }
  // malzeme yığınları
  w.santiye = new T.Group(); m.add(w.santiye); const mm = malzeme({ doku: D.mermer(), tek: [.4, .5] }); for (const [x, y, z, s] of [[-15, .8, 13, 1.6], [-13, .8, 13.6, 1.6], [-14, 2.3, 13.2, 1.5], [15.5, .9, 11, 1.8], [17.6, .8, 12, 1.6]]) ek(w.santiye, kutu, mm, [x, y, z], [s * 1.25, s, s], x);
  w.varil = new T.Group(); m.add(w.varil); for (const [x, z] of [[-12.5, 14], [-14.4, 15], [-13.2, 16.6], [13.6, 15]]) ek(w.varil, new T.CylinderGeometry(1, 1, 2.6, 20), malzeme({ renk: x > 0 ? '#c7823a' : '#7f8c99' }), [x, 1.35, z]);
  { const g = w.varil; ek(g, kutu, malzeme({ renk: '#c8452e' }), [9.4, 1.6, 15.5], [4.2, 2.1, 2.2]); ek(g, new T.CylinderGeometry(1.25, .7, 1.7, 20), malzeme({ renk: '#9aa3ad' }), [9.4, 3.4, 15.5]); for (const x of [8, 10.8]) { const c = ek(g, new T.CylinderGeometry(.75, .75, .4, 20), malzeme({ renk: '#3a3440' }), [x, .75, 16.75]); c.rotation.x = Math.PI / 2; } }
  // --- toprak kesiti
  const p = grup('toprak', 1000); w.kil = egri(-46, 46); w.kule2 = kuleYap(); p.add(w.kule2); const tm = malzeme({ doku: D.toprak(), tek: [1, 1], egri: w.kil });
  ek(p, new T.BoxGeometry(110, 46, 40, 40, 60, 1), tm, [0, -23.05, -10.6]); ek(p, new T.PlaneGeometry(900, 500).rotateX(-Math.PI / 2), malzeme({ doku: cim, tek: [60, 34] }), [0, .03, -240.7]); ek(p, kutu, malzeme({ doku: cim, tek: [12, .2] }), [0, -.5, 9.45], [110, 1.3, .25]);
  w.temel = ek(p, kutu, malzeme({ doku: D.mermer(), tek: [1.6, .8], renk: '#e9d6b8' }), [0, -1.7, 9.55], [19.6, 3.2, .5]);
  for (let i = 0; i < 14; i++) { const x = -78 + i * 12, h = 8 + (i * 37 % 7), a = kutu; if (Math.abs(x) < 14) continue; ek(p, a, malzeme({ doku: cephe[i % 6] }), [x, h / 2, -52 - i % 3 * 9], [10, h, 10]); ek(p, cati, malzeme({ doku: kiremit, tek: [6, 2] }), [x, h + 2, -52 - i % 3 * 9], [11, 4.4, 11]); }
  // --- gece: ritim
  const e = grup('gece', 2000); ek(e, new T.PlaneGeometry(900, 900).rotateX(-Math.PI / 2), malzeme({ doku: tas, tek: [70, 70], renk: '#cfd3f0' })); w.bina = [];
  [[-11, 3, 4], [0, 5, 2], [11, 7, 0]].forEach(([x, k, c], j) => { const b = []; for (let i = 0; i < k; i++) { const g = new T.Group(); e.add(g); ek(g, kutu, malzeme({ doku: D.cephe([40, 18, 6][j], 58, 70, 1) }), [0, 0, 0], [7.4, 3.6, 6]); ek(g, kutu, malzeme({ renk: '#eadcc2' }), [0, 1.75, 0], [7.9, .35, 6.5]); if (i === k - 1) ek(g, cati, malzeme({ doku: kiremit, tek: [6, 2] }), [0, 3.4, 0], [8.2, 3, 6.8]); b.push(g); } w.bina.push({ x, k, b }); });
  for (let i = 0; i < 12; i++) { const h = 12 + i * 5 % 9; ek(e, kutu, malzeme({ doku: cephe[i % 6] }), [-72 + i * 13, h / 2, -52], [12, h, 10]); ek(e, cati, malzeme({ doku: kiremit, tek: [6, 2] }), [-72 + i * 13, h + 2, -52], [13, 5, 11]); }
  // --- mutfak: muhallebi
  const u = grup('mutfak', 3000); ek(u, new T.PlaneGeometry(60, 40), malzeme({ doku: D.karo(), tek: [6, 4] }), [0, 8, -9]); ek(u, kutu, malzeme({ doku: ahsap, tek: [3, 2] }), [0, -.5, 0], [34, 1, 13]);
  w.tabak = new T.Group(); u.add(w.tabak); ek(w.tabak, new T.LatheGeometry([[0, 0], [2.2, 0], [3.7, .55], [3.9, .7], [3.6, .7], [2.2, .22], [0, .22]].map(a => new T.Vector2(...a)), 64), malzeme({ renk: '#e8f0f7', cift: true }));
  w.muh = egri(.2, 2.6); ek(w.tabak, new T.LatheGeometry([[2.15, 0], [2.12, .5], [1.9, 1.35], [1.62, 2], [1.35, 2.28], [1, 2.4], [0, 2.42]].map(a => new T.Vector2(...a)), 64, 0, 6.2832), malzeme({ renk: '#fff1d8', cift: true, egri: w.muh }), [0, .22, 0]);
  ek(w.tabak, new T.LatheGeometry([[1.42, 2.22], [1.05, 2.47], [0, 2.5]].map(a => new T.Vector2(...a)), 48), malzeme({ renk: '#b8662c', cift: true, egri: w.muh }), [0, .22, 0]);
  w.kasik = new T.Group(); w.tabak.add(w.kasik); w.kasik.position.y = 1.4; const km = malzeme({ renk: '#c3ccd8' }); ek(w.kasik, new T.CylinderGeometry(.15, .13, 5.2, 12), km, [0, 2.6, 0]); ek(w.kasik, servi, km, [0, 5.7, 0], [.62, .95, .2]);
  ek(u, new T.CylinderGeometry(1, .8, 2.4, 24), malzeme({ renk: '#d0523c' }), [-7.6, 1.2, -3.4]); ek(u, new T.CylinderGeometry(1.2, 1.2, 3.4, 24), malzeme({ renk: '#e8b23f' }), [7.8, 1.7, -4]); ek(u, new T.CylinderGeometry(1.3, 1.3, .5, 24), malzeme({ renk: '#7a4a2b' }), [7.8, 3.6, -4]);
  // --- kart havuzu
  const pl = new T.PlaneGeometry(1, 1); for (let i = 0; i < 110; i++) { const a = new T.Mesh(pl, malzeme({ kart: 1 })); a.visible = false; a.frustumCulled = false; sahne.add(a); w.kart.push(a); }
  return w;
}
// ---- oyuncu kadrosu (hepsi bizim) ----
const K = {
  usta: { kiyafet: '#8b2f45', sapka: 'bere', sapkaRenk: '#6e2036', sakal: '#6a4630', kusak: '#e8b54a', etek: 1 }, isci: { kiyafet: '#d08a3c', sapka: 'kukuleta', sapkaRenk: '#5c7f46', onluk: '#8a5a34' }, isci2: { kiyafet: '#4f86a8', sac: '#2f2230', biyik: '#2f2230', onluk: '#a9743f' },
  yeni: { kiyafet: '#2f6f73', sapka: 'bere', sapkaRenk: '#d9a531', biyik: '#3a2622', kusak: '#c9503a', etek: 1 }, yeni2: { kiyafet: '#7a5aa6', sac: '#a65a2c', kusak: '#e8c15a' }, asker: { kiyafet: '#a93434', sapka: 'migfer', kusak: '#f0e2c0' },
  muh: { kiyafet: '#4b5a70', sapka: 'fotr', biyik: '#2c2024', kusak: '#4b5a70' }, muh2: { kiyafet: '#8a6b4a', sapka: 'fotr', sapkaRenk: '#8a7a5a', gozluk: 1, kusak: '#8a6b4a' }, prof: { kiyafet: '#f1f3f7', kel: '#e4e6ee', gozluk: 1, biyik: '#d8dbe4', kusak: '#3f6fb0' },
  tur: [{ kiyafet: '#e8573f', sapka: 'kep' }, { kiyafet: '#3f9f8a', sac: '#5a3420' }, { kiyafet: '#f0b93a', sac: '#20161c', gozluk: 1 }, { kiyafet: '#7f63c0', sapka: 'kep', sapkaRenk: '#e85f8d' }, { kiyafet: '#4a8fd0', sac: '#b9722f', sakal: '#b9722f' }], satici: { kiyafet: '#3f7a4a', sapka: 'kep', sapkaRenk: '#d0402f', biyik: '#4a2c20' },
};
const adim = (t, h = 1.5) => Math.floor(((t * h) % 1 + 1) % 1 * 8);

// ---- çekimler: [başlangıç, bitiş, fonksiyon]. Zamanlar zaman.json'daki kelimelere kilitli ----
export function kare(w, k, t, sis) {
  let nk = 0; const S = { odak: 20, coc: 0, parla: 0, koyu: 0, sars: 0, fov: 42, cila: [1, 1, 1], golge: 46, merkez: null }; let P = v3(), B = v3(), rol = 0;
  for (const a in w.set) w.set[a].visible = false; for (const a of w.kart) a.visible = false;
  w.sars.a.value.set(0, 0, 1, 0); w.kil.a.value.set(0, 0, 1, 0); w.muh.a.value.set(0, 0, 1, 0); w.iskele.visible = w.santiye.visible = w.varil.visible = false; w.temel.rotation.z = 0;
  const kam = (p, b, f = 42, r = 0) => { P.set(...p); B.set(...b); S.fov = f; rol = r; }, mix3 = (a, b, x) => a.map((q, i) => kar(q, b[i], x)), ac = (ad) => { w.set[ad].visible = true; };
  const kart = (d, x, y, z, g, h, { ters = 0, don = 0, isiksiz = 0, yat = 0 } = {}) => { const a = w.kart[nk++]; if (!a) return; a.visible = true; a.material.uniforms.uTex.value = d; a.material.uniforms.uIsiksiz.value = isiksiz; a.position.set(x, y, z); a.scale.set(ters ? -g : g, h, 1); a.userData = { don, yat }; };
  const kisi = (o, x, z, { y = 0, h = 2.5, ters = 0, don = 0 } = {}) => kart(karakter(o), x, y + h * .475, z, h * .6, h, { ters, don });
  const bulut = (o = 0, y = 0) => [[-150, 88, 60], [-60, 120, 76], [70, 98, 66], [165, 130, 84], [10, 160, 58]].forEach(([x, Y, s], i) => kart(esya('bulut'), x + o + t * 1.6, Y + y, -440 - i * 9, s, s, { isiksiz: 1 }));
  const kule = (a, k2 = w.kule) => k2.userData.ayar(a), yapim = n => { w.iskele.visible = w.santiye.visible = true; w.iskeleKat.forEach((g, i) => g.visible = i < n); };
  const toz = (x, z, t0, n = 7, r = 6, y = 0) => { const a = t - t0; if (a < 0 || a > 1) return; for (let i = 0; i < n; i++) { const q = i / n * 6.28 + .4, s = (1 + a * 2.6) * (1 - a) * (1 + r * .24); if (s > .05) kart(esya('toz'), x + Math.cos(q) * r * (.5 + a * .8), y + .6 + a * 1.6, z + Math.abs(Math.sin(q)) * r * .5, s, s); } };
  const vur = (t0, g = 1) => { const a = t - t0; if (a >= 0 && a < .3) S.sars += g * (1 - a / .3) * (Math.floor(a * FPS + .01) % 2 ? -1 : 1); };
  const tam = { kat: 8, egim: 5.5, kavis: .3 };
  const C = [
    [0, 3.8, () => { ac('meydan'); isikAyarla(w, 'gunduz'); bulut(); const x = ara(t, 0, 1.9), y = ara(t, 2.2, 3.8), s = t > 2.62 ? Math.sin((t - 2.62) * 9) * Math.exp(-(t - 2.62) * 1.7) * 1.5 : 0; kule({ ...tam, salla: s }); vur(2.62, .5); toz(0, 9, 2.62, 10, 12);
      kam(mix3([14, 50, 30], [-6, 3.6, 78], x).map((q, i) => q + [1, .4, 6][i] * y), mix3([5, 47, 0], [2.5, 22, 0], x), kar(38, 50, x), kar(.12, -.03, x)); S.golge = 60;
      const y1 = t > 2.6 ? 'sok' : 'mutlu'; [[-8, 52, 0], [-4.6, 55, 1], [1.2, 53, 2], [4.4, 55, 3]].forEach(([a, z, i]) => kisi({ ...K.tur[i], yuz: y1, kol: t > 2.6 ? 'bas' : i % 2 ? 'dur' : 'onay', ...(i % 2 ? {} : { prop: t > 2.6 ? undefined : 'kamera' }) }, a, z, { h: 2.6, y: t > 2.6 && t < 2.9 ? Math.sin((t - 2.6) / .3 * 3.14) * .5 : 0 })); }],
    [3.8, 8.05, () => { ac('meydan'); isikAyarla(w, 'gunduz'); bulut(30); kule({ kat: kar(.35, 2, ara(t, 4, 8)), egim: 0, kavis: 0 }); yapim(t > 6 ? 2 : 1); const x = ara(t, 3.8, 8.6); kam(mix3([-12, 3.4, 47], [9, 5, 44], x), mix3([-1, 8, 0], [0, 8, 0], x), 46, .02); S.golge = 34;
      for (let i = 0; i < 5; i++) kisi({ ...(i % 2 ? K.isci : K.isci2), kol: 'tasi', prop: 'blok', adim: adim(t + i * .3), yuz: i % 2 ? 'duz' : 'dis' }, -13 + ((t * 2.6 + i * 5.2) % 26), 21 + i % 2 * 1.6, { h: 2.7 });
      kisi({ ...K.usta, yuz: 'gurur', kol: 'tasi', prop: 'plan' }, kar(-4.5, 3.2, x), 28.5, { h: 3 }); kisi({ ...K.isci, yuz: 'mutlu', kol: 'yukari' }, 0, 10.4, { y: t > 6 ? 10.9 : 0 }); if (t > 6) kisi({ ...K.isci2, kol: 'isaret' }, -5, 9.4, { y: 10.9 }); }],
    [8.05, 9.95, () => { ac('toprak'); isikAyarla(w, 'gunduz'); const x = ara(t, 8.05, 8.95), e = ara(t, 9.1, 9.95) * 1.2; kule({ kat: 2, egim: e, kavis: 0 }, w.kule2); w.temel.rotation.z = -e * Math.PI / 180; w.kil.a.value.set(0, 0, 1, t > 9.15 ? Math.sin(t * 24) * .3 * Math.exp(-(t - 9.15) * 2) : 0);
      kam(mix3([1000, 8, 52], [1000.6, -4, 50], x), mix3([1000, 7, 0], [1000, -4.5, 0], x), 50); S.golge = 40; kisi({ ...K.usta, yuz: t > 9.2 ? 'endise' : 'gurur', kol: 'bel' }, 1010.2, 9.2, { h: 4 }); kisi({ ...K.isci, yuz: t > 9.2 ? 'sok' : 'duz' }, 989.8, 9.2, { h: 3.8 }); }],
    [9.95, 12.28, () => { ac('meydan'); isikAyarla(w, 'gunduz'); bulut(-20); const e = ara(t, 11.3, 12.05); kule({ kat: 4, egim: .5 + e * 3.6, kavis: 0 }); yapim(0); w.iskele.visible = false; vur(12, .5); toz(8, 6, 11.9, 6, 5); const x = ara(t, 9.95, 12.3); kam(mix3([-3, 2.4, 47], [-1.2, 2.6, 43], x), mix3([1, 13, 0], [1, 11.5, 0], x), 50, e * -.03); S.golge = 34;
      const s = t > 11.4; kisi({ ...K.usta, yuz: s ? 'sok' : 'gurur', kol: s ? 'bas' : 'bel' }, -2.6, 28, { h: 3 }); kisi({ ...K.isci2, yuz: s ? 'sok' : 'mutlu', kol: s ? 'yukari' : 'dur' }, 1.9, 27.4, { h: 2.8, don: s ? -.08 : 0 }); }],
    [12.28, 15.78, () => { ac('meydan'); const h = t < 13.75 ? 0 : (t - 13.75) * 1.5, d = Math.floor(h) % 3, x = ara(h % 1, .5, 1), A = ['aksam', 'gece', 'gunduz']; t < 13.75 ? isikAyarla(w, 'aksam') : isikAyarla(w, A[d], A[(d + 1) % 3], x); bulut((t - 12) * 26 - 40); kule({ kat: 4, egim: 4.1, kavis: 0 }); w.santiye.visible = true;
      const y = ara(t, 12.2, 15.9); kam(mix3([-5, 2.5, 46], [5, 3.2, 50], y), mix3([0, 12, 0], [0, 12, 0], y), 50); S.golge = 36;
      if (t < 13.95) for (let i = 0; i < 9; i++) kisi({ ...K.asker, kol: 'tut', prop: 'mizrak', adim: adim(t * 1.2 + i % 2 * .5), yuz: 'kizgin' }, -21 + i * 2.5 + (t - 12.2) * 7.5, 29 + i % 2 * 1.5, { h: 2.9, y: Math.abs(Math.sin(t * 11 + i)) * .12 });
      else kisi({ ...K.isci, yuz: 'bikkin', kol: 'bel', sakal: t > 14.7 ? '#e6e2da' : undefined }, -.6, 30, { h: 2.9 }); }],
    [15.78, 19.12, () => { ac('meydan'); isikAyarla(w, 'gunduz'); bulut(60); kule({ kat: 4, egim: 4.1, kavis: 0 }); w.santiye.visible = true; const f = t > 17.5, x = ara(t, 17.35, 18); kam(mix3([-1.5, 2.2, 33], [.2, 2.2, 27.2], x), mix3([0, 5.2, 0], [.1, 2.05, 20], x), kar(48, 38, x), kar(0, .05, x)); S.golge = 34; if (t > 17.7) { S.coc = 11; S.odak = 6; }
      const g = kis((t - 15.8) / 1.6), z = kar(12, 21.4, g), a = t < 17.4 ? adim(t, 1.7) : -1; kisi({ ...K.yeni, yuz: f ? 'mutlu' : 'gurur', kol: f ? 'isaret' : 'bel', adim: a, prop: t > 18.2 ? 'mum' : undefined }, 0, z, { h: 3 }); kisi({ ...K.yeni2, yuz: f ? 'sok' : 'duz', adim: a, kol: 'dur' }, -2.5, z - 1.4, { h: 2.8 }); kisi({ ...K.isci, yuz: f ? 'mutlu' : 'duz', adim: a, kol: 'dur' }, 2.7, z - 1.6, { h: 2.7 }); }],
    [19.12, 21.45, () => { ac('meydan'); isikAyarla(w, 'gunduz'); bulut(10, 20); const u = ara(t, 19.9, 21); kule({ kat: 5 + ara(t, 20.9, 21.45), egim: 4.6, kavis: 0, uzun: u * 1.5 }); const x = ara(t, 19.1, 21.5); kam(mix3([13, 33, 23], [11, 36, 27], x), mix3([4, 32, 0], [2.6, 34, 0], x), 46, -.05); S.golge = 40;
      kisi({ ...K.yeni, yuz: 'mutlu', kol: 'yukari' }, 4.9, 5, { y: 35 + u * .8 + ara(t, 20.9, 21.45) * 6.1, h: 2.7 }); w.iskele.visible = false; kisi({ ...K.isci2, yuz: 'dis', kol: 'yukari' }, 7.7, 4.7, { y: 28.9, h: 2.6 }); }],
    [21.45, 24.65, () => { ac('meydan'); isikAyarla(w, 'gunduz'); bulut(-50); const e = ara(t, 21.45, 22.3); kule({ kat: 8, egim: 4.2 + e * 1.8, kavis: kar(0, .75, ara(t, 22.4, 23.3)), uzun: 1.2 }); vur(22.25, .5); toz(8, 6, 22.2, 8, 6); const x = ara(t, 21.4, 24.6); kam(mix3([1, 3.2, 84], [4, 3.4, 80], x), mix3([6, 23, 0], [8, 22, 0], x), 50); S.golge = 60;
      const m = ara(t, 23.25, 23.6); if (m > 0) kart(esya('muz'), 18.5, 30, 4, 17 * m, 30 * m, { ters: 0, yat: -.02 }); [[K.yeni, -3.4, 1], [K.yeni2, 0, 0], [K.isci, 3.2, 0]].forEach(([o, a, b]) => kisi({ ...o, yuz: t > 22.2 ? 'bikkin' : 'gurur', kol: t > 22.2 && b ? 'omuz' : 'dur' }, a + 2.6, 54, { h: 3.2 })); }],
    [24.65, 30, () => { ac('meydan'); isikAyarla(w, 'aksam'); bulut(20); w.varil.visible = true; const e = ara(t, 28.9, 29.7), b = t > 28.95; kule({ ...tam, egim: 5.2 + e * 1.1, salla: e * (1 - e) * 2 }); vur(29.65, .45); toz(8, 7, 29.6, 8, 6); const x = ara(t, 24.6, 27.4), y = ara(t, 28.3, 29.2); kam(mix3(mix3([-10, 2.6, 36], [2, 3, 33], x), [0, 3, 62], y), mix3(mix3([0, 9, 0], [3, 4.6, 0], x), [3, 21, 0], y), kar(48, 52, y)); S.golge = 58;
      kisi({ ...K.muh, yuz: b ? 'dis' : 'gurur', kol: b ? 'onay' : 'isaret' }, kar(2.1, .6, y), kar(21.6, 34, y), { h: 3 }); kisi({ ...K.muh2, yuz: b ? 'sok' : 'dis', kol: 'tut', prop: 'hortum' }, kar(5.2, 4.2, y), kar(18, 32, y), { h: 2.8, ters: 1, y: b ? 0 : Math.abs(Math.sin(t * 22)) * .08 }); kisi({ ...K.muh, kiyafet: '#6b4a5a', yuz: b ? 'sok' : 'duz', kol: 'tasi', prop: 'plan' }, kar(-1.2, -2.6, y), kar(19.6, 33, y), { h: 2.8 }); if (!b && t > 26) for (let i = 0; i < 4; i++) { const a = (t * 1.7 + i / 4) % 1; kart(esya('toz'), 3.5 - a * 2, .6 + a, 10.6, 1.2 * (1 - a), 1.2 * (1 - a)); } }],
    [30, 36.05, () => { ac('meydan'); isikAyarla(w, t < 32.4 ? 'aksam' : 'gunduz'); bulut(-10); const D4 = [33.0, 33.4, 33.8, 34.15]; let q = 0; for (const a of D4) { if (t >= a) q = Math.exp(-(t - a) * 1.6); vur(a, .9); toz(0, 24, a, 9, 14); } w.sars.a.value.set(Math.sin(t * 31) * 1.7 * q, Math.cos(t * 27) * .7 * q, 1.4, Math.sin(t * 40) * .2 * q); kule({ ...tam, salla: Math.sin((t - 33) * 3) * (t > 33 ? 1.8 * Math.exp(-(t - 33) * .7) : 0) });
      const x = ara(t, 30, 32.4), y = ara(t, 32.3, 33), z = ara(t, 34.5, 36); kam(mix3(mix3([-5, 2.4, 29.5], [-4.4, 2.4, 28.4], x), mix3([12, 7, 94], [7, 4, 86], z), y), mix3(mix3([-3.4, 3.2, 20], [-3.4, 3, 20], x), [1.5, 21, 0], y), kar(42, 48, y)); S.golge = kar(30, 70, y); if (y < .5) { S.coc = 9 * (1 - y); S.odak = 8.5; }
      if (t < 33) { kisi({ ...K.muh, yuz: t > 30.9 ? 'endise' : 'duz', kol: t > 30.9 ? 'isaret' : 'dur' }, -4.4, 21.4, { h: 3 }); kisi({ ...K.muh2, yuz: 'duz', kol: 'omuz' }, -2.5, 20, { h: 2.8 }); }
      const u = t > 34.7; for (let i = 0; i < 6; i++) kisi({ ...[K.isci, K.usta, K.yeni2, K.isci2, K.yeni, K.isci][i], yuz: u ? (i % 2 ? 'sok' : 'mutlu') : 'sok', kol: u ? 'dur' : 'bas', adim: u ? -1 : adim(t * 1.4 + i * .3) }, -4.6 + i * 2.7 + (u ? 0 : Math.sin(t * 5 + i * 2) * 1.3), 58 + i % 2 * 2, { h: 3, y: q * Math.abs(Math.sin(t * 20 + i)) * .5 }); }],
    [36.05, 38.95, () => { ac('gece'); isikAyarla(w, 'gece'); const x = ara(t, 36.95, 37.6); bina(w, (j, h) => Math.sin(t * [5.2, 3.3, 2.2][j]) * h * .045 * ara(t, 37.2, 38)); kam(mix3([1999.2, 2.4, 27], [2000, 6, 62], x), mix3([1999.4, 2.2, 20], [2000, 11, 0], x), kar(38, 46, x), kar(.04, 0, x)); S.golge = 40; if (x < .5) { S.coc = 13 * (1 - x); S.odak = 6; }
      kisi({ ...K.prof, yuz: t > 36.4 ? 'gurur' : 'duz', kol: 'isaret', prop: 'baston' }, kar(1999.3, 1994.6, x), kar(21, 37, x), { h: 3.1 }); }],
    [38.95, 41.6, () => { ac('gece'); isikAyarla(w, 'gece'); const f = 41.02, a = t - f, g = ara(t, 39.1, 41); bina(w, (j, h) => Math.sin(t * 9) * h * (j === 1 ? .02 + g * .13 : .02), a > 0 ? a : -1); vur(f + .12, 1.5); vur(39.6, .4); vur(40.1, .4); toz(2000, 5, f + .1, 12, 11); toz(2000, 6, f + .3, 9, 14); const x = ara(t, 38.9, 41); kam(mix3([2000, 6, 60], [1998.4, 3.4, 47], x), mix3([2000, 11, 0], [1999.6, 9, 0], x), kar(46, 50, x), Math.sin(t * 18) * .012); S.golge = 40;
      kisi({ ...K.prof, yuz: a > 0 ? 'sok' : 'endise', kol: a > 0 ? 'bas' : 'isaret', ...(a > 0 ? {} : { prop: 'baston' }) }, 1994.8, 25, { h: 3.2 }); }],
    [41.6, 47.05, () => { ac('mutfak'); isikAyarla(w, 'gunduz'); G.uGunes.value.set(-.5, .7, .75).normalize(); const d = ara(t, 41.75, 42.75), s = t > 43.3 ? ara(t, 43.3, 43.7) * (1 - ara(t, 46.6, 47)) : 0, sx = Math.sin(t * 34) * .28 * s; w.tabak.position.x = sx; w.muh.a.value.set(-Math.sin(t * 34 - .9) * .34 * s, 0, 1.2, Math.sin(t * 41) * .07 * s); w.kasik.position.y = kar(9, 1.4, d); w.kasik.rotation.z = Math.sin((t - 43.3) * 3.1) * .2 * s; w.kasik.position.x = 0;
      const x = ara(t, 44.4, 45), y = ara(t, 45.5, 46.2); kam(mix3(mix3([3000, 5.2, 17], [3000, 3.4, 10.5], x), [3000, 5.6, 15.5], y), mix3(mix3([3000, 3.7, 0], [3000, 1.9, 0], x), [3000, 4.2, 0], y), 44, kar(0, .04, x) - y * .04); S.golge = 14; S.coc = 7; S.odak = kar(kar(17, 10, x), 15.5, y);
      kisi({ ...K.prof, yuz: s > .3 ? 'mutlu' : 'gurur', kol: t < 42.8 ? 'yukari' : 'onay' }, 3000 - 3.3, -4.6, { h: 9, y: -2.4 }); }],
    [47.05, 50.2, () => { ac('toprak'); isikAyarla(w, 'gece', 'gunduz', .25); const s = 1 - ara(t, 49.7, 50.2) * .6, a = Math.sin((t - 47) * 2.6) * 1.7; kule({ ...tam, egim: 5 - a * .5, salla: a * .6 }, w.kule2); w.temel.rotation.z = -(5 - a * .5) * Math.PI / 180; w.kil.a.value.set(Math.sin(t * 36) * .28 * s, 0, 1, Math.sin(t * 33) * .8 * s); const x = ara(t, 47, 48.3); kam(mix3([1000, -6, 56], [1002, 13, 100], x), mix3([1000, -7, 0], [1002, 13, 0], x), 50, Math.sin(t * 30) * .006); S.golge = 62;
}],
    [50.2, 53.45, () => { ac('meydan'); isikAyarla(w, 'aksam'); bulut(0); kule(tam); const x = ara(t, 50.1, 53.6), a = kar(-.55, .32, x); kam([Math.sin(a) * 62, kar(2.2, 9, x), Math.cos(a) * 62], [2, kar(20, 27, x), 0], 52, .02); S.golge = 60; kisi({ ...K.isci, yuz: 'mutlu', kol: 'dur' }, -7, 30, { h: 3 }); }],
    [53.45, 58.72, () => { ac('meydan'); isikAyarla(w, 'gunduz'); bulut(40); kule({ kat: 8, egim: 0, kavis: 0 }); const x = ara(t, 53.3, 55.4), y = ara(t, 56.5, 57.3); kam(mix3(mix3([-5, 3, 88], [0, 3, 80], x), [.8, 2.2, 63.4], y), mix3(mix3([0, 23, 0], [0, 22, 0], x), [.7, 2.5, 56], y), kar(50, 40, y)); S.golge = 60; if (y > .5) { S.coc = 10 * (y - .5) * 2; S.odak = 7.4; }
      kisi({ ...K.satici, yuz: t > 56.6 ? 'endise' : 'bikkin', kol: t > 57.6 ? 'omuz' : 'dur', ...(t > 57.6 ? {} : { prop: 'kamera' }) }, .8, 56, { h: 2.9 }); }],
    [58.72, 61, () => { ac('meydan'); isikAyarla(w, 'gunduz'); bulut(40); kule(tam); S.parla = 1 - ara(t, 58.72, 58.95); const x = ara(t, 58.7, 60.6); kam(mix3([0, 3, 82], [.4, 3, 78], x), [2.4, 21, 0], 50); S.golge = 60;
      [[-5.6, 53, 0], [-3, 56, 1], [-.6, 53, 2], [5.2, 56, 3], [7.4, 53, 4]].forEach(([a, z, i]) => kisi({ ...K.tur[i], yuz: i % 2 ? 'dis' : 'mutlu', kol: 'itme' }, a, z, { h: 2.9, ters: a > 4, don: Math.sin(t * 6 + i) * .04 })); kisi({ ...K.satici, yuz: 'mutlu', kol: 'yukari' }, 2.4, 58, { h: 2.9, y: Math.abs(Math.sin(t * 9)) * .5 }); [59.1, 59.45, 59.8].forEach((a, i) => { const q = 1 - Math.abs(t - a) / .12; if (q > 0) kart(esya('yildiz'), -4 + i * 4.4, 3.4, 60, 4 * q, 4 * q, { isiksiz: 1 }); }); }],
  ];
  const c = C.find(([a, b]) => t >= a && t < b) || C.at(-1); c[2]();
  // hiçbir kare donuk kalmasın: çok yavaş yaklaşma
  const y = B.clone().sub(P), ilerle = (t - c[0]) * .0045; P.addScaledVector(y, ilerle); const u = P.distanceTo(B) * .0045 * S.sars; P.y += u; B.y += u; B.x += u * .6;
  k.position.copy(P); k.up.set(0, 1, 0); k.lookAt(B); k.rotateZ(rol); k.fov = S.fov; k.near = .3; k.far = 1000; k.updateProjectionMatrix(); k.updateMatrixWorld(); w.gok.position.copy(P);
  for (const a of w.kart) if (a.visible) { const yon = Math.atan2(P.x - a.position.x, P.z - a.position.z); a.rotation.set(0, yon, a.userData.don || a.userData.yat || 0, 'YXZ'); }
  S.cekim = C.indexOf(c); S.merkez = v3(B.x, Math.max(0, Math.min(B.y, 26)), B.z > 10 && S.golge < 32 ? 14 : B.z); return S;
}
function bina(w, f, kir = -1) { w.bina.forEach(({ x, k, b }, j) => b.forEach((g, i) => { const h = 1.9 + i * 3.8; g.position.set(x + f(j, h), h, 0); g.rotation.set(0, 0, 0);
  if (kir >= 0 && j === 1) { const r = rast(31 + i * 97), dx = (r() - .5) * 9, dz = r() * 5, y = Math.max(1.7 + i * .5, h - 16 * kir * kir * (1 - i * .06)), a = kis(1.4 * kir); g.position.set(x + dx * a, y, dz * a); g.rotation.set((r() - .5) * 1.1 * a, (r() - .5) * a, (r() - .5) * 1.5 * a); } })); }
export const CEKIM = [0, 3.8, 8.05, 9.95, 12.28, 15.78, 19.12, 21.45, 24.65, 30, 36.05, 38.95, 41.6, 47.05, 50.2, 53.45, 58.72];
