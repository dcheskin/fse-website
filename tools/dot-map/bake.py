"""Bakes the height map behind the "Social" page: Southern California around the shop, one byte per point.

Source: open elevation tiles (Mapzen "terrarium", hosted by AWS Open Data). Output: src/assets/img/socal-height.png,
a grey picture in Web-Mercator, 0 = sea, 1..255 = land (brighter = higher, square-root scale up to TOP metres).
The page turns it into dots at run time (src/scripts/field.ts). Corners of the picture are printed at the end:
copy them into src/data/field.ts if the area changes.

Run: python3 tools/dot-map/bake.py [cache-folder]
"""
import math, os, sys, urllib.request
from PIL import Image

Z, X0, X1, Y0, Y1 = 9, 86, 89, 203, 207          # tiles to fetch
WEST, EAST, NORTH, SOUTH = -118.85, -116.9, 34.25, 32.5
SCALE, TOP = 0.75, 2600
cache = sys.argv[1] if len(sys.argv) > 1 else '/tmp/dot-map-tiles'
os.makedirs(cache, exist_ok=True)

def tile(lat, lon):
    n = 2 ** Z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n

big = Image.new('RGB', ((X1 - X0 + 1) * 256, (Y1 - Y0 + 1) * 256))
for x in range(X0, X1 + 1):
    for y in range(Y0, Y1 + 1):
        f = os.path.join(cache, f'{x}-{y}.png')
        if not os.path.exists(f):
            urllib.request.urlretrieve(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png', f)
        big.paste(Image.open(f).convert('RGB'), ((x - X0) * 256, (y - Y0) * 256))

(ax, ay), (bx, by) = tile(NORTH, WEST), tile(SOUTH, EAST)
box = (round((ax - X0) * 256), round((ay - Y0) * 256), round((bx - X0) * 256), round((by - Y0) * 256))
crop = big.crop(box)
r, g, b = crop.split()
metres = [rr * 256 + gg + bb / 256 - 32768 for rr, gg, bb in zip(r.getdata(), g.getdata(), b.getdata())]
grey = Image.new('F', crop.size)
grey.putdata([0.0 if m <= 0 else 1 + min(254.0, math.sqrt(m / TOP) * 254) for m in metres])
w, h = round(crop.width * SCALE), round(crop.height * SCALE)
out = grey.resize((w, h), Image.BILINEAR).point(lambda v: v + 0.5).convert('L')
dest = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'assets', 'img', 'socal-height.png')
out.save(dest, optimize=True)

def lonlat(px, py):
    n = 2 ** Z
    tx, ty = X0 + px / 256, Y0 + py / 256
    return tx / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * ty / n))))
w0, n0 = lonlat(box[0], box[1]); e0, s0 = lonlat(box[2], box[3])
print(f'{w} x {h}px, {os.path.getsize(dest) // 1024} KB. west {w0:.5f} east {e0:.5f} north {n0:.5f} south {s0:.5f}')
