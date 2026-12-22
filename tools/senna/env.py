"""Sunset reflection map for the car (equirectangular, linear). Camera looks +Y; sun sits behind the camera, to the left."""
import numpy as np, sys
W, H = 2048, 1024
rng = np.random.default_rng(4)
def fbm(shape, octaves, seed, stretch=(1, 1)):
    r = np.random.default_rng(seed); out = np.zeros(shape); from scipy.ndimage import zoom
    for o in range(octaves):
        k = 2**o; g = r.random((int(4*k*stretch[0])+2, int(8*k*stretch[1])+1)); g = np.hstack([g[:, :-1], g[:, :1]])
        out += zoom(g, (shape[0]/g.shape[0], shape[1]/g.shape[1]), order=3, mode="nearest", grid_mode=True)[:shape[0], :shape[1]]*.5**o
    return (out-out.min())/(out.max()-out.min())
v = (np.arange(H)+.5)/H; u = (np.arange(W)+.5)/W; el = (np.pi/2-v*np.pi); az = (u-.5)*2*np.pi   # az 0 = +Y (Blender: centre of the map is -Y.. handled in scene)
E, A = np.meshgrid(el, az, indexing="ij")
deg = np.degrees(E)
def ramp(x, xs, cs): return np.stack([np.interp(x, xs, [c[k] for c in cs]) for k in range(3)], -1)
sky = ramp(deg, [0, 4, 12, 28, 55, 90], [(1.25, .66, .42), (1.18, .70, .50), (.95, .72, .62), (.50, .56, .62), (.22, .33, .43), (.12, .21, .31)])
sun_az, sun_el = np.radians(180+62), np.radians(13)
cosd = np.sin(E)*np.sin(sun_el)+np.cos(E)*np.cos(sun_el)*np.cos(A-sun_az); ang = np.degrees(np.arccos(np.clip(cosd, -1, 1)))
sky *= (.55+.45*np.cos(A)**2*(np.cos(A)>0))[..., None] if False else (.62+.38*np.clip(np.cos(A), 0, 1))[..., None]
sky += np.exp(-(ang/26)**1.4)[..., None]*np.array([2.6, 1.25, .55])+np.exp(-(ang/6)**2)[..., None]*np.array([9, 5.2, 2.6])
cl = fbm((H, W), 7, 11, (3, 1)); m = np.clip((cl-.52)/.16, 0, 1)*np.clip(deg/8, 0, 1)*np.clip((70-deg)/30, 0, 1)
cc = np.array([1.5, .92, .70])*(.45+.9*np.exp(-(ang/70)**2))[..., None]
sky = sky*(1-m[..., None]*.8)+cc*m[..., None]*.8
hill = 2.6+3.2*fbm((4, W), 6, 5)[0]+1.0*np.sin(az*3); hk = np.clip((hill[None]-deg)/.25, 0, 1)*(deg > -.5)
sky = sky*(1-hk[..., None])+np.array([.085, .080, .095])*hk[..., None]
g = np.clip(-deg/1.0, 0, 1)[..., None]; gr = ramp(-deg, [0, 6, 25, 90], [(.30, .20, .155), (.20, .150, .130), (.115, .098, .092), (.07, .064, .064)])
out = sky*(1-g)+gr*g
np.save(sys.argv[1], out.astype(np.float32))
