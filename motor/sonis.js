// sonis.js — son işlem: mürekkep çizgisi AYRI geçişte, bulanıklıktan ÖNCE. Aynı geçişte olursa bulanıklık çizgiyi siler.
import * as T from 'three';
const v = `out vec2 u; void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
export function sonIslem(rd, W, H, SS = 1.5) {
  const w = Math.round(W * SS), h = Math.round(H * SS);
  const A = new T.WebGLRenderTarget(w, h, { count: 2, samples: 4, type: T.HalfFloatType, depthTexture: new T.DepthTexture(w, h, T.UnsignedIntType) });
  const B = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType });
  const kam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), q = new T.Mesh(new T.PlaneGeometry(2, 2)), s = new T.Scene(); s.add(q); q.frustumCulled = false;
  const mk = (f, u) => new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: v, fragmentShader: `precision highp float; in vec2 u; out vec4 o; uniform sampler2D c,n,d; uniform vec2 px; uniform float ya,uz; float Z(vec2 p){ float z=textureLod(d,p,0.).r*2.-1.; return 2.*ya*uz/(uz+ya-z*(uz-ya)); }` + f, uniforms: { c: { value: null }, n: { value: null }, d: { value: null }, px: { value: new T.Vector2(1 / w, 1 / h) }, ya: { value: .1 }, uz: { value: 1000 }, ...u }, depthTest: false, depthWrite: false });
  const ink = mk(`uniform float kal; uniform vec3 sis; void main(){ vec3 r=texture(c,u).rgb; vec4 N=texture(n,u); float z=Z(u);
    float k=kal*mix(1.25,.7,smoothstep(8.,110.,z)); vec2 a=vec2(px.x*k,0.),b=vec2(0.,px.y*k); vec4 L=texture(n,u-a),R=texture(n,u+a),U=texture(n,u+b),D=texture(n,u-b);
    float i=1./z, e=max(abs(1./Z(u-a)+1./Z(u+a)-2.*i),abs(1./Z(u-b)+1./Z(u+b)-2.*i))/i;
    float kn=max(length(L.xyz-R.xyz),length(U.xyz-D.xyz)); float m=max(smoothstep(.03,.07,e),smoothstep(.32,.55,kn)*.9);
    float dunya=min(N.a,min(min(L.a,R.a),min(U.a,D.a))); float gok=max(max(L.a,R.a),max(max(U.a,D.a),N.a)); dunya=max(dunya,step(400.,max(z,max(Z(u-a),Z(u+a))))*gok);
    m*=smoothstep(.6,.95,dunya)*(1.-.75*smoothstep(90.,300.,z)); o=vec4(mix(r,vec3(.09,.05,.1),m),1.); }`, { kal: { value: 2.1 }, sis: { value: new T.Vector3() } });
  const son = mk(`uniform float odak,coc,doy,kon,vin,parla,koyu; uniform vec3 cila; uniform vec2 pf;
    float C(float z){ return clamp(coc*abs(1.-odak/z),0.,coc); }
    void main(){ float z=Z(u),k=C(z); vec3 t=vec3(0.); float w=0.;
     if(coc<.3){ for(int i=0;i<4;i++) t+=texture(c,u+(vec2(i&1,i>>1)-.5)*pf*.5).rgb; w=4.; }
     else for(int i=0;i<48;i++){ float r=sqrt((float(i)+.5)/48.),a=float(i)*2.39996; vec2 q=u+vec2(cos(a),sin(a))*r*max(coc,.6)*pf; float zz=Z(q),kk=C(zz); float R=r*coc; float s=smoothstep(R-1.5,R+.5,zz<z-.5?kk:min(kk,k)+.01); if(i==0) s=1.; vec3 x=textureLod(c,q,0.).rgb; s*=1.+2.*step(1.02,max(x.r,x.g)); t+=x*s; w+=s; }
     t/=w; float y=dot(t,vec3(.2126,.7152,.0722)); t=mix(vec3(y),t,doy); t=(t-.5)*kon+.5; t=max(t,0.); t=t*(1.-.055)+vec3(.05,.045,.075)*(1.-t); t*=cila; vec2 e=u-.5; t*=1.-vin*dot(e,e)*1.5; t=mix(t,vec3(1.),parla); t*=1.-koyu; o=vec4(t,1.); }`,
    { odak: { value: 20 }, coc: { value: 0 }, doy: { value: 1.18 }, kon: { value: 1.08 }, vin: { value: .32 }, parla: { value: 0 }, koyu: { value: 0 }, cila: { value: new T.Vector3(1, 1, 1) }, pf: { value: new T.Vector2(1 / W, 1 / H) } });
  return { ink, son, ciz(sahne, k, inkAcik = true) {
    for (const m of [ink, son]) { m.uniforms.ya.value = k.near; m.uniforms.uz.value = k.far; m.uniforms.d.value = A.depthTexture; m.uniforms.n.value = A.textures[1]; }
    rd.setRenderTarget(A); rd.clear(); rd.render(sahne, k); ink.uniforms.c.value = A.textures[0]; son.uniforms.c.value = inkAcik ? B.texture : A.textures[0];
    if (inkAcik) { q.material = ink; rd.setRenderTarget(B); rd.render(s, kam); } q.material = son; rd.setRenderTarget(null); rd.render(s, kam); } };
}
