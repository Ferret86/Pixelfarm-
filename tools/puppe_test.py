"""Gliederpuppen-Test: zerlegt die deckungsgleichen Quellbilder in Teile und
rendert eine Geh-Animation (Ansicht von vorne) mit tauschbaren Frisuren/Outfits.
Aufruf: python3 tools/puppe_test.py"""
from PIL import Image, ImageDraw
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = ROOT + '/game/assets/character/puppe/quelle/'
T = ROOT + '/game/assets/character/puppe/teile/'
W, H = 72, 88
LEG_TOP, ARM_TOP, SPLIT_X = 64, 52, 35

hut_src, zopf, bob, latz = [Image.open(Q + n + '.png').convert('RGBA')
                            for n in ('mit_hut', 'zopf', 'bob', 'latzhose')]

def new(): return Image.new('RGBA', (W, H))
def dark(p): return p[3] > 0 and p[0] + p[1] + p[2] < 110

# --- Masken -----------------------------------------------------------
def near(a, b): return sum(abs(a[i] - b[i]) for i in range(3)) <= 45

def head_mask():
    """Kopf = alles oberhalb der Schultern; im Uebergang nur, was in beiden Outfits gleich ist."""
    m = set()
    for y in range(0, 43):
        for x in range(W):
            a, b = bob.getpixel((x, y)), latz.getpixel((x, y))
            if a[3] and (y <= 37 or (b[3] and near(a, b))): m.add((x, y))
    return m
HEAD = head_mask()

def in_arm(x, y):
    if y < ARM_TOP or y > 65: return None
    if x <= (26 if y <= 55 else 25): return 'arm_l'
    if x >= 46: return 'arm_r'
    return None

def body_parts(src):
    parts = {k: new() for k in ('torso', 'arm_l', 'arm_r', 'bein_l', 'bein_r')}
    for y in range(H):
        for x in range(W):
            p = src.getpixel((x, y))
            if not p[3] or (x, y) in HEAD: continue
            arm = in_arm(x, y)
            if arm: parts[arm].putpixel((x, y), p)
            elif y >= LEG_TOP:
                parts['bein_l' if x <= SPLIT_X else 'bein_r'].putpixel((x, y), p)
                if y == LEG_TOP and dark(p): parts['torso'].putpixel((x, y), p)
            else: parts['torso'].putpixel((x, y), p)
    # Verdeckte Bereiche auffuellen, damit beim Bewegen keine Luecken entstehen
    for k in ('arm_l', 'arm_r', 'bein_l', 'bein_r'):          # nach oben verlaengern
        im = parts[k]
        for x in range(W):
            ys = [y for y in range(H) if im.getpixel((x, y))[3]]
            if ys:
                for d in (1, 2, 3): im.putpixel((x, ys[0] - d), im.getpixel((x, ys[0] + (1 if k.startswith('bein') else 0))))
    t = parts['torso']                                          # unter dem Kopf
    for x in range(W):
        ys = [y for y in range(36, 50) if t.getpixel((x, y))[3]]
        if ys:
            for d in (1, 2):
                if (x, ys[0] - d) in HEAD: t.putpixel((x, ys[0] - d), t.getpixel((x, ys[0])))
    return parts

def head_from(src, zopf_region=None):
    """Kopf aus einem Quellbild; zopf_region nimmt zusaetzlich Haar ausserhalb der Kopfmaske mit."""
    im = new()
    for y in range(H):
        for x in range(W):
            p = src.getpixel((x, y))
            if not p[3]: continue
            if (x, y) in HEAD or (zopf_region and zopf_region(x, y) and not near(p, bob.getpixel((x, y)))):
                im.putpixel((x, y), p)
    return im

HUTFARBEN = {(236, 181, 101), (199, 133, 66), (174, 109, 60), (156, 93, 52), (111, 60, 43)}

def hat_part():
    im = new(); straw = set()
    for y in range(0, 34):
        for x in range(W):
            p = hut_src.getpixel((x, y))
            if p[3] and p[:3] in HUTFARBEN: straw.add((x, y))
    for y in range(0, 34):
        for x in range(W):
            p = hut_src.getpixel((x, y))
            if dark(p) and any((x + dx, y + dy) in straw for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                im.putpixel((x, y), p)
    for (x, y) in straw: im.putpixel((x, y), hut_src.getpixel((x, y)))
    # eingeschlossene Loecher schliessen (Flutfuellung von aussen)
    solid = {(x, y) for y in range(H) for x in range(W) if im.getpixel((x, y))[3]}
    seen = set(); stack = [(0, 0)]
    while stack:
        x, y = stack.pop()
        if (x, y) in seen or (x, y) in solid or not (0 <= x < W and 0 <= y < H): continue
        seen.add((x, y)); stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    for y in range(H):
        for x in range(W):
            if (x, y) not in seen and (x, y) not in solid: im.putpixel((x, y), hut_src.getpixel((x, y)))
    return im

OUTFITS = {'karohemd': body_parts(bob), 'latzhose': body_parts(latz)}
HAARE = {'bob': head_from(bob), 'zopf': head_from(zopf, lambda x, y: x >= 40 and y <= 58)}
HUT = hat_part()

os.makedirs(T, exist_ok=True)
for o, ps in OUTFITS.items():
    for k, im in ps.items(): im.save(f'{T}{o}_{k}.png')
for k, im in HAARE.items(): im.save(f'{T}kopf_{k}.png')
HUT.save(T + 'hut_stroh.png')

# --- Animation: Gehen von vorne, 8 Bilder -----------------------------
BEIN_L = [0, -2, -3, -2, 0, 0, 0, 0]
BEIN_R = [0, 0, 0, 0, 0, -2, -3, -2]
KOERPER = [1, 0, -1, 0, 1, 0, -1, 0]
ARM_L = [0, 1, 1, 1, 0, -1, -1, -1]
N = 8

def frame(i, outfit, haar, hut):
    ps = OUTFITS[outfit]; c = new()
    by = KOERPER[i]; ky = KOERPER[(i - 1) % N]; hy = KOERPER[(i - 2) % N]
    def put(im, dx, dy):
        l = new(); l.paste(im, (dx, dy)); c.alpha_composite(l)
    put(ps['bein_l'], 0, BEIN_L[i]); put(ps['bein_r'], 0, BEIN_R[i])
    put(ps['arm_l'], 0, by + ARM_L[i]); put(ps['arm_r'], 0, by - ARM_L[i])
    put(ps['torso'], 0, by)
    put(HAARE[haar], 0, ky)
    if hut: put(HUT, 0, hy)
    return c

def render(path, combos, scale=5):
    frames = []
    for i in range(N):
        bg = Image.new('RGBA', (len(combos) * 80, 104), (104, 158, 80, 255))
        d = ImageDraw.Draw(bg)
        for y in range(0, 104, 32):
            for x in range(0, bg.width, 32):
                if (x // 32 + y // 32) % 2: d.rectangle([x, y, x + 31, y + 31], fill=(98, 150, 76, 255))
        for n, cb in enumerate(combos):
            d.ellipse([n * 80 + 24, 86, n * 80 + 56, 94], fill=(70, 116, 58, 255))
            bg.alpha_composite(frame(i, *cb), (n * 80 + 4, 6))
        frames.append(bg.convert('RGB').resize((bg.width * scale, bg.height * scale), Image.NEAREST))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=100, loop=0)
    return frames

if __name__ == '__main__':
    combos = [('karohemd', 'zopf', True), ('karohemd', 'bob', False), ('latzhose', 'zopf', False), ('latzhose', 'bob', True)]
    fr = render(ROOT + '/docs/vorschau/gliederpuppe-gehen.gif', combos)
    sheet = Image.new('RGB', (fr[0].width, fr[0].height * 2))
    sheet.paste(fr[0], (0, 0)); sheet.paste(fr[2], (0, fr[0].height))
    sheet.save(os.environ.get('PUPPE_CHECK', '/tmp/puppe_check.png'))
