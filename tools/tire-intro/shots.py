# Storyboard v3. Runs inside wheel_scene.py. The car drives towards -X; the camera rides along ("ride") or flies free.
for f_ in ("car.py", "track.py"): exec(compile(open(os.path.join(HERE, f_)).read(), f_, "exec"))
LM = arg('--lens', 1.0, float)
def orbit(az, el, dist, at):
    a, e = radians(az), radians(el); return (at[0] + dist * sin(a) * cos(e), at[1] - dist * cos(a) * cos(e), at[2] + dist * sin(e))
WL = dict(key=(.9, .5, 1, (.25, -1.0, 1.25), (1, .97, .93), 13), tread=(.35, 1.5, 1, (-1.5, .25, .45), (.80, .89, 1), 15), side=(.16, 1.6, 1, (1.15, -1.25, .25), (.86, .92, 1), 16), rimL=(1.8, 1.2, 1, (1.6, .9, .9), (.5, .68, 1), 7), top=(1.6, .4, 1, (.1, .2, 1.5), (.8, .9, 1), 9))
CL = dict(over=(12, .9, 1, (1.4, .4, 2.9), (.90, .95, 1), 9), left=(11, .35, 1, (.6, -3.6, 1.5), (1, .97, .93), 9), front=(2.2, .5, 1, (-4.2, -.8, 1.5), (.85, .92, 1), 10), back=(9, .7, 1, (2.5, 5.0, 1.3), (.55, .72, 1), 12), tail=(1.2, .5, 1, (6.2, .8, .9), (1, .12, .06), 6))
SH = {
 1: dict(heat=.0, spin=1.1, ang=.02, rim=None, tyre=None, v=30, at=(0, 0, 0), pos=orbit(-30, 4, 1.02, (0, 0, 0)), lens=62, f=4.0, focus=(0, -.02, 0), L=WL, streak=1),
 2: dict(heat=.86, spin=1.3, ang=.07, rim=None, tyre=None, v=38, at=(0, 0, 0), pos=orbit(-34, 4, 1.08, (0, 0, 0)), lens=62, f=4.0, focus=(0, -.02, 0), L=WL, streak=1),
 3: dict(heat=.88, spin=1.3, ang=.10, rim=-.175, vrim=.5, tyre=None, v=38, at=(0, -.11, 0), pos=orbit(-38, 4, 1.30, (0, -.11, 0)), lens=62, f=4.0, focus=(0, -.11, 0), L=WL, streak=1),
 4: dict(heat=.86, spin=1.3, ang=.20, rim=0, tyre=-.19, vtyre=.5, v=38, at=(0, -.11, 0), pos=orbit(-37, 4, 1.62, (0, -.11, 0)), lens=62, f=4.0, focus=(0, -.11, 0), L=WL, streak=1),
 5: dict(heat=.80, spin=1.3, ang=.0, rim=0, tyre=0, v=50, car=1, road=1, pos=(-1.55, -2.05, G + .50), at=(.30, .22, -.03), lens=46, f=4.0, focus=(0, -.12, 0), L=CL, streak=1, mist=1),
 6: dict(heat=.80, spin=1.6, ang=.1, rim=0, tyre=0, v=62, car=1, road=1, pos=(-4.3, -3.6, G + .55), at=(1.15, .70, .12), lens=56, f=5.6, focus=(-.3, 0, 0), L=CL, streak=1, mist=1, sparks=1, trail=[((26, .025, .505, .84), dict(start=4.75)), ((26, .025, -.505, .84), dict(start=4.75))], tem=14),
 7: dict(heat=.80, spin=1.6, ang=.1, rim=0, tyre=0, v=62, car=1, road=1, pos=(8.2, -3.9, 4.3), at=(.6, 1.3, -.1), lens=42, f=8, focus=(2.5, .8, 0), L=CL, streak=1, mist=1, sparks=1, spot=2500, trail=[((60, .03, .505, .84), dict(start=4.75)), ((60, .03, -.505, .84), dict(start=4.75)), ((60, .06, 0, .28), dict(start=4.65))], tem=14),
 8: dict(heat=.9, spin=0, ang=0, rim=0, tyre=0, car=1, road=1, far=1, dot=.62, spot=26000, pos=(-34, -62, 52), at=(14, 22, G), lens=34, f=16, focus=(0, 0, 0), L={}, trail=[((300, 1.0, 0, .9), dict(start=.2, power=1.3))], tem=7),
 9: dict(heat=.9, spin=0, ang=0, rim=0, tyre=0, car=1, road=1, far=1, em=.10, dot=8, spot=46000, pos=(-255, -700, 430), at=(-255, 330, G + 40), lens=36, f=16, focus=(0, 0, 0), L={}, trail=[((900, 7, 0, 2), dict(start=0, power=1.5))], tem=5),
 10: dict(heat=.9, spin=0, ang=0, rim=0, tyre=0, road=1, far=1, em=1.6, top=1, pos=(0, 0, 0), at=(0, 0, 0), lens=50, f=16, focus=(0, 0, 0), L={}),
}
CARP = [o for o in CAR.children if o.type == 'MESH'] + HOT
def apply(k):
    s = SH[k]; f0 = 10 * k; far = bool(s.get('far')); v = s.get('v', 0)
    for nm in list(LIGHTS): o, _ = LIGHTS.pop(nm); bpy.data.objects.remove(o)
    for nm, q in s['L'].items(): o = panel(nm, q[0], q[1], q[3], q[4], q[5], at=(1.4, .8, -.1) if s['L'] is CL else (0, 0, 0)); o.parent = CAR
    for o in TRACK: o.hide_render = not s.get('road') or (o.data in (LAMP, POLE) and (s.get('top') or not s.get('spot')))
    for o in LAMPS: o.hide_render = not s.get('spot'); o.data.energy = s.get('spot', 0) * (.12 if far and math.hypot(o.location.x, o.location.y) < 22 else 1)
    for o in CARP: o.hide_render = not s.get('car')
    for o in [rotor, spin] + list(rotor.children) + list(rim.children): o.hide_render = bool(s.get('top'))
    for o in rim.children: o.hide_render = bool(s.get('top')) or s['rim'] is None
    tyre.hide_render = s['tyre'] is None or bool(s.get('top'))
    for o in STREAK: o.hide_render = not s.get('streak')
    set_trail(s.get('trail')); TR_EM.default_value = s.get('tem', 0); ROAD_EM.default_value = s.get('em', 0); WET.default_value = 1 if far or s.get('top') else .42; DOT.hide_render = not s.get('dot'); DOT.scale = (s.get('dot') or 1,) * 3; DOT.location = (0, YM, G + .5)
    for f in (f0 - 1, f0, f0 + 1):
        dt = (f - f0) / FPS; th = (s['ang'] + s['spin'] * dt) * 2 * pi
        CAR.location = (-v * dt, 0, 0); CAR.keyframe_insert("location", frame=f)
        for o in [rotor, spin] + WHEELS: o.rotation_euler = (0, -th, 0); o.keyframe_insert("rotation_euler", frame=f)
        rim.location = (0, (s['rim'] or 0) + s.get('vrim', 0) * dt, 0); rim.keyframe_insert("location", frame=f)
        tyre_e.location = (0, (s['tyre'] or 0) + s.get('vtyre', 0) * dt, 0); tyre_e.keyframe_insert("location", frame=f)
        for o in list(rotor.children) + HOT: o["heat"] = s['heat'] * (1 if o.parent is rotor else .96); o.keyframe_insert('["heat"]', frame=f)
        off = Vector((-v * dt, 0, 0)); look(Vector(s['pos']) + off, Vector(s['at']) + off, s['lens'] * LM, Vector(s['focus']) + off, s['f'], f)
        for flag, parts, grav in (('sparks', SPARKS, 4.9), ('mist', MIST, 2.0)):
            for o, p0, vel, a in parts:
                if f == f0 - 1: o.hide_render = not s.get(flag)
                if s.get(flag):
                    t_ = a + dt; q = p0 + vel * t_; z = q[2] - grav * t_ * t_; o.location = (q[0] - v * dt, q[1], G + .004 + abs(z - G - .004)); o.keyframe_insert("location", frame=f)
    cam_data.clip_end = 60000; cam_data.dof.use_dof = not far; scene.render.film_transparent = False
    if s.get('top'):       # straight down, framed so the circuit lands exactly on the menu track of a 1600 x 900 page: px = 583.71 + .43 u, py = 620.13 + .43 v
        mpp = MU / .43; px, py = 583.71 + .43 * LAP[0, 0], 620.13 + .43 * LAP[0, 1]; hgt = mpp * 900 * s['lens'] / 36
        for f in (f0 - 1, f0, f0 + 1):
            cam.location = ((800 - px) * mpp, (py - 450) * mpp + YM, G + hgt); cam.rotation_euler = (0, 0, 0); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    scene.frame_set(f0)
for k in SHOTS:
    t0 = time.time(); apply(k); scene.render.filepath = os.path.join(OUT, "f%04d" % k)
    bpy.ops.render.render(write_still=True); print("FRAME_SECONDS", k, round(time.time() - t0, 1))
print("DONE")
