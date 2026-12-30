// motor.js — sahneyi kurar, istenen karenin resmini verir.
import * as T from 'three';
import { G } from './boya.js';
import { sonIslem } from './sonis.js';
import { dunyaKur, kare, SURE, FPS } from './hikaye.js';
const q = new URLSearchParams(location.search), W = +(q.get('w') || 1080), H = Math.round(W * 16 / 9), ALT = q.get('altyazi') !== '0', INK = q.get('ink') !== '0';
const gl = document.createElement('canvas'); const rd = new T.WebGLRenderer({ canvas: gl, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); rd.setSize(W, H, false); rd.outputColorSpace = T.LinearSRGBColorSpace; rd.shadowMap.enabled = false;
const sahne = new T.Scene(), kam = new T.PerspectiveCamera(42, W / H, .3, 1000), w = dunyaKur(sahne), si = sonIslem(rd, W, H);
const gh = new T.WebGLRenderTarget(4096, 4096, { type: T.FloatType, format: T.RedFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter }), gk = new T.OrthographicCamera(-1, 1, 1, -1, 1, 400);
const cik = document.querySelector('canvas'); cik.width = W; cik.height = H; const g = cik.getContext('2d');
let grup = []; const SAYI = [['bin yüz yetmiş üç', '1173'], ['bin dokuz yüz otuz dörtte', "1934'te"], ['bin iki yüz seksenden', "1280'den"]];
async function yazi() { const k = await (await fetch('/ses/zaman.json')).json(); let i = 0; while (i < k.length) { const s = SAYI.find(([m]) => m.split(' ').every((x, j) => k[i + j]?.k.toLocaleLowerCase('tr') === x)); if (s) { const n = s[0].split(' ').length; grup.push({ y: s[1], a: k[i].a, b: k[i + n - 1].b }); i += n; continue; } const o = grup.at(-1), x = k[i]; if (o && !o.dolu && !/\d/.test(o.y) && (o.y + x.k).length < 11 && x.a - o.b < .12 && x.k[0] === x.k[0].toLocaleLowerCase('tr')) { o.y += ' ' + x.k; o.b = x.b; o.dolu = 1; } else grup.push({ y: x.k, a: x.a, b: x.b }); i++; } grup.forEach((x, j) => { const n = grup[j + 1]; x.s = n && n.a - x.b < .5 ? n.a : x.b + .15; }); }
export function ciz(n) {
  const t = n / FPS, S = kare(w, kam, t); const y = G.uGunes.value, r = S.golge;
  gk.left = gk.bottom = -r; gk.right = gk.top = r; gk.position.copy(S.merkez).addScaledVector(y, 190); gk.up.set(0, 1, 0); gk.lookAt(S.merkez); gk.updateProjectionMatrix(); gk.updateMatrixWorld();
  G.uGMat.value.multiplyMatrices(gk.projectionMatrix, gk.matrixWorldInverse); G.uGTex.value = null; G.uMod.value = 1; rd.setRenderTarget(gh); rd.setClearColor(0xffffff, 1); rd.clear(); rd.render(sahne, gk); G.uMod.value = 0; G.uGTex.value = gh.texture; rd.setClearColor(0, 1);
  const u = si.son.uniforms; u.odak.value = S.odak; u.coc.value = S.coc * W / 1080; u.parla.value = S.parla; u.koyu.value = S.koyu; si.ciz(sahne, kam, INK);
  g.drawImage(gl, 0, 0); if (ALT) { const x = grup.find(x => t >= x.a - .03 && t < x.s); if (x) { const b = W * .068 * (1 + .12 * Math.max(0, 1 - (t - x.a) / .1)); g.font = `900 ${b}px "Arial Black", Arial`; g.textAlign = 'center'; g.lineJoin = 'round'; g.lineWidth = b * .26; g.strokeStyle = '#1a1020'; g.strokeText(x.y, W / 2, H * .765); g.fillStyle = '#fff'; g.fillText(x.y, W / 2, H * .765); } }
  return S;
}
window.al = n => { const S = ciz(n); const e = rd.getContext().getError(); return { r: cik.toDataURL('image/jpeg', .95), c: S.cekim, e }; };
await yazi(); await document.fonts.ready; window.toplam = Math.round(SURE * FPS); window.hazir = true;
if (!q.has('sessiz')) { const o = performance.now(); (function d() { ciz(Math.floor((performance.now() - o) / 1000 * FPS) % window.toplam); requestAnimationFrame(d); })(); }
