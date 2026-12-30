// boya.js — bütün dünyanın tek malzemesi: iki tonlu ışık, kendi gölge haritası, sis.
// Ayrıca dokuların hepsi burada Canvas2D ile, kodla boyanır. Hazır resim yok.
import * as T from 'three';
T.ColorManagement.enabled = false;
export const G = {
  uGunes: { value: new T.Vector3(.5, .7, .5) }, uIsik: { value: new T.Vector3(1.1, 1.05, .95) },
  uGolge: { value: new T.Vector3(.5, .55, .78) }, uSis: { value: new T.Vector3(.7, .82, .95) },
  uSisA: { value: new T.Vector2(60, 420) }, uMod: { value: 0 }, uGMat: { value: new T.Matrix4() }, uGTex: { value: null },
};
const V = `
uniform vec4 uEgri; uniform vec2 uEgriY; uniform mat4 uGMat;
out vec2 vU; out vec3 vN; out vec3 vW; out vec3 vR; out float vZ;
void main(){
 mat4 m=modelMatrix; vR=vec3(1.);
 #ifdef USE_INSTANCING
 m=modelMatrix*instanceMatrix;
 #endif
 #ifdef USE_INSTANCING_COLOR
 vR=instanceColor.rgb;
 #endif
 vec4 w=m*vec4(position,1.);
 float h=clamp((w.y-uEgriY.x)/uEgriY.y,0.,1.); w.xz+=uEgri.xy*pow(h,uEgri.z); // sallanma: üst kısım daha çok oynar
 w.x+=uEgri.w*sin(w.y*1.7+w.z)*h;
 vW=w.xyz; vU=uv; vN=normalize(mat3(m)*normal); vec4 v=viewMatrix*w; vZ=-v.z; gl_Position=projectionMatrix*v; }`;
const F = `precision highp float;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;
in vec2 vU; in vec3 vN; in vec3 vW; in vec3 vR; in float vZ;
uniform sampler2D uTex; uniform vec3 uRenk; uniform vec2 uTek; uniform float uKart,uIsiksiz,uSaydam;
uniform vec3 uGunes,uIsik,uGolge,uSis; uniform vec2 uSisA; uniform int uMod; uniform mat4 uGMat; uniform sampler2D uGTex;
float golge(vec3 p){ vec4 q=uGMat*vec4(p,1.); vec3 s=q.xyz/q.w*.5+.5; if(any(lessThan(s,vec3(0.)))||any(greaterThan(s,vec3(1.)))) return 1.;
 float a=0.; for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++) a+=step(s.z-.0012,texture(uGTex,s.xy+vec2(i,j)/4096.).r); return a/9.; }
void main(){
 vec4 t=texture(uTex,vU*uTek); if(t.a<.5) discard;
 if(uMod==1){ o0=vec4(gl_FragCoord.z,0.,0.,1.); o1=vec4(0.); return; }
 vec3 c=t.rgb*uRenk*vR; vec3 n=normalize(gl_FrontFacing?vN:-vN); float l;
 if(uKart>.5) l=.35+.65*golge(vW+uGunes*.9); else l=smoothstep(-.02,.07,dot(n,uGunes))*golge(vW+n*.09);
 vec3 a=mix(uGolge*(1.+.14*n.y),uIsik,l); c*=mix(a,vec3(1.),uIsiksiz);
 float s=smoothstep(uSisA.x,uSisA.y,vZ)*(1.-uIsiksiz*step(uSisA.y,vZ)); c=mix(c,uSis,s*.85);
 o0=vec4(c,1.); o1=vec4(n*.5+.5,1.-max(uKart,uIsiksiz)); }`;
const beyaz = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); beyaz.needsUpdate = true;
export function malzeme({ doku = beyaz, renk = '#ffffff', tek = [1, 1], kart = 0, isiksiz = 0, egri, cift = false } = {}) {
  const r = new T.Color(renk);
  return new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: V, fragmentShader: F, side: cift || kart ? T.DoubleSide : T.FrontSide,
    uniforms: { ...G, uTex: { value: doku }, uRenk: { value: new T.Vector3(r.r, r.g, r.b) }, uTek: { value: new T.Vector2(...tek) },
      uKart: { value: kart }, uIsiksiz: { value: isiksiz }, uSaydam: { value: 1 },
      uEgri: egri?.a || { value: new T.Vector4(0, 0, 1, 0) }, uEgriY: egri?.y || { value: new T.Vector2(0, 10) } } });
}
export const egri = (y0, h) => ({ a: { value: new T.Vector4(0, 0, 1, 0) }, y: { value: new T.Vector2(y0, h) } });

// ---- dokular ----
export function rast(s) { return () => (s = (s * 16807) % 2147483647) / 2147483647; }
export function doku(w, h, ciz, { tekrar = true } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); ciz(g, w, h, rast(w * 7 + h * 13 + 5));
  const t = new T.CanvasTexture(c); t.anisotropy = 8; t.wrapS = t.wrapT = tekrar ? T.RepeatWrapping : T.ClampToEdgeWrapping; return t;
}
const ton = (h, s, l) => `hsl(${h} ${s}% ${l}%)`;
function firca(g, w, h, r, n, renk, boy, kal) { for (let i = 0; i < n; i++) { g.strokeStyle = renk(r); g.lineWidth = kal * (.4 + r()); g.beginPath(); const x = r() * w, y = r() * h, d = boy * (.4 + r()); g.moveTo(x, y); g.quadraticCurveTo(x + d / 2, y + (r() - .5) * 8, x + d, y + (r() - .5) * 6); g.stroke(); } }
export const D = {
  mermer: () => doku(1024, 512, (g, w, h, r) => { g.fillStyle = '#efe7d6'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 8; y++) for (let x = 0; x < 12; x++) { const o = y % 2 * 42; g.fillStyle = ton(38 + r() * 12, 26 + r() * 14, y % 4 === 3 ? 62 + r() * 5 : 82 + r() * 9); g.fillRect(x * 86 + o - 43, y * 64, 83, 61); }
    g.globalAlpha = .16; firca(g, w, h, r, 260, () => r() > .5 ? '#8d7a68' : '#fff', 60, 4); }),
  cim: () => doku(1024, 1024, (g, w, h, r) => { g.fillStyle = '#6fae3c'; g.fillRect(0, 0, w, h); firca(g, w, h, r, 2600, () => ton(84 + r() * 22, 48 + r() * 16, 36 + r() * 18), 26, 6); }),
  tas: () => doku(1024, 1024, (g, w, h, r) => { g.fillStyle = '#7d6b60'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 12; y++) for (let x = 0; x < 9; x++) { g.fillStyle = ton(34 + r() * 10, 20 + r() * 12, 64 + r() * 13); g.beginPath(); g.roundRect(x * 114 + (y % 2) * 57 - 40, y * 85.4 + 3, 107, 78, 14); g.fill(); } }),
  kiremit: () => doku(512, 512, (g, w, h, r) => { g.fillStyle = '#7e2f22'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 9; y++) for (let x = -1; x < 9; x++) { g.fillStyle = ton(12 + r() * 9, 62, 46 + r() * 12); g.beginPath(); g.roundRect(x * 60 + (y % 2) * 30, y * 58 - 8, 55, 62, 22); g.fill(); } }),
  ahsap: () => doku(512, 512, (g, w, h, r) => { for (let i = 0; i < 5; i++) { g.fillStyle = ton(30 + r() * 5, 52, 47 + r() * 9); g.fillRect(0, i * 103, w, 98); } g.fillStyle = '#4a2a18'; for (let i = 0; i < 5; i++) g.fillRect(0, i * 103 + 98, w, 6); g.globalAlpha = .3; firca(g, w, h, r, 160, () => '#5b341c', 150, 3); }),
  cephe: (h0, s, l, kat = 3) => doku(512, 512, (g, w, h, r) => { g.fillStyle = ton(h0, s, l); g.fillRect(0, 0, w, h); g.globalAlpha = .13; firca(g, w, h, r, 200, () => r() > .5 ? '#fff' : '#5a3420', 70, 7); g.globalAlpha = 1;
    const a = h / kat; for (let y = 0; y < kat; y++) for (let x = 0; x < 3; x++) { const X = 45 + x * 158, Y = y * a + a * .2, H = a * .56; g.fillStyle = '#f3e6cc'; g.fillRect(X - 8, Y - 8, 116, H + 16);
      g.fillStyle = '#33465e'; g.fillRect(X + 22, Y, 56, H); g.fillStyle = '#3f7a5c'; g.fillRect(X, Y, 24, H); g.fillRect(X + 76, Y, 24, H); g.strokeStyle = '#2a1a20'; g.lineWidth = 5; g.strokeRect(X, Y, 100, H); g.strokeRect(X + 24, Y, 52, H); } }),
  // kör kemerli zemin kat
  korKemer: () => doku(2048, 1024, (g, w, h, r) => { g.fillStyle = '#ece2cf'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < 14; y++) { g.fillStyle = y % 2 ? '#e2d5bd' : '#f3ebdb'; g.fillRect(0, y * 74, w, 70); }
    for (let i = 0; i < 4; i++) { const x = i * 512 + 256; g.fillStyle = '#c9b69b'; g.beginPath(); g.moveTo(x - 180, h); g.lineTo(x - 180, 380); g.arc(x, 380, 180, Math.PI, 0); g.lineTo(x + 180, h); g.fill(); g.strokeStyle = '#3a2a2c'; g.lineWidth = 11; g.stroke();
      g.save(); g.translate(x, 400); g.rotate(Math.PI / 4); g.fillStyle = '#6f8191'; g.fillRect(-58, -58, 116, 116); g.strokeRect(-58, -58, 116, 116); g.fillStyle = '#e9dcc4'; g.fillRect(-28, -28, 56, 56); g.restore(); } }),
  icDuvar: () => doku(1024, 512, (g, w, h) => { g.fillStyle = '#cdbda6'; g.fillRect(0, 0, w, h); for (let y = 0; y < 6; y++) { g.fillStyle = y % 2 ? '#c4b299' : '#d6c8b1'; g.fillRect(0, y * 86, w, 82); } g.fillStyle = '#4b3b44'; for (let i = 0; i < 2; i++) { g.beginPath(); g.roundRect(i * 512 + 190, 150, 120, 380, [60, 60, 0, 0]); g.fill(); } }),
  // sütunların üstündeki kemer dizisi: alttaki yarım daireler saydam
  kemer: () => doku(1024, 256, (g, w, h) => { g.fillStyle = '#f0e7d6'; g.fillRect(0, 0, w, h); g.fillStyle = '#dccdb4'; g.fillRect(0, 0, w, 40);
    for (let i = 0; i < 4; i++) { const x = i * 256 + 128; g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.arc(x, h + 6, 104, Math.PI, 0); g.fill(); g.globalCompositeOperation = 'source-over'; g.strokeStyle = '#3a2a2c'; g.lineWidth = 9; g.beginPath(); g.arc(x, h + 6, 107, Math.PI, 0); g.stroke(); } }),
  can: () => doku(1536, 512, (g, w, h) => { g.fillStyle = '#efe6d5'; g.fillRect(0, 0, w, h); g.fillStyle = '#dccdb4'; g.fillRect(0, 60, w, 26); for (let i = 0; i < 3; i++) { const x = i * 512 + 256; g.fillStyle = '#3f3444'; g.strokeStyle = '#3a2a2c'; g.lineWidth = 12; g.beginPath(); g.moveTo(x - 125, h); g.lineTo(x - 125, 250); g.arc(x, 250, 125, Math.PI, 0); g.lineTo(x + 125, h); g.fill(); g.stroke(); g.fillStyle = '#c98f37'; g.beginPath(); g.moveTo(x - 70, 400); g.quadraticCurveTo(x - 45, 270, x, 262); g.quadraticCurveTo(x + 45, 270, x + 70, 400); g.fill(); g.stroke(); } }),
  katedral: () => doku(1024, 1024, (g, w, h) => { for (let y = 0; y < 26; y++) { g.fillStyle = y % 4 === 3 ? '#8d98a5' : y % 2 ? '#efe6d6' : '#e6dbc7'; g.fillRect(0, y * 40, w, 38); } for (let i = 0; i < 6; i++) for (const [Y, H] of [[120, 260], [560, 464]]) { const x = i * 171 + 85; g.fillStyle = '#5a5566'; g.strokeStyle = '#3a2a2c'; g.lineWidth = 8; g.beginPath(); g.moveTo(x - 38, Y + H); g.lineTo(x - 38, Y + 60); g.arc(x, Y + 60, 38, Math.PI, 0); g.lineTo(x + 38, Y + H); g.fill(); g.stroke(); } }),
  toprak: () => doku(1024, 1024, (g, w, h, r) => { const k = [[0, '#a9713d'], [170, '#c9a05c'], [400, '#7f93a6'], [760, '#5f7488']]; // çim altı, kum, yumuşak kil, derin kil
    for (const [y, c] of k) { g.fillStyle = c; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= w; x += 32) g.lineTo(x, y + (y ? Math.sin(x / w * Math.PI * 6 + y) * 18 : 0)); g.lineTo(w, h); g.lineTo(0, h); g.fill(); if (y) { g.strokeStyle = '#33272f'; g.lineWidth = 8; g.stroke(); } }
    g.globalAlpha = .25; firca(g, w, 390, r, 220, () => '#6b4222', 40, 7); g.translate(0, 410); firca(g, w, 600, r, 200, () => '#d5e2ea', 110, 6);
    g.globalAlpha = 1; for (let i = 0; i < 24; i++) { g.fillStyle = ton(210, 14, 62 + r() * 16); g.beginPath(); g.ellipse(r() * w, r() * 560, 14 + r() * 20, 10 + r() * 10, 0, 0, 7); g.fill(); } }),
  karo: () => doku(512, 512, (g, w, h, r) => { g.fillStyle = '#1f5470'; g.fillRect(0, 0, w, h); for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? ton(196, 52, 52 + r() * 5) : ton(192, 46, 60 + r() * 5); g.fillRect(x * 128 + 4, y * 128 + 4, 120, 120); } }),
};
