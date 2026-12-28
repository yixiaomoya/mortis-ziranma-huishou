"""Build the Weasel Chinese mode icon. Pillow 10+; no font files needed."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'package' / 'icons' / 'mortis_mo.ico'
SIZES = (16, 20, 24, 28, 32, 36, 40, 48, 56, 60, 64, 72, 80, 96, 128, 256)
PAPER, INK, SEAL = '#faf9f6', '#1e201f', '#bb3928'


def make_icon(n):
    # Horizontal strokes are grid-fitted independently; the four fire dots
    # need a separate row from both the box and earth radical at 100% DPI.
    k = 12 if n < 48 else 6
    img = Image.new('RGBA', (n * k, n * k))
    pen = ImageDraw.Draw(img)
    pen.rounded_rectangle((0, 0, n*k-1, n*k-1), radius=n*k*.19, fill=PAPER)
    center = n/2
    thick = max(1, round(.075*n))
    thin = max(1, round(.044*n))
    rules = [round(u*n - thin/2) for u in (.10, .334, .447, .566, .789, .905)]
    if n == 16:
        rules = [1, 4, 6, 8, 12, 14]
    top, box, mid, base, earth, bottom = rules

    def rect(l, t, r, b):
        pen.rectangle((round(l*k), round(t*k), round(r*k)-1, round(b*k)-1), fill=INK)

    def shape(points, color=INK):
        pen.polygon([(round(x*k), round(y*k)) for x, y in points], fill=color)

    def cross(y, margin):
        edge = round(n*margin)
        rect(edge, y, n-edge, y+thin)
        if n >= 24:
            shape([(n-edge-.148*n, y+thin*.4), (n-edge-.074*n, y-.04*n),
                   (n-edge, y+thin*.6), (n-edge-.006*n, y+thin*.95)])

    left = round(.19*n)
    stem = round(center-thick/2)
    if n == 16:
        stem, thick = 7, 2
    for x in (left, n-left-thick):
        rect(x, top, x+thick, box+thin+round(.022*n))
    rect(left, top, n-left, top+thin)
    rect(left, box, n-left, box+thin)
    rect(stem, top, stem+thick, base+thin)
    for side in (-1, 1):
        shape([(center+side*x*n, y) for x, y in [
            (.17, top+thin+.025*n), (.108, top+thin+.052*n),
            (.086, box-.022*n), (.134, box-.021*n)]])
    cross(mid, .156)
    cross(base, .064)
    for x, dx in ((.193, -.07), (.356, .03), (.602, .047), (.794, .080)):
        x *= n
        dx *= n
        y0 = base+thin+(earth-base-thin)*.23
        y1 = earth-(earth-base-thin)*.15
        shape([(x-.023*n,y0), (x+.019*n,y0), (x+dx+.047*n,y1-.025*n),
               (x+dx+.018*n,y1), (x+dx-.039*n,y1-.007*n)], SEAL)
    rect(stem, round(.685*n), stem+thick, bottom+thin)
    cross(earth, .133)
    cross(bottom, .056)
    return img.resize((n, n), Image.Resampling.LANCZOS)


def preview(ico, path):
    sheet = Image.new('RGB', (900, 500), '#eeeeec')
    pen = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=17)
    for j, (bg, fg) in enumerate((('#f2f2f2', INK), ('#202020', PAPER))):
        y = 250*j
        pen.rectangle((0, y, 899, y+249), fill=bg)
        for x, n in zip((56, 138, 220, 302, 397, 524, 740), (16,20,24,32,48,96,16)):
            tile = ico.getimage((n,n))
            if x == 740:
                tile = tile.resize((160,160), Image.Resampling.NEAREST)
            sheet.paste(tile, (x-tile.width//2, y+105-tile.height//2), tile)
            pen.text((x,y+214), '16 px / 10x' if x==740 else f'{n} px', fill=fg,
                     anchor='mm', font=font)
    sheet.save(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    DEST.parent.mkdir(parents=True, exist_ok=True)
    images = [make_icon(n) for n in SIZES]
    images[-1].save(DEST, sizes=[i.size for i in images], append_images=images[:-1])
    with Image.open(DEST) as icon:
        assert icon.ico.sizes() == {i.size for i in images}
        for image in images:
            actual = icon.ico.getimage(image.size)
            assert image.tobytes() == actual.tobytes(), image.size
        if args.preview:
            preview(icon.ico, args.preview)
    print(DEST, DEST.stat().st_size, 'bytes; verified', SIZES)
