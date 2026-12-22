// The renderer behind the "cyberlag" of the logo and Purchase (specs/09-cyberlag.md). A flat shape (letters, a brake rotor)
// becomes a distance field, the distance field becomes a solid body that is ray-marched with real perspective, and a second
// pass cuts the picture into bands: polished metal, brake heat, contour lines, characters, solid bar. No library.

/** A flat shape. `w`/`h` in CSS px; `field` = signed distance in px (negative inside) on a grid of `scale` samples per px, with `PAD` px around it. */
export type Shape = { w: number; h: number; field: Float32Array; tw: number; th: number; depth: number; bevel: number; groove: number; tex?: WebGLTexture };
export type Pose = { shape: Shape; x: number; y: number; scale: number; yaw: number; pitch: number; roll: number; grow: number; /** share of its full depth: 0 = flat like the print on the page */ thick: number };
export enum Pass { Ink, Metal, Heat, Lines, Type, Bar }
/** A horizontal band, in px from the middle of the word. `late` shows the picture from a moment ago. */
export type Band = { y0: number; y1: number; pass: Pass; late: boolean };
export type Look = { now: Pose; late: Pose; bands: Band[]; base: Pass; ink: number; tear: number; split: number; seed: number; box: [number, number, number, number]; glow: number };
export type Rgb = [number, number, number];
export type Palette = { ink: Rgb; on: Rgb; heat: Rgb; ember: Rgb; red: Rgb; ice: Rgb };
export const PAD = 6, EYE = 460, BANDS = 5;

// ───────── distance field (Felzenszwalb & Huttenlocher, with the anti-aliased edge kept) ─────────
export function shape(w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, o: { scale: number; depth: number; bevel: number; groove?: number }): Shape {
  const tw = Math.ceil((w + PAD * 2) * o.scale), th = Math.ceil((h + PAD * 2) * o.scale), cv = document.createElement('canvas');
  cv.width = tw; cv.height = th;
  const c = cv.getContext('2d', { willReadFrequently: true })!;
  c.scale(o.scale, o.scale); c.translate(PAD, PAD); c.fillStyle = c.strokeStyle = '#000';
  draw(c);
  const px = c.getImageData(0, 0, tw, th).data, n = tw * th, INF = 1e12, out = new Float64Array(n).fill(INF), inn = new Float64Array(n);
  for (let i = 0; i < n; i++) {
    const a = px[i * 4 + 3] / 255;
    if (a >= 1) { out[i] = 0; inn[i] = INF; } else if (a > 0) { const d = 0.5 - a; out[i] = d > 0 ? d * d : 0; inn[i] = d < 0 ? d * d : 0; }
  }
  const m = Math.max(tw, th), f = new Float64Array(m), v = new Uint16Array(m), z = new Float64Array(m + 1);
  const line = (g: Float64Array, at: number, step: number, len: number) => {
    v[0] = 0; z[0] = -INF; z[1] = INF; f[0] = g[at];
    for (let q = 1, k = 0, s = 0; q < len; q++) {
      f[q] = g[at + q * step];
      do { const r = v[k]; s = (f[q] - f[r] + q * q - r * r) / (q - r) / 2; } while (s <= z[k] && --k > -1);
      k++; v[k] = q; z[k] = s; z[k + 1] = INF;
    }
    for (let q = 0, k = 0; q < len; q++) { while (z[k + 1] < q) k++; const r = v[k]; g[at + q * step] = f[r] + (q - r) * (q - r); }
  };
  for (const g of [out, inn]) { for (let x = 0; x < tw; x++) line(g, x, tw, th); for (let y = 0; y < th; y++) line(g, y * tw, 1, tw); }
  const field = new Float32Array(n);
  for (let i = 0; i < n; i++) field[i] = (Math.sqrt(out[i]) - Math.sqrt(inn[i])) / o.scale;
  return { w, h, field, tw, th, depth: o.depth, bevel: o.bevel, groove: o.groove ?? 0 };
}

// ───────── the camera, also used by the tracking marks ─────────
/** Object → view, column by column. The front face lies on the screen plane, so a word at rest is exactly where the page has it. */
export function turn(p: Pose): number[] {
  const cy = Math.cos(p.yaw), sy = Math.sin(p.yaw), cx = Math.cos(p.pitch), sx = Math.sin(p.pitch), cz = Math.cos(p.roll), sz = Math.sin(p.roll);
  // pitch · yaw · roll
  return [cy * cz, cx * sz + sx * sy * cz, sx * sz - cx * sy * cz, -cy * sz, cx * cz - sx * sy * sz, sx * cz + cx * sy * sz, sy, -sx * cy, cx * cy];
}
export function project(p: Pose, x: number, y: number): [number, number] {
  const m = turn(p), d = p.shape.depth * p.thick, s = p.scale, z = d / 2;
  const X = (m[0] * x + m[3] * y + m[6] * z) * s, Y = (m[1] * x + m[4] * y + m[7] * z) * s, Z = (m[2] * x + m[5] * y + m[8] * z) * s - z * s, k = EYE / (EYE - Z);
  return [p.x + X * k, p.y + Y * k];
}

const VERT = `#version 300 es
in vec2 a; uniform vec4 rect; uniform vec2 res; void main(){ vec2 p=mix(rect.xy,rect.zw,a)/res; gl_Position=vec4(p.x*2.-1.,1.-p.y*2.,0.,1.); }`;

// Pass 1: the solid. Writes normal.xy, distance to the edge of the face, coverage.
const SOLID = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D field; uniform vec2 res,size,tex,at; uniform mat3 turn; uniform float px,scale,depth,bevel,groove,grow;
out vec4 o;
float flat2(vec2 p){ vec2 h=tex*.5-.02, q=clamp(p,-h,h); return texture(field,q/tex+.5).r+length(p-q); }
float body(vec3 p){
  float d=flat2(p.xy)-grow, z=abs(p.z)-depth*.5;
  vec2 q=vec2(d,z)+bevel; float s=min(max(q.x,q.y),0.)+length(max(q,0.))-bevel;
  if(groove>0.) s=max(s,-max(abs(p.z)-groove,-4.5-d));      // the vent between the two halves of a rotor
  return s;
}
void main(){
  vec2 p=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)*px-at;
  vec3 eye=vec3(0.,0.,${EYE.toFixed(1)}), ray=normalize(vec3(p,0.)-eye), pivot=vec3(0.,0.,-depth*.5*scale);
  mat3 back=transpose(turn); vec3 a=back*(eye-pivot)/scale, r=back*ray; float pix=px/scale;
  vec3 half_=vec3(size*.5+max(grow,0.)+pix*2.,depth*.5+pix*2.), inv=1./(r+vec3(equal(r,vec3(0.)))*1e-6), t0=(-half_-a)*inv, t1=(half_-a)*inv, lo=min(t0,t1), hi=max(t0,t1);
  float t=max(max(lo.x,lo.y),lo.z), end=min(min(hi.x,hi.y),hi.z);
  o=vec4(0.); if(t>end) return;
  float near=1e3, tn=t, cover=0.;
  for(int i=0;i<56;i++){ float d=body(a+r*t)+pix*.5; if(d<near){near=d;tn=t;} if(d<pix*.06){cover=1.;tn=t;break;} t+=max(d*.86,pix*.05); if(t>end) break; }
  if(cover<1.) cover=clamp(1.-near/pix,0.,1.);
  if(cover<=.004) return;
  vec3 q=a+r*tn; float e=max(pix,.28); vec2 k=vec2(1.,-1.);
  vec3 n=normalize(k.xyy*body(q+k.xyy*e)+k.yyx*body(q+k.yyx*e)+k.yxy*body(q+k.yxy*e)+k.xxx*body(q+k.xxx*e)+1e-6);
  o=vec4((turn*n).xy*.5+.5,clamp(-flat2(q.xy)*scale/6.,0.,1.),cover);
}`;

// Pass 2: the picture. Bands, tears, split edges, glow.
const LOOK = `#version 300 es
precision highp float; precision highp sampler2D;
uniform sampler2D now,late,type; uniform vec2 res,at; uniform vec4 box; uniform float px,ink,tear,split,seed,glow,sweep;
uniform vec4 band[${BANDS}]; uniform int bands,base; uniform vec3 cInk,cOn,cHeat,cEmber,cRed,cIce;
out vec4 o;
float h1(float n){ return fract(sin(n*127.1+seed*3.17)*43758.5453); }
float h2(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7))+seed*1.7)*43758.5453); }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
vec4 g(vec2 p,bool old){ ivec2 q=ivec2(floor(vec2(p.x,res.y*px-p.y)/px)); if(q.x<0||q.y<0||q.x>=int(res.x)||q.y>=int(res.y)) return vec4(0.); return old?texelFetch(late,q,0):texelFetch(now,q,0); }
// a photo studio: dark room, a window of light above, a strip on each side, a lit floor
float studio(vec3 r){
  float v=mix(.05,.2,smoothstep(-.2,.9,-r.y));
  v+=mix(.42,.95,smoothstep(.16,.62,-r.y))*smoothstep(.12,.26,-r.y)*smoothstep(.76,.6,-r.y)*smoothstep(.95,.5,abs(r.x+.12));
  v+=.85*smoothstep(.09,.0,abs(abs(r.x)-.84)-.05);
  v+=.42*smoothstep(.02,.5,r.y)*smoothstep(1.,.6,r.y);
  v+=.6*smoothstep(.13,.0,abs(r.x*.8+r.y*.6+.02+sweep));
  return v;
}
float shine(vec4 s,vec2 p){ vec3 n=vec3(s.xy*2.-1.,0.); n.z=sqrt(max(0.,1.-dot(n.xy,n.xy))); vec3 r=reflect(vec3((p-at)/${(EYE * 0.55).toFixed(1)},-1.),n); r=normalize(r); return studio(r)+pow(1.-n.z,3.)*.35; }
// the light is averaged with the neighbours, so bevels and holes stay smooth; the darker the closer to an edge, like contact shade
float metal(vec4 s,vec2 p,bool old){
  float v=shine(s,p)*2.,w=2.;
  for(int i=0;i<4;i++){ vec2 q=p+px*vec2(i<2?float(i)*2.-1.:0.,i<2?0.:float(i)*2.-5.); vec4 m=g(q,old); float k=step(.5,m.a); v+=shine(m,q)*k; w+=k; }
  v=min(v/w,1.); return mix(v,1.,.3*dot(cInk,vec3(.33))*(1.-v))*mix(.62,1.,smoothstep(0.,.5,s.b));      // brighter where the page is dark
}
vec3 hot(float x){ x=clamp(x,0.,1.); vec3 c=mix(vec3(.05,.008,.02),cRed*.62,smoothstep(0.,.32,x)); c=mix(c,cHeat,smoothstep(.28,.56,x)); c=mix(c,cEmber,smoothstep(.54,.8,x)); return mix(c,vec3(1.,.97,.88),smoothstep(.8,1.,x)); }
vec4 look(int pass,vec2 p,bool old){                       // premultiplied
  vec4 s=g(p,old);
  if(pass==0) return vec4(cInk,1.)*s.a;
  if(pass==1) return vec4(vec3(pow(clamp(metal(s,p,old),0.,1.),.9))*vec3(.985,.995,1.),1.)*s.a;
  if(pass==2){ float x=metal(s,p,old)*.4+noise(p*.09+seed)*.42+(1.-s.b)*.16; return vec4(hot(x),1.)*s.a; }
  if(pass==3){
    float l=0.; vec4 a=g(p+vec2(px*1.5,0.),old),b=g(p+vec2(0.,px*1.5),old),c=g(p-vec2(px*1.5,0.),old),d=g(p-vec2(0.,px*1.5),old);
    l=smoothstep(.25,.7,length(vec2(a.a-c.a,b.a-d.a))+1.1*(length(a.xy-c.xy)+length(b.xy-d.xy)));
    float scan=step(fract(p.y/3.),.34)*.3*s.a; return vec4(cInk,1.)*max(l,scan);
  }
  if(pass==4){
    vec2 cell=vec2(4.5,6.), i=floor(p/cell); vec4 m=g((i+.5)*cell,old); if(m.a<.4) return vec4(0.);
    float n=h2(i+floor(seed)), v=clamp(shine(m,p),0.,1.); vec2 f=fract(p/cell); float k=floor(mix(n,v,.35)*15.99);
    float t=texture(type,vec2((k+f.x)/16.,f.y)).a; return vec4(cInk,1.)*t*mix(.5,1.,v);
  }
  if(p.x<box.x||p.x>box.z) return vec4(0.);
  return vec4(mix(cInk,cOn,s.a),1.);
}
void main(){
  vec2 p=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)*px; float y=p.y-at.y;
  int pass=base; bool old=false; if(p.y<ink) pass=0;
  for(int i=0;i<bands;i++) if(y>=band[i].x&&y<band[i].y){ pass=int(band[i].z); old=band[i].w>.5; }
  // tears: rows of different height slide sideways, a few of them in short blocks
  float row=floor(p.y/2.), big=floor(p.y/7.), r=h1(big), dx=0.;
  if(r<tear) dx+=(h1(big+31.)-.5)*(h1(big+57.)<.25?46.:16.)*tear;
  if(h1(row+91.)<tear*.35) dx+=(h1(row+13.)-.5)*22.*tear;
  float block=h2(vec2(floor(p.x/11.),big)); if(block<tear*.16) old=!old;
  p.x-=floor(dx/px+.5)*px;
  vec4 c=look(pass,p,old);
  float e=split*(.35+h1(big+7.)); 
  if(e>px*.5&&pass!=5){ float l=g(p+vec2(e,0.),old).a, m=g(p-vec2(e,0.),old).a; c+=vec4(cRed,1.)*l*.9*(1.-c.a); c+=vec4(cIce,1.)*m*.9*(1.-c.a); }
  if(glow>0.&&(pass==1||pass==2)){ float b=0.; for(int i=0;i<14;i++){ float a=float(i)*2.4,d=sqrt(float(i)+.5)*1.9; b+=g(p+vec2(cos(a),sin(a))*d,old).a; } b=b/14.; vec3 t=pass==2?cHeat:vec3(1.); c+=vec4(t,pass==2?.9:.5)*b*b*glow*(1.-c.a); }
  o=clamp(c,0.,1.);
}`;

const MONO = 'ui-monospace, "SF Mono", Menlo, Consolas, monospace', CHARS = '.:-+*/FSE05173X#8';

export type Renderer = { canvas: HTMLCanvasElement; draw(w: number, h: number, dpr: number, looks: Look[], colors: Palette, paint: (x: number, y: number, w: number, h: number) => void): void };
export function renderer(): Renderer | undefined {
  const canvas = document.createElement('canvas'), gl = canvas.getContext('webgl2', { alpha: true, antialias: false, depth: false, stencil: false, premultipliedAlpha: true, preserveDrawingBuffer: true, powerPreference: 'low-power' });
  if (!gl) return undefined;
  const program = (frag: string) => {
    const p = gl.createProgram()!;
    for (const [kind, src] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, frag]] as const) { const s = gl.createShader(kind)!; gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(p, s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(s) ?? 'shader'); }
    gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p);
    const at = new Map<string, WebGLUniformLocation | null>();
    return { p, u: (n: string) => { if (!at.has(n)) at.set(n, gl.getUniformLocation(p, n)); return at.get(n)!; } };
  };
  const solid = program(SOLID), look = program(LOOK);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const texture = (filter: number) => { const t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, filter); for (const k of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, k, gl.CLAMP_TO_EDGE); return t; };
  gl.activeTexture(gl.TEXTURE0); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
  const buffers = [0, 1].map(() => ({ t: texture(gl.NEAREST), f: gl.createFramebuffer()! }));
  // sixteen characters, thin to dense
  const sheet = document.createElement('canvas'); sheet.width = 16 * 18; sheet.height = 24;
  const c = sheet.getContext('2d')!; c.font = `700 21px ${MONO}`; c.textAlign = 'center'; c.textBaseline = 'middle'; [...CHARS].slice(0, 16).forEach((ch, i) => c.fillText(ch, i * 18 + 9, 13));
  const type = texture(gl.LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, sheet);
  let bw = 0, bh = 0;

  return {
    canvas,
    draw(w, h, dpr, looks, colors, paint) {
      if (gl.isContextLost()) return;
      const W = Math.round(w * dpr), H = Math.round(h * dpr), px = 1 / dpr;
      if (W > bw || H > bh) {
        bw = canvas.width = Math.max(W, bw); bh = canvas.height = Math.max(H, bh);
        for (const b of buffers) { gl.bindTexture(gl.TEXTURE_2D, b.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, bw, bh, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); gl.bindFramebuffer(gl.FRAMEBUFFER, b.f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, b.t, 0); }
      }
      gl.viewport(0, 0, bw, bh);
      for (const l of looks) {
        // only the part of the canvas this word can reach
        const reach = (p: Pose) => { const s = p.scale * 1.25, a = Math.hypot(p.shape.w, p.shape.depth) / 2 * s, b = (p.roll || p.shape.w < p.shape.h * 1.2 ? Math.hypot(p.shape.h, p.shape.depth) : Math.hypot(p.shape.h, p.shape.depth + 14)) / 2 * s; return [p.x - a - 4, p.y - b - 4, p.x + a + 4, p.y + b + 4]; };
        const a = reach(l.now), b = reach(l.late), hold = (v: number, m: number) => Math.max(0, Math.min(m, Math.round(v * dpr)));
        const rect = [hold(Math.min(a[0], b[0], l.box[0]) - 30, W), hold(Math.min(a[1], b[1]) - 8, H), hold(Math.max(a[2], b[2], l.box[2]) + 30, W), hold(Math.max(a[3], b[3]) + 8, H)];
        if (rect[2] <= rect[0] || rect[3] <= rect[1]) continue;
        gl.useProgram(solid.p); gl.uniform2f(solid.u('res'), bw, bh); gl.uniform4f(solid.u('rect'), rect[0], rect[1], rect[2], rect[3]); gl.uniform1f(solid.u('px'), px); gl.uniform1i(solid.u('field'), 0);
        gl.activeTexture(gl.TEXTURE0);
        [l.now, l.late].forEach((p, i) => {
          const s = p.shape;
          if (!s.tex) { s.tex = texture(gl.LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R16F, s.tw, s.th, 0, gl.RED, gl.FLOAT, s.field); }
          gl.bindTexture(gl.TEXTURE_2D, s.tex); gl.bindFramebuffer(gl.FRAMEBUFFER, buffers[i].f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
          gl.uniform2f(solid.u('size'), s.w, s.h); gl.uniform2f(solid.u('tex'), s.w + PAD * 2, s.h + PAD * 2); gl.uniform2f(solid.u('at'), p.x, p.y); gl.uniformMatrix3fv(solid.u('turn'), false, turn(p));
          gl.uniform1f(solid.u('scale'), p.scale); const deep = Math.max((px * 2.2) / p.scale, s.depth * p.thick);      // never thinner than the rays can hit
          gl.uniform1f(solid.u('depth'), deep); gl.uniform1f(solid.u('bevel'), s.bevel * Math.min(1, deep / s.depth + 0.02)); gl.uniform1f(solid.u('groove'), s.groove); gl.uniform1f(solid.u('grow'), p.grow);
          gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        });
        gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.clear(gl.COLOR_BUFFER_BIT); gl.useProgram(look.p);
        [buffers[0].t, buffers[1].t, type].forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); });
        gl.uniform1i(look.u('now'), 0); gl.uniform1i(look.u('late'), 1); gl.uniform1i(look.u('type'), 2);
        gl.uniform2f(look.u('res'), bw, bh); gl.uniform4f(look.u('rect'), rect[0], rect[1], rect[2], rect[3]); gl.uniform1f(look.u('px'), px); gl.uniform2f(look.u('at'), l.now.x, l.now.y); gl.uniform4f(look.u('box'), ...l.box);
        gl.uniform1f(look.u('ink'), l.ink); gl.uniform1f(look.u('tear'), l.tear); gl.uniform1f(look.u('split'), l.split); gl.uniform1f(look.u('seed'), l.seed); gl.uniform1f(look.u('glow'), l.glow); gl.uniform1f(look.u('sweep'), Math.sin(l.now.yaw * 2 + l.now.pitch * 2) * 0.6); gl.uniform1i(look.u('base'), l.base);
        const list = l.bands.slice(0, BANDS); gl.uniform1i(look.u('bands'), list.length); if (list.length) gl.uniform4fv(look.u('band'), list.flatMap((q) => [q.y0, q.y1, q.pass, q.late ? 1 : 0]));
        for (const [n, k] of [['cInk', 'ink'], ['cOn', 'on'], ['cHeat', 'heat'], ['cEmber', 'ember'], ['cRed', 'red'], ['cIce', 'ice']] as const) gl.uniform3f(look.u(n), ...colors[k]);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        paint(rect[0], rect[1], rect[2] - rect[0], rect[3] - rect[1]);
      }
    },
  };
}
