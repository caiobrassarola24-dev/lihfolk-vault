"""Draws assets/stud_tile_4x4.png: the stud overlay tile of the reference style (4 x 4 square studs per tile).

    py scripts/make_stud_tile.py [out.png] [size]

Measured on the reference place (Studio close-up of a flat 3-stud tile): stud = rounded square 0.55 of the pitch,
face a touch lighter than the surface, light bevel on the TOP and RIGHT edges, dark bevel on the LEFT and BOTTOM
edges, transparent between studs. In Roblox the tile is a `Texture` (Color3 white, Transparency 0.6), so every
alpha below is cut to 40 % in game: face +6 %, light bevel ~ +23 %, dark bevel ~ -19 % (the values seen in game).
"""
import sys
from PIL import Image, ImageDraw, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else 'stud_tile_4x4.png'
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 512
SS = 4                                   # supersampling for clean edges
N = 4                                    # studs per tile edge (reference: 4)
W = SIZE * SS
P = W // N                               # pitch in px
STUD = round(P * 0.55)                   # stud side
BEV = round(STUD * 0.16)                 # bevel band width
RAD = round(STUD * 0.16)                 # corner radius

img = Image.new('RGBA', (W, W), (0, 0, 0, 0))


def layer():
    return Image.new('L', (W, W), 0)


face, light, dark = layer(), layer(), layer()
fd, ld, dd = ImageDraw.Draw(face), ImageDraw.Draw(light), ImageDraw.Draw(dark)
for i in range(N):
    for j in range(N):
        x0 = i * P + (P - STUD) // 2
        y0 = j * P + (P - STUD) // 2
        x1, y1 = x0 + STUD, y0 + STUD
        fd.rounded_rectangle((x0, y0, x1, y1), RAD, fill=255)
        # light: top + right bands; dark: left + bottom bands (light comes from the top right)
        ld.rounded_rectangle((x0, y0, x1, y0 + BEV), RAD // 2, fill=255)
        ld.rounded_rectangle((x1 - BEV, y0, x1, y1 - BEV), RAD // 2, fill=255)
        dd.rounded_rectangle((x0, y0 + BEV, x0 + BEV, y1), RAD // 2, fill=255)
        dd.rounded_rectangle((x0 + BEV, y1 - BEV, x1, y1), RAD // 2, fill=255)

soft = ImageFilter.GaussianBlur(SS * 1.8)
face, light, dark = (m.filter(soft) for m in (face, light, dark))


def solid(rgb, mask, a):
    out = Image.new('RGBA', (W, W), rgb + (0,))
    out.putalpha(mask.point(lambda v: round(v * a)))
    return out


img = Image.alpha_composite(img, solid((255, 255, 255), face, 0.14))
img = Image.alpha_composite(img, solid((255, 255, 255), light, 0.52))
img = Image.alpha_composite(img, solid((0, 0, 0), dark, 0.50))
img = img.resize((SIZE, SIZE), Image.LANCZOS)
img.save(OUT)
print('STUD_TILE', OUT, SIZE, 'px', N, 'x', N, 'studs')
