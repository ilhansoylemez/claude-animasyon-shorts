// kule.js — Pisa Kulesi, baştan sona parametreyle: kat sayısı, eğim, kavis, uzayan sütunlar.
import * as T from 'three';
import { malzeme, D } from './boya.js';
const Y = new T.Vector3(0, 1, 0);
export function kuleYap() {
  const kok = new T.Group(), M = {
    zemin: malzeme({ doku: D.korKemer(), tek: [4, 1] }), ic: malzeme({ doku: D.icDuvar(), tek: [5, 1] }), sutun: malzeme({ renk: '#f3ebdc' }),
    kemer: malzeme({ doku: D.kemer(), tek: [7.5, 1], cift: true }), silme: malzeme({ renk: '#e4d7c0' }), doseme: malzeme({ renk: '#d2c3aa' }), can: malzeme({ doku: D.can(), tek: [2, 1] }) };
  const katlar = [], ek = (g, geo, m, y) => { const a = new T.Mesh(geo, m); a.position.y = y; g.add(a); return a; };
  const kat = (h, kur) => { const g = new T.Group(); kur(g); g.userData.h = h; kok.add(g); katlar.push(g); };
  const sutunGeo = new T.CylinderGeometry(.2, .24, 1, 10);
  const sutunlar = (g, n, r, h, y) => { const s = new T.InstancedMesh(sutunGeo, M.sutun, n); s.frustumCulled = false; s.userData = { n, r, h, y }; g.add(s); g.userData.sutun = s; uzat(s, 0); };
  function uzat(s, d) { const { n, r, h, y } = s.userData, m = new T.Matrix4(), q = new T.Quaternion(); for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, H = h + d * (Math.sin(a) + 1) / 2; m.compose(new T.Vector3(Math.sin(a) * r, y + H / 2, Math.cos(a) * r), q, new T.Vector3(1, H, 1)); s.setMatrixAt(i, m); } s.instanceMatrix.needsUpdate = true; }
  kat(10.6, g => { ek(g, new T.CylinderGeometry(8.6, 9, .8, 64), M.silme, .4); ek(g, new T.CylinderGeometry(7.5, 7.6, 9.6, 64), M.zemin, 5.6); sutunlar(g, 16, 7.75, 6.3, .8); ek(g, new T.CylinderGeometry(8.3, 7.9, .7, 64), M.silme, 10.3); });
  for (let i = 0; i < 6; i++) kat(6.1, g => { ek(g, new T.CylinderGeometry(6.1, 6.1, 6, 48), M.ic, 3); sutunlar(g, 30, 7.6, 3.7, 0);
    g.userData.ust = [ek(g, new T.CylinderGeometry(7.66, 7.66, 1.5, 64, 1, true), M.kemer, 4.4), ek(g, new T.CylinderGeometry(8.15, 7.8, .55, 64), M.silme, 5.4), ek(g, new T.CylinderGeometry(7.8, 7.8, .45, 64), M.doseme, 5.85)]; });
  kat(8, g => { ek(g, new T.CylinderGeometry(5.5, 5.5, 7, 48), M.can, 3.5); ek(g, new T.CylinderGeometry(6, 5.6, .6, 48), M.silme, 7.2); });
  // egim: derece. kavis: 4. kattan sonra her katın geri döndüğü derece. kat: kesirli olabilir, son kat büyüyerek gelir.
  kok.userData.ayar = ({ kat = 8, egim = 4, kavis = .25, uzun = 0, salla = 0 }) => {
    const p = new T.Vector3(); let a = -egim;
    katlar.forEach((g, i) => {
      const o = Math.min(1, Math.max(0, kat - i)); g.visible = o > .01; g.scale.setScalar(1); g.scale.y = Math.max(.01, o);
      if (i > 3) a += kavis; const son = (a - salla * (i + 1) / 8) * Math.PI / 180; g.rotation.z = son; g.position.copy(p);
      if (i === 4 && g.userData.sutun) { uzat(g.userData.sutun, uzun); g.userData.ust.forEach((u, j) => { u.userData.y ??= u.position.y; u.position.y = u.userData.y + uzun / 2; u.rotation.z = Math.atan(uzun / 15.2); }); }
      p.add(new T.Vector3(-Math.sin(son), Math.cos(son), 0).multiplyScalar(g.userData.h * o + (i === 4 ? uzun / 2 : 0)));
      if (i === 4) a += Math.atan(uzun / 15.2) * 180 / Math.PI * .6;
    });
    kok.position.set(0, -Math.sin(egim * Math.PI / 180) * 4, 0); return p;
  };
  return kok;
}
