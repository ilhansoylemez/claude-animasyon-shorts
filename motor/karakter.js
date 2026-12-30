// karakter.js — iki boyutlu karakterler. Tek çizim fonksiyonu; kıyafet, yüz, duruş ve adım parametre.
import * as T from 'three';
const MUR = '#241726', onbellek = new Map();
export const DURUS = { dur: [[150, 700], [450, 700]], yukari: [[70, 330], [530, 330]], itme: [[455, 420], [545, 400]], isaret: [[150, 700], [520, 250]], tasi: [[190, 560], [410, 560]], omuz: [[80, 545], [520, 545]], bas: [[125, 240], [475, 240]], bel: [[185, 650], [415, 650]], onay: [[150, 700], [505, 470]], tut: [[150, 700], [470, 560]] };
export function karakter(o) {
  const k = JSON.stringify(o); if (onbellek.has(k)) return onbellek.get(k);
  const c = document.createElement('canvas'); c.width = 600; c.height = 1000; const g = c.getContext('2d'); g.lineCap = g.lineJoin = 'round';
  const { kiyafet = '#b5452f', ten = '#f1c9a0', sapka, sac = '#4b2f22', biyik, sakal, yuz = 'duz', kol = 'dur', adim = -1, prop, gozluk, onluk, kusak = '#e8c15a', etek } = o;
  const cizgi = (p, r, w) => { g.strokeStyle = r; g.lineWidth = w; g.stroke(p); };
  const dolu = (p, r, w = 13) => { g.fillStyle = r; g.fill(p); cizgi(p, MUR, w); };
  const El = (x, y, a, b) => { const p = new Path2D(); p.ellipse(x, y, a, b, 0, 0, 7); return p; };
  // bacak
  const f = adim < 0 ? 0 : adim / 8 * Math.PI * 2, s = adim < 0 ? 0 : 62;
  for (const [x, y] of [[255, 0], [345, Math.PI]]) { const dx = Math.sin(f + y) * s, up = adim < 0 ? 0 : Math.max(0, Math.cos(f + y)) * 46; const p = new Path2D(); p.moveTo(x, 720); p.quadraticCurveTo(x + dx * .3 + 14, 850 - up * .4, x + dx, 950 - up); cizgi(p, MUR, 24); dolu(El(x + dx + 16, 958 - up, 34, 17), '#5a3a2a', 9); }
  const [L, R] = DURUS[kol], kolCiz = (x, y, h, yon) => { const p = new Path2D(); p.moveTo(x, y); p.quadraticCurveTo((x + h[0]) / 2 + yon * 38, (y + h[1]) / 2 + 26, h[0], h[1]); cizgi(p, MUR, 25); dolu(El(h[0], h[1], 21, 21), ten, 9); };
  const onde = ['tasi', 'itme', 'bel', 'tut', 'onay'].includes(kol); if (!onde) { kolCiz(215, 500, L, -1); kolCiz(385, 500, R, 1); }
  // gövde
  const t = new Path2D(); const e = etek ? 40 : 0; t.moveTo(222, 470); t.quadraticCurveTo(180 - e, 600, 192 - e, 735); t.quadraticCurveTo(300, 770, 408 + e, 735); t.quadraticCurveTo(420 + e, 600, 378, 470); t.closePath(); dolu(t, kiyafet);
  g.save(); g.clip(t); g.fillStyle = 'rgba(36,20,60,.2)'; g.fillRect(345, 440, 130, 330); if (onluk) { g.fillStyle = onluk; g.fillRect(240, 540, 120, 230); } g.fillStyle = kusak; g.fillRect(140, 640, 320, 24); g.strokeStyle = MUR; g.lineWidth = 7; g.strokeRect(140, 640, 320, 24); g.restore(); cizgi(t, MUR, 13);
  if (onde) { kolCiz(215, 505, L, -1); kolCiz(385, 505, R, 1); }
  // kafa: alta doğru genişleyen armut biçimi (kendi tasarımımız) + yuvarlak burun
  const h = new Path2D(); h.moveTo(300, 118); h.bezierCurveTo(410, 118, 470, 230, 474, 330); h.bezierCurveTo(476, 440, 395, 488, 300, 488); h.bezierCurveTo(205, 488, 124, 440, 126, 330); h.bezierCurveTo(130, 230, 190, 118, 300, 118);
  if (o.kel) for (const x of [122, 478]) for (const [a, b, c] of [[0, 300, 40], [x < 300 ? -18 : 18, 345, 34], [x < 300 ? 8 : -8, 255, 30]]) dolu(El(x + a, b, c, c), o.kel, 9);
  if (!o.kel && !sapka && sac) dolu(El(300, 210, 182, 128), sac);
  dolu(h, ten, 15); g.save(); g.clip(h); g.fillStyle = 'rgba(90,40,90,.17)'; g.beginPath(); g.ellipse(210, 280, 215, 250, 0, 0, 7); g.rect(620, 0, -640, 620); g.fill('evenodd');
  if (sakal) { g.fillStyle = sakal; g.beginPath(); g.moveTo(110, 350); g.quadraticCurveTo(300, 420, 490, 350); g.lineTo(490, 520); g.lineTo(110, 520); g.fill(); g.strokeStyle = MUR; g.lineWidth = 8; g.stroke(); }
  if (!o.kel && !sapka && sac) { g.fillStyle = sac; g.beginPath(); g.moveTo(100, 235); g.quadraticCurveTo(250, 150, 330, 200); g.quadraticCurveTo(420, 190, 500, 250); g.lineTo(500, 90); g.lineTo(100, 90); g.fill(); g.strokeStyle = MUR; g.lineWidth = 9; g.stroke(); } g.restore(); cizgi(h, MUR, 15);
  // yüz
  const sok = yuz === 'sok', mut = yuz === 'mutlu', kirp = yuz === 'kirp';
  for (const x of [238, 362]) { if (mut || kirp) { const p = new Path2D(); p.arc(x, 318, 24, Math.PI * (mut ? 1 : 0) + .2, Math.PI * (mut ? 2 : 1) - .2); cizgi(p, MUR, 12); }
    else { dolu(El(x, 306, sok ? 36 : 29, sok ? 42 : 29), '#fff', 8); g.fillStyle = MUR; g.fill(El(x + (sok ? 0 : 5), 308, sok ? 10 : 14, sok ? 10 : 17)); if (yuz === 'bikkin') { g.fillStyle = ten; const p = new Path2D(); p.rect(x - 38, 264, 76, 38); g.fill(p); const q = new Path2D(); q.moveTo(x - 32, 303); q.lineTo(x + 32, 303); cizgi(q, MUR, 10); } }
    const kas = new Path2D(), d = x < 300 ? 1 : -1, a = { sok: [-16, -22], kizgin: [-14, 12], endise: [10, -14], mutlu: [-8, -10], bikkin: [2, 2], duz: [0, 0], gurur: [-10, 0], kirp: [0, 0] }[yuz] || [0, 0]; kas.moveTo(x - d * 34, 252 + a[0]); kas.lineTo(x + d * 28, 252 + a[1]); cizgi(kas, MUR, 13); }
  if (gozluk) for (const x of [238, 362]) cizgi(El(x, 308, 47, 44), '#3a2a2c', 9);
  dolu(El(303, 354, 27, 23), '#e59a77', 9);
  const a = new Path2D();
  if (sok) dolu(El(300, 428, 30, 36), '#6b2030', 9); else if (mut || yuz === 'gurur') { a.moveTo(240, 405); a.quadraticCurveTo(300, 480, 360, 405); if (mut) { a.closePath(); dolu(a, '#7a2433', 9); } else cizgi(a, MUR, 11); }
  else if (yuz === 'endise' || yuz === 'kizgin') { a.moveTo(250, 440); a.quadraticCurveTo(300, 402, 350, 440); cizgi(a, MUR, 11); } else if (yuz === 'dis') { a.roundRect(232, 398, 136, 48, 16); dolu(a, '#fff', 9); const d = new Path2D(); for (let i = 1; i < 5; i++) { d.moveTo(232 + i * 27, 398); d.lineTo(232 + i * 27, 446); } cizgi(d, MUR, 6); } else { a.moveTo(258, 424); a.lineTo(342, 424); cizgi(a, MUR, 11); }
  if (biyik) { const b = new Path2D(); b.moveTo(300, 378); b.quadraticCurveTo(225, 360, 195, 408); b.quadraticCurveTo(255, 415, 300, 396); b.quadraticCurveTo(345, 415, 405, 408); b.quadraticCurveTo(375, 360, 300, 378); dolu(b, biyik, 7); }
  // şapka
  const S = new Path2D();
  if (sapka === 'bere') { S.moveTo(112, 235); S.bezierCurveTo(60, 90, 350, 20, 500, 130); S.bezierCurveTo(530, 180, 500, 225, 482, 235); S.quadraticCurveTo(300, 175, 112, 235); dolu(S, o.sapkaRenk || '#8c2f3a'); }
  if (sapka === 'fotr') { S.moveTo(170, 205); S.lineTo(190, 75); S.quadraticCurveTo(300, 105, 410, 75); S.lineTo(430, 205); S.closePath(); dolu(S, o.sapkaRenk || '#5b4a42'); const p = new Path2D(); p.ellipse(300, 212, 235, 34, 0, 0, 7); dolu(p, o.sapkaRenk || '#5b4a42'); g.fillStyle = MUR; g.fillRect(180, 160, 240, 24); }
  if (sapka === 'migfer') { S.moveTo(108, 285); S.bezierCurveTo(100, 40, 500, 40, 492, 285); S.quadraticCurveTo(300, 215, 108, 285); dolu(S, '#9fb0bf'); const p = new Path2D(); p.moveTo(300, 75); p.bezierCurveTo(290, -30, 400, 0, 445, 60); p.bezierCurveTo(390, 45, 340, 50, 300, 75); dolu(p, '#c23b3b', 9); }
  if (sapka === 'kep') { S.moveTo(118, 235); S.bezierCurveTo(120, 70, 480, 70, 482, 235); S.closePath(); dolu(S, o.sapkaRenk || '#3a7fc4'); const p = new Path2D(); p.ellipse(420, 238, 120, 20, 0, 0, 7); dolu(p, o.sapkaRenk || '#3a7fc4'); }
  if (sapka === 'kukuleta') { S.moveTo(100, 400); S.bezierCurveTo(70, 60, 530, 60, 500, 400); S.bezierCurveTo(470, 170, 130, 170, 100, 400); dolu(S, o.sapkaRenk || '#4f7a4a'); }
  // eldeki eşya
  g.translate(R[0], R[1]); const P = new Path2D();
  if (prop === 'plan') { g.translate(300 - R[0], 560 - R[1]); P.rect(-130, -70, 260, 150); dolu(P, '#f2e3bd', 10); const q = new Path2D(); for (let i = 0; i < 5; i++) q.rect(-32, 52 - i * 24, 64, 20); cizgi(q, '#7a5a3a', 6); }
  if (prop === 'blok') { g.translate(300 - R[0], 545 - R[1]); P.rect(-120, -75, 240, 125); dolu(P, '#eee4d2', 12); }
  if (prop === 'mizrak') { P.moveTo(0, 330); P.lineTo(0, -330); cizgi(P, MUR, 26); cizgi(P, '#a8773f', 12); const q = new Path2D('M-28 -310L0 -410L28 -310Z'); dolu(q, '#cbd5dd', 9); }
  if (prop === 'mum') { P.rect(-18, -80, 36, 80); dolu(P, '#fff3d6', 9); const q = new Path2D('M0 -160Q34 -105 0 -84Q-34 -105 0 -160'); dolu(q, '#ffb52e', 8); }
  if (prop === 'kamera') { g.translate(-10, -10); P.roundRect(-62, -48, 124, 86, 12); dolu(P, '#3a3f4a', 10); dolu(El(0, -4, 30, 30), '#8fc3e8', 9); }
  if (prop === 'hortum') { P.moveTo(-10, 0); P.quadraticCurveTo(60, 60, 110, 200); cizgi(P, MUR, 42); cizgi(P, '#8a8f98', 24); }
  if (prop === 'baston') { P.moveTo(0, 0); P.lineTo(70, -170); cizgi(P, MUR, 20); cizgi(P, '#d6a55c', 8); }
  const x = new T.CanvasTexture(c); x.anisotropy = 8; onbellek.set(k, x); return x;
}
// küçük efekt kartları
export function esya(ad) {
  if (onbellek.has(ad)) return onbellek.get(ad); const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); g.lineJoin = g.lineCap = 'round'; g.strokeStyle = MUR; g.lineWidth = 14;
  if (ad === 'bulut') { g.fillStyle = '#ffffff'; for (const [x, y, r] of [[140, 300, 80], [235, 235, 105], [345, 265, 90], [410, 315, 62]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } g.fillRect(130, 290, 290, 88); g.fillStyle = '#d3e4f6'; g.beginPath(); g.ellipse(270, 372, 165, 24, 0, 0, 7); g.fill(); }
  if (ad === 'toz') { g.fillStyle = '#e8d9bd'; g.beginPath(); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283; g.moveTo(256 + Math.cos(a) * 105 + 88, 256 + Math.sin(a) * 105); g.arc(256 + Math.cos(a) * 105, 256 + Math.sin(a) * 105, 88, 0, 7); } g.stroke(); g.fill(); g.beginPath(); g.arc(256, 256, 120, 0, 7); g.fill(); }
  if (ad === 'muz') { const p = new Path2D('M190 40Q120 270 330 440Q400 480 440 455Q440 420 400 395Q270 280 262 60Q240 20 190 40Z'); g.fillStyle = '#ffd43b'; g.fill(p); g.stroke(p); g.fillStyle = '#6b4a22'; g.fillRect(196, 22, 56, 36); g.strokeRect(196, 22, 56, 36); g.lineWidth = 8; g.stroke(new Path2D('M225 80Q200 270 370 425')); }
  if (ad === 'yildiz') { g.fillStyle = '#fffbe0'; g.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, r = i % 2 ? 60 : 240; g.lineTo(256 + Math.cos(a) * r, 256 + Math.sin(a) * r); } g.fill(); }
  if (ad === 'golge') { g.fillStyle = '#2b2350'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); }
  const t = new T.CanvasTexture(c); onbellek.set(ad, t); return t;
}
