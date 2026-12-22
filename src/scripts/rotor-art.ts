// The rotor assembly as white line art on dark (spec: specs/08-showcase.md). A small WebGL2 renderer with no library:
// solid fills hide what lies behind them, every edge is a thin quad, and smooth edges are drawn only where they are the
// outline from the current angle. Geometry: tools/senna/rotor.py → public/media/showcase/rotor.pack (gzip).
export type RotorState = {
  /** centre of the disc on the canvas in CSS px, and CSS px per mm */
  x: number; y: number; scale: number;
  yaw: number; pitch: number; roll: number;
  /** turn of the wheel, radians */
  spin: number;
  /** 0 = assembled, 1 = pulled apart along the axle */
  apart: number;
  /** 0..1 each: carbon fibres on the face, air through the vents, polished sheen, heat */
  fiber: number; air: number; sheen: number; heat: number;
  /** how much of the other parts stays visible next to the ring */
  rest: number;
  time: number;
};
type Rgb = [number, number, number];
type Part = { name: string; n: number; verts: number; edges: number; fill: number; line: number; vf: WebGLVertexArrayObject; vl: WebGLVertexArrayObject };

const XF = `uniform mat3 uR; uniform vec3 uOff; uniform vec4 uCam; uniform vec2 uView; uniform float uTurn;
vec3 turn(vec3 p, float a) { float c = cos(a), s = sin(a); return vec3(c * p.x - s * p.y, s * p.x + c * p.y, p.z); }
vec3 eye(vec3 p) { return uR * (p + uOff); }
const float D = 1500.;
vec4 clip(vec3 e) { float w = (D - e.z) / D; vec2 q = (uCam.xy + vec2(e.x, -e.y) * uCam.z / w) / uView * 2. - 1.; return vec4(q.x * w, -q.y * w, -e.z / 1200. * w, w); }`;
const FILL_V = `#version 300 es
precision highp float; layout(location=0) in vec3 aP; layout(location=1) in vec4 aN; ${XF}
uniform float uN; out vec3 vN; out vec3 vP; out float vDark; flat out float vFace;
void main() { float a = 6.2831853 / uN * float(gl_InstanceID); vP = turn(aP / 100., a); vec3 n = turn(aN.xyz, a); vFace = aN.z; vDark = aN.w * 127.; vN = uR * turn(n, uTurn); gl_Position = clip(eye(turn(vP, uTurn))); }`;
const FILL_F = `#version 300 es
precision highp float; in vec3 vN; in vec3 vP; in float vDark; flat in float vFace; out vec4 o;
uniform vec3 uInk, uLine, uHot, uGlow; uniform float uRing, uFiber, uSheen, uHeat, uDim;
void main() {
  vec3 n = normalize(vN); float r = length(vP.xy), a = atan(vP.y, vP.x), face = uRing * step(.9, abs(vFace)) * (1. - step(.5, vDark));
  vec3 c = uInk * (1. + .42 * max(0., dot(n, normalize(vec3(-.45, .75, .5)))) - .30 * step(.5, vDark));
  if (face > .5) {
    // continuous fibres: two families of spirals that run round the ring
    float t = (r - 109.) / 80., g = 0.;
    for (int i = 0; i < 2; i++) { float s = i == 0 ? 1. : -1., q = (a * s + log(r / 108.) * 3.1) * 72. / 6.2831853, w = fwidth(q); if (w > 2.) w = fwidth(q + .5); g = max(g, (1. - smoothstep(.6, 1.6, abs(fract(q) - .5) / max(w, 1e-4))) * step(t, uFiber * 1.02)); }
    c = mix(c, uLine, g * .34 * min(1., uFiber * 3.));
    // polished: a band of light that turns with the view
    float b = pow(abs(cos(a - n.x * 2.2 - uSheen * 2.4)), 14.) + .5 * pow(abs(cos(a + 1.1 - n.y * 2.)), 40.);
    float grind = .92 + .08 * sin(r * 9.); c = mix(c, uLine, clamp(b * .62 * grind + .07, 0., .8) * min(1., uSheen));
  }
  if (uRing > .5) { float h = uHeat * smoothstep(100., 150., r) * (1. - .35 * smoothstep(165., 192., r)); vec3 hot = mix(uHot, uGlow, smoothstep(.55, 1.15, h * (1. + .12 * sin(a * 3. + r * .05)))); c = mix(c, hot, clamp(h * (.80 + .20 * n.z), 0., 1.) * (1. - .45 * step(.5, vDark))); }
  o = vec4(mix(c, uInk, uDim), 1.);
}`;
const LINE_V = `#version 300 es
precision highp float; layout(location=0) in vec3 aA; layout(location=1) in vec3 aB; layout(location=2) in vec4 aN0; layout(location=3) in vec4 aN1; ${XF}
uniform float uSector, uW, uAir; out float vT; out float vSide; flat out float vKind;
void main() {
  float k = aN0.w * 127.; vKind = k; vT = 0.; vSide = 0.;
  vec3 a = eye(turn(aA / 100., uSector + uTurn)), b = eye(turn(aB / 100., uSector + uTurn));
  if (k < .5) { vec3 v = vec3(0., 0., D) - .5 * (a + b); float p = dot(uR * turn(aN0.xyz, uSector + uTurn), v), q = dot(uR * turn(aN1.xyz, uSector + uTurn), v); if (p * q > 0.) { gl_Position = vec4(2., 2., 2., 1.); return; } }
  if (k > 1.5 && uAir >= 0. && uAir < .01) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vec4 A = clip(a), B = clip(b); vec2 sa = A.xy / A.w * uView, sb = B.xy / B.w * uView, d = sb - sa; float l = length(d); d = l > 1e-3 ? d / l : vec2(1., 0.);
  int i = gl_VertexID; float e = (i == 1 || i == 2 || i == 4) ? 1. : 0., s = (i == 2 || i == 4 || i == 5) ? 1. : -1.; vec4 P = e > .5 ? B : A; vSide = s;
  float w = uW * .5 + .5; vec2 off = vec2(-d.y, d.x) * s * w + d * (e * 2. - 1.) * uW * .35; P.xy += off * 2. / uView * P.w * .5 * 2.; P.z -= .0016 * P.w; gl_Position = P; vT = e > .5 ? aN0.y : aN0.x;
}`;
const LINE_F = `#version 300 es
precision highp float; in float vT; in float vSide; flat in float vKind; out vec4 o; uniform vec3 uLine, uInk; uniform float uW, uAir, uTime, uDim;
void main() {
  float w = uW * .5 + .5, a = clamp(w - abs(vSide) * w, 0., 1.);
  if (vKind > 1.5 && uAir >= 0.) { float f = fract(vT * 1.6 - uTime * .55); a *= smoothstep(.0, .25, f) * smoothstep(1., .55, f) * smoothstep(0., .12, vT) * smoothstep(1., .45, vT) * uAir; }
  o = vec4(mix(uLine, uInk, uDim) * a, a);
}`;

// where each part goes when the assembly comes apart: mm along the axle, mm sideways
const AWAY: Record<string, [number, number]> = { hub: [-190, 0], ring: [0, 0], hat: [150, 0], hattop: [150, 0], bobbins: [88, 0], nut: [262, 0], caliper: [0, 205], pads: [0, 96], air: [0, 0] };

export async function rotorArt(canvas: HTMLCanvasElement, src: string) {
  const gl = canvas.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true });
  if (!gl) throw new Error('no webgl2');
  const res = await fetch(src);
  if (!res.ok || !res.body) throw new Error(`rotor ${res.status}`);
  const data = await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const hl = new DataView(data).getUint32(0, true), base = 4 + hl;
  const parts: Part[] = JSON.parse(new TextDecoder().decode(new Uint8Array(data, 4, hl)));

  const program = (v: string, f: string) => {
    const p = gl.createProgram()!;
    for (const [type, code] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]] as const) { const s = gl.createShader(type)!; gl.shaderSource(s, code); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) ?? 'shader'); gl.attachShader(p, s); }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) ?? 'link');
    const at = new Map<string, WebGLUniformLocation | null>();
    return { p, u: (n: string) => { if (!at.has(n)) at.set(n, gl.getUniformLocation(p, n)); return at.get(n)!; } };
  };
  const fill = program(FILL_V, FILL_F), line = program(LINE_V, LINE_F);
  const buffer = (from: number, size: number) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(data, base + from, size), gl.STATIC_DRAW); };
  const attr = (i: number, n: number, type: number, norm: boolean, stride: number, off: number, div = 0) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, type, norm, stride, off); gl.vertexAttribDivisor(i, div); };
  for (const p of parts) {
    p.vf = gl.createVertexArray()!; gl.bindVertexArray(p.vf);
    if (p.verts) { buffer(p.fill, p.verts * 10); attr(0, 3, gl.SHORT, false, 6, 0); attr(1, 4, gl.BYTE, true, 4, p.verts * 6); }
    p.vl = gl.createVertexArray()!; gl.bindVertexArray(p.vl);
    buffer(p.line, p.edges * 20); attr(0, 3, gl.SHORT, false, 12, 0, 1); attr(1, 3, gl.SHORT, false, 12, 6, 1); attr(2, 4, gl.BYTE, true, 8, p.edges * 12, 1); attr(3, 4, gl.BYTE, true, 8, p.edges * 12 + 4, 1);
  }
  gl.bindVertexArray(null);

  let W = 1, dpr = 1;
  const resize = (w: number, h: number) => { W = w; dpr = Math.min(devicePixelRatio || 1, 2); canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); };
  const clear = () => { gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); };

  function draw(s: RotorState, colors: { ink: Rgb; line: Rgb; hot: Rgb; glow: Rgb }) {
    gl!.viewport(0, 0, canvas.width, canvas.height); clear();
    gl!.enable(gl!.DEPTH_TEST); gl!.depthFunc(gl!.LEQUAL);
    const cy = Math.cos(s.yaw), sy = Math.sin(s.yaw), cp = Math.cos(s.pitch), sp = Math.sin(s.pitch), cr = Math.cos(s.roll), sr = Math.sin(s.roll);
    // rows of roll · pitch · yaw; the axle (z) ends up pointing right, up and towards the viewer
    const a = [[cy, 0, sy], [-sp * sy, cp, sp * cy], [-cp * sy, -sp, cp * cy]];
    const R = [a[0].map((v, i) => cr * v - sr * a[1][i]), a[0].map((v, i) => sr * v + cr * a[1][i]), a[2]];
    const mat = [R[0][0], R[1][0], R[2][0], R[0][1], R[1][1], R[2][1], R[0][2], R[1][2], R[2][2]];
    const common = (g: typeof fill) => { gl!.useProgram(g.p); gl!.uniformMatrix3fv(g.u('uR'), false, mat); gl!.uniform4f(g.u('uCam'), s.x * dpr, s.y * dpr, s.scale * dpr, 0); gl!.uniform2f(g.u('uView'), canvas.width, canvas.height); gl!.uniform3fv(g.u('uInk'), colors.ink); gl!.uniform3fv(g.u('uLine'), colors.line); };
    const place = (g: typeof fill, p: Part) => { const [z, x] = AWAY[p.name]; gl!.uniform3f(g.u('uOff'), x * s.apart, 0, z * s.apart); gl!.uniform1f(g.u('uTurn'), p.name === 'caliper' || p.name === 'pads' ? 0 : s.spin); gl!.uniform1f(g.u('uDim'), p.name === 'ring' || p.name === 'air' ? 0 : 1 - s.rest); };
    const seen = parts.filter((p) => p.name === 'ring' || (p.name === 'air' ? s.air > 0.01 : s.rest > 0.01));
    gl!.disable(gl!.BLEND); gl!.enable(gl!.POLYGON_OFFSET_FILL); gl!.polygonOffset(1, 1);
    common(fill); gl!.uniform3fv(fill.u('uHot'), colors.hot); gl!.uniform3fv(fill.u('uGlow'), colors.glow);
    for (const k of ['Fiber', 'Sheen', 'Heat'] as const) gl!.uniform1f(fill.u(`u${k}`), s[k.toLowerCase() as 'fiber' | 'sheen' | 'heat']);
    for (const p of seen) { if (!p.verts) continue; place(fill, p); gl!.uniform1f(fill.u('uN'), p.n); gl!.uniform1f(fill.u('uRing'), p.name === 'ring' ? 1 : 0); gl!.bindVertexArray(p.vf); gl!.drawArraysInstanced(gl!.TRIANGLES, 0, p.verts, p.n); }
    gl!.disable(gl!.POLYGON_OFFSET_FILL); gl!.enable(gl!.BLEND); gl!.blendFunc(gl!.ONE, gl!.ONE_MINUS_SRC_ALPHA); gl!.depthMask(false);
    common(line); gl!.uniform1f(line.u('uW'), (W < 700 ? 1.05 : 1.35) * dpr); gl!.uniform1f(line.u('uTime'), s.time);
    for (const p of seen) { place(line, p); gl!.uniform1f(line.u('uAir'), p.name === 'air' ? s.air : -1); gl!.bindVertexArray(p.vl); for (let i = 0; i < p.n; i++) { gl!.uniform1f(line.u('uSector'), (i * 2 * Math.PI) / p.n); gl!.drawArraysInstanced(gl!.TRIANGLES, 0, 6, p.edges); } }
    gl!.depthMask(true); gl!.bindVertexArray(null);
  }
  return { draw, resize, clear };
}
