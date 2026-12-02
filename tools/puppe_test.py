"""Gliederpuppen-Test.

Zerlegt die deckungsgleichen Quellbilder (unten_rechts, seite, hinten) in Teile und
rendert eine Geh-Animation mit tauschbaren Frisuren, Outfits und Hut.
Aufruf: python3 tools/puppe_test.py
"""
from PIL import Image, ImageDraw
import math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = ROOT + '/game/assets/character/puppe/quelle/'
T = ROOT + '/game/assets/character/puppe/teile/'
N = 8                                   # Bilder pro Geh-Zyklus
OUTFITS = ('karohemd', 'latzhose')
FRISUREN = ('zopf', 'bob')
SRC_OUTFIT = {'karohemd': 'bob', 'latzhose': 'latzhose'}


def load(view, name): return Image.open(f'{Q}{view}/{name}.png').convert('RGBA')
def dark(p): return p[3] > 0 and p[0] + p[1] + p[2] < 110
def near(a, b): return a[3] == b[3] and sum(abs(a[i] - b[i]) for i in range(3)) <= 45
def shade(im, f=0.72):
    r, g, b, a = im.split()
    return Image.merge('RGBA', [c.point(lambda v: int(v * f)) for c in (r, g, b)] + [a])


def fill_holes(im, src):
    """Eingeschlossene Loecher mit Pixeln aus src schliessen (Flutfuellung von aussen)."""
    W, H = im.size
    solid = {(x, y) for y in range(H) for x in range(W) if im.getpixel((x, y))[3]}
    seen, stack = set(), [(0, 0)]
    while stack:
        x, y = stack.pop()
        if (x, y) in seen or (x, y) in solid or not (0 <= x < W and 0 <= y < H): continue
        seen.add((x, y)); stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    for y in range(H):
        for x in range(W):
            if (x, y) not in seen and (x, y) not in solid: im.putpixel((x, y), src.getpixel((x, y)))
    return im


def extend_up(im, rows, skip=0):
    """Teil nach oben verlaengern, damit es unter dem darueberliegenden Teil verschwindet.
    Nur Spalten, die am oberen Rand des Teils beginnen (sonst entstehen Zacken, z. B. ueber Stiefelspitzen)."""
    W, H = im.size; box = im.getbbox()
    if not box: return im
    for x in range(W):
        ys = [y for y in range(H) if im.getpixel((x, y))[3]]
        if ys and ys[0] <= box[1] + 2:
            for d in range(1, rows + 1):
                if ys[0] - d >= 0: im.putpixel((x, ys[0] - d), im.getpixel((x, ys[0] + skip)))
    return im


def rotate(im, pivot, deg, to=None):
    """Pixelgenaue Drehung um pivot (positiv = Fuss/Hand nach rechts); pivot landet auf to."""
    W, H = im.size; to = to or pivot
    out = Image.new('RGBA', (W, H)); c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for y in range(H):
        for x in range(W):
            dx, dy = x - to[0], y - to[1]
            sx, sy = round(pivot[0] + dx * c - dy * s), round(pivot[1] + dx * s + dy * c)
            if 0 <= sx < W and 0 <= sy < H:
                p = im.getpixel((sx, sy))
                if p[3]: out.putpixel((x, y), p)
    return out


def rot_point(p, pivot, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    dx, dy = p[0] - pivot[0], p[1] - pivot[1]
    return (pivot[0] + dx * c + dy * s, pivot[1] - dx * s + dy * c)


class View:
    """Gemeinsame Logik; Unterklassen legen Masken und Bewegung fest."""
    name = ''; W = H = 0

    def new(self): return Image.new('RGBA', (self.W, self.H))

    def cut(self, src, test):
        im = self.new()
        for y in range(self.H):
            for x in range(self.W):
                p = src.getpixel((x, y))
                if p[3] and test(x, y, p): im.putpixel((x, y), p)
        return im

    def underside(self, hat, head):
        """Schattenflaeche zwischen Hutunterseite und Kopf, damit kein Hintergrund durchscheint."""
        im = self.new(); col = (78, 16, 26, 255)
        for x in range(self.W):
            hy = [y for y in range(self.H) if hat.getpixel((x, y))[3]]
            if not hy: continue
            below = [y for y in range(max(hy) + 1, self.H) if head.getpixel((x, y))[3]]
            end = below[0] + 4 if below and below[0] - max(hy) <= 9 else max(hy)
            for y in range(min(hy) + 1, end): im.putpixel((x, y), col)
        return im

    def build(self):
        self.koepfe = {f: self.head(f) for f in FRISUREN}
        self.hut = self.hat()
        self.hut_unten = {f: self.underside(self.hut, h) for f, h in self.koepfe.items()}
        # Unterkante des Huts je Spalte: Haare darueber werden bei aufgesetztem Hut ausgeblendet
        low = [max((y for y in range(self.H) if self.hut.getpixel((x, y))[3]), default=None) for x in range(self.W)]
        cols = [x for x in range(self.W) if low[x] is not None]
        self.hutkante = [low[x] if low[x] is not None else low[min(cols, key=lambda c: abs(c - x))] for x in range(self.W)]
        self.koerper = {o: self.body(o) for o in getattr(self, 'OUTFITS', OUTFITS)}
        d = f'{T}{self.name}/'; os.makedirs(d, exist_ok=True)
        for f, im in self.koepfe.items(): im.save(f'{d}kopf_{f}.png')
        self.hut.save(d + 'hut_stroh.png')
        for o, ps in self.koerper.items():
            for k, im in ps.items(): im.save(f'{d}{o}_{k}.png')
        return self

    def put(self, c, im, dx=0, dy=0):
        l = self.new(); l.paste(im, (dx, dy)); c.alpha_composite(l)

    def top(self, c, i, haar, hut, K):
        ky, hy = K[(i - 1) % N], K[(i - 2) % N]          # Kopf und Hut schwingen leicht nach
        kopf = self.koepfe[haar]
        if hut:
            self.put(c, self.hut_unten[haar], 0, hy)
            kopf = kopf.copy()                               # Haare oberhalb der Hutkante ausblenden
            for x in range(self.W):
                for y in range(0, min(self.H, self.hutkante[x] + hy - ky + 1)):
                    kopf.putpixel((x, y), (0, 0, 0, 0))
        self.put(c, kopf, 0, ky)
        if hut: self.put(c, self.hut, 0, hy)


class Frontal(View):
    """Vorder- und Rueckansicht: Rumpf und Kopf bleiben fest, Arme und Beine kommen aus
    gezeichneten Schrittstellungen (Kontakt, Passage) und deren Spiegelung."""
    K = [1, 0, -1, 0, 1, 0, -1, 0]
    FOLGE = [('kontakt', False), ('kontakt', False), ('passage', False), ('passage', False),
             ('kontakt', True), ('kontakt', True), ('passage', True), ('passage', True)]

    def body(self, outfit):
        src = self.src[SRC_OUTFIT[outfit]]
        torso = self.cut(src, lambda x, y, p: not self.is_head(x, y) and not self.in_arm(x, y) and
                         (y < self.LEG_TOP or (y == self.LEG_TOP and dark(p))))
        parts = {'torso': extend_up(torso, 2)}
        for pose in ('kontakt', 'passage'):
            ps = load(self.name, f'{outfit}_{pose}')
            arme = self.cut(ps, lambda x, y, p: not self.is_head(x, y) and y < self.LEG_TOP + 3 and self.arm_zone(x, y))
            beine = self.cut(ps, lambda x, y, p: y >= self.LEG_TOP and not (y < self.LEG_TOP + 3 and self.arm_zone(x, y)))
            extend_up(beine, 3, skip=1)
            for k, im in (('arme', arme), ('beine', beine)):
                parts[f'{pose}_{k}'] = im
                m = self.new(); m.paste(im.transpose(Image.FLIP_LEFT_RIGHT), (self.MIRROR_SHIFT, 0))
                parts[f'{pose}_{k}_gespiegelt'] = m
        return parts

    def frame(self, i, outfit, haar, hut):
        ps = self.koerper[outfit]; c = self.new(); by = self.K[i]
        pose, flip = self.FOLGE[i]; sfx = '_gespiegelt' if flip else ''
        self.put(c, ps[f'{pose}_beine{sfx}'])
        self.put(c, ps[f'{pose}_arme{sfx}'], 0, by)
        self.put(c, ps['torso'], 0, by)
        self.top(c, i, haar, hut, self.K)
        return c


class UntenRechts(View):
    """Diagonale nach vorne rechts (die gewaehlte Grundfigur). Bewegung aus Gelenken:
    Huefte und Knie je Bein, Schulter je Arm. Das linke Bein im Bild ist das kameranahe."""
    name = 'unten_rechts'; W, H = 72, 88
    LEG_TOP, SPLIT_X, KNIE_Y = 64, 35, 70
    HUEFTE = {'l': (31, 62), 'r': (41, 62)}
    SCHULTER = {'l': (23, 46), 'r': (49, 46)}
    SCHRITT, KNIEBEUGE, ARMSCHWUNG, TIEFE = 10, 12, 7, 2.4
    HUTFARBEN = {(236, 181, 101), (199, 133, 66), (174, 109, 60), (156, 93, 52), (111, 60, 43)}
    K = [round(1.2 * abs(math.cos(2 * math.pi * i / N))) for i in range(N)]

    def __init__(self):
        self.src = {n: load(self.name, n) for n in ('mit_hut', 'zopf', 'bob', 'latzhose')}
        b, l = self.src['bob'], self.src['latzhose']
        # Kopf = alles ueber den Schultern; im Uebergang nur, was in beiden Outfits gleich ist
        self.HEAD = {(x, y) for y in range(43) for x in range(self.W)
                     if b.getpixel((x, y))[3] and (y <= 37 or near(b.getpixel((x, y)), l.getpixel((x, y))))}

    def is_head(self, x, y): return (x, y) in self.HEAD

    def in_arm(self, x, y):
        if y < 52 or y > 65: return None
        if x <= (26 if y <= 55 else 25): return 'l'
        return 'r' if x >= 46 else None

    def head(self, f):
        s, b = self.src[f], self.src['bob']
        return self.cut(s, lambda x, y, p: self.is_head(x, y) or
                        (f == 'zopf' and x >= 40 and y <= 58 and not near(p, b.getpixel((x, y)))))

    def hat(self):
        s = self.src['mit_hut']
        straw = {(x, y) for y in range(34) for x in range(self.W)
                 if s.getpixel((x, y))[3] and s.getpixel((x, y))[:3] in self.HUTFARBEN}
        im = self.cut(s, lambda x, y, p: (x, y) in straw or (y < 34 and dark(p) and any(
            (x + dx, y + dy) in straw for dx in (-1, 0, 1) for dy in (-1, 0, 1))))
        return fill_holes(im, s)

    def body(self, outfit):
        src = self.src[SRC_OUTFIT[outfit]]
        body = lambda x, y: not self.is_head(x, y)
        torso = self.cut(src, lambda x, y, p: body(x, y) and not self.in_arm(x, y) and
                         (y < self.LEG_TOP or (y == self.LEG_TOP and dark(p))))
        parts = {'torso': extend_up(torso, 2)}
        for side in ('l', 'r'):
            leg = lambda x, y: body(x, y) and not self.in_arm(x, y) and y >= self.LEG_TOP and ((x <= self.SPLIT_X) == (side == 'l'))
            parts['arm_' + side] = extend_up(self.cut(src, lambda x, y, p: body(x, y) and self.in_arm(x, y) == side), 3, skip=2)
            parts['ober_' + side] = extend_up(self.cut(src, lambda x, y, p: leg(x, y) and y <= self.KNIE_Y + 1), 5, skip=1)
            parts['unter_' + side] = self.cut(src, lambda x, y, p: leg(x, y) and y >= self.KNIE_Y)
        return parts

    def leg(self, ps, side, phase, by):
        """Bein mit Huefte und Knie. Vorschwung = Fuss nach rechts unten (zur Kamera), Rueckschwung = links oben."""
        hx, hy = self.HUEFTE[side]; knie0 = (hx, self.KNIE_Y)
        c = math.cos(phase)
        th = self.SCHRITT * c
        bend = self.KNIEBEUGE * max(0.0, -math.sin(phase))
        tief = round(self.TIEFE * c)                              # perspektivische Verkuerzung
        heben = round(4 * max(0.0, -math.sin(phase)))             # Fuss hebt sich beim Vorschwingen
        hip = (hx, hy + by)
        kx, ky = rot_point(knie0, (hx, hy), th)
        knee = (round(kx), round(ky) + by + round(tief / 2) - round(heben / 2))
        o = rotate(ps['ober_' + side], (hx, hy), th, hip)
        u = rotate(ps['unter_' + side], knie0, th - bend, (knee[0], knee[1] + (tief - round(tief / 2)) - (heben - round(heben / 2))))
        l = self.new(); l.alpha_composite(u); l.alpha_composite(o)
        return l

    def frame(self, i, outfit, haar, hut):
        ps = self.koerper[outfit]; c = self.new(); by = self.K[i]; ph = 2 * math.pi * i / N
        a = self.ARMSCHWUNG * math.cos(ph)
        arm = lambda side, deg: rotate(ps['arm_' + side], self.SCHULTER[side], deg, (self.SCHULTER[side][0], self.SCHULTER[side][1] + by))
        c.alpha_composite(self.leg(ps, 'r', ph + math.pi, by))        # kamerafernes Bein zuerst
        c.alpha_composite(self.leg(ps, 'l', ph, by))
        c.alpha_composite(arm('r', a)); c.alpha_composite(arm('l', -a))
        self.put(c, ps['torso'], 0, by)
        self.top(c, i, haar, hut, self.K)
        return c


class Unten(View):
    """Streng frontale Ansicht (Blick zur Kamera). Bewegung aus Gelenken ohne seitlichen Ausschlag:
    Das vordere Bein rueckt tiefer ins Bild, das hintere hoeher; beim Vorschwingen hebt sich der Fuss."""
    name = 'unten'; W, H = 88, 96
    OUTFITS = ('karohemd',)
    LEG_TOP, SPLIT_X, KNIE_Y, ARM_TOP = 75, 46, 79, 62
    TIEFE, HEBEN, ARMWEG = 2, 4, 2
    K = [1, 0, -1, 0, 1, 0, -1, 0]

    def __init__(self): self.src = {n: load(self.name, n) for n in ('mit_hut', 'zopf', 'bob')}
    def is_head(self, x, y): return y <= 47

    def in_arm(self, x, y):
        if y < self.ARM_TOP or y > 76: return None
        if x <= (34 if y <= 64 else 35): return 'l'
        return 'r' if x >= 55 else None

    def head(self, f):
        s, b = self.src[f], self.src['bob']
        return self.cut(s, lambda x, y, p: y <= 47 or (f == 'zopf' and y <= 80 and x >= 48 and not near(p, b.getpixel((x, y)))))

    def hat(self):
        s, z = self.src['mit_hut'], self.src['zopf']
        return fill_holes(self.cut(s, lambda x, y, p: y <= 49 and not near(p, z.getpixel((x, y)))), s)

    def body(self, outfit):
        src = self.src[SRC_OUTFIT[outfit]]
        torso = self.cut(src, lambda x, y, p: not self.is_head(x, y) and not self.in_arm(x, y) and
                         (y < self.LEG_TOP or (y == self.LEG_TOP and dark(p))))
        parts = {'torso': extend_up(torso, 2)}
        for side in ('l', 'r'):
            leg = lambda x, y: not self.in_arm(x, y) and y >= self.LEG_TOP and ((x <= self.SPLIT_X) == (side == 'l'))
            parts['arm_' + side] = extend_up(self.cut(src, lambda x, y, p: self.in_arm(x, y) == side and not (dark(p) and y <= self.ARM_TOP + 1)), 2, skip=1)
            parts['ober_' + side] = extend_up(self.cut(src, lambda x, y, p: leg(x, y) and y <= self.KNIE_Y + 1), 5, skip=1)
            parts['unter_' + side] = self.cut(src, lambda x, y, p: leg(x, y) and y >= self.KNIE_Y)
        return parts

    def frame(self, i, outfit, haar, hut):
        ps = self.koerper[outfit]; c = self.new(); by = self.K[i]; ph = 2 * math.pi * i / N
        for side, phase in (('l', ph), ('r', ph + math.pi)):
            tief = round(self.TIEFE * math.cos(phase))                 # vorn = tiefer im Bild
            heben = round(self.HEBEN * max(0.0, -math.sin(phase)))     # Fuss hebt sich beim Vorschwingen
            self.put(c, ps['unter_' + side], 0, tief - heben)
            self.put(c, ps['ober_' + side], 0, min(tief, 1))
        for side, phase in (('l', ph + math.pi), ('r', ph)):           # Arme gegengleich zu den Beinen
            self.put(c, ps['arm_' + side], 0, by + round(self.ARMWEG * math.cos(phase)))
        self.put(c, ps['torso'], 0, by)
        self.top(c, i, haar, hut, self.K)
        return c


class Hinten(Frontal):
    name = 'hinten'; W, H = 88, 96
    LEG_TOP, SPLIT_X = 75, 45

    def __init__(self): self.src = {n: load('hinten', n) for n in ('mit_hut', 'zopf', 'bob', 'latzhose')}
    def is_head(self, x, y): return y <= 49

    MIRROR_SHIFT = 2

    def in_arm(self, x, y):
        if y < 63 or y > 76: return None
        if x <= (34 if y <= 65 else 35): return 'arm_l'
        return 'arm_r' if x >= (54 if y <= 65 else 55) else None

    def arm_zone(self, x, y): return y >= 61 and (x <= 35 or x >= 55)

    def head(self, f):
        s, b = self.src[f], self.src['bob']
        return self.cut(s, lambda x, y, p: y <= 49 or (f == 'zopf' and y <= 80 and not near(p, b.getpixel((x, y)))))

    def hat(self):
        s, z = self.src['mit_hut'], self.src['zopf']
        return fill_holes(self.cut(s, lambda x, y, p: y <= 50 and not near(p, z.getpixel((x, y)))), s)


class Seite(View):
    """Seitenansicht (Blick nach rechts) mit drehbaren Gelenken: Schulter, Huefte, Knie."""
    name = 'seite'; W, H = 88, 96
    LEG_TOP = 75
    HUEFTE, KNIE, SCHULTER = (44, 73), (44, 80), (43, 55)
    SCHRITT, ARMSCHWUNG, KNIEBEUGE = 24, 20, 38
    K = [round(18 * (1 - math.cos(math.radians(24 * math.cos(2 * math.pi * i / N))))) for i in range(N)]

    def __init__(self):
        self.src = {n: load('seite', n) for n in ('mit_hut', 'zopf', 'bob', 'latzhose', 'ohne_arm', 'latzhose_ohne_arm')}

    def head(self, f):
        s, b = self.src[f], self.src['bob']
        return self.cut(s, lambda x, y, p: y <= 49 or (f == 'zopf' and y <= 80 and x <= 40 and not near(p, b.getpixel((x, y)))))

    def hat(self):
        s, z = self.src['mit_hut'], self.src['zopf']
        return fill_holes(self.cut(s, lambda x, y, p: y <= 50 and not near(p, z.getpixel((x, y)))), s)

    def body(self, outfit):
        full = self.src[SRC_OUTFIT[outfit]]
        bare = self.src['ohne_arm' if outfit == 'karohemd' else 'latzhose_ohne_arm']
        torso = self.cut(bare, lambda x, y, p: 50 <= y < self.LEG_TOP or (y == self.LEG_TOP and dark(p)))
        extend_up(torso, 2)
        # Arm = Aermel-Band aus dem Vollbild + alles, was sich vom armlosen Koerper unterscheidet
        arm = self.cut(full, lambda x, y, p: (38 <= x <= 47 and 53 <= y <= 61) or
                       (60 <= y <= 78 and 34 <= x <= 50 and not near(p, bare.getpixel((x, y)))))
        ober = extend_up(self.cut(bare, lambda x, y, p: self.LEG_TOP <= y <= 80), 5)
        unter = self.cut(bare, lambda x, y, p: y >= 79)
        return {'torso': torso, 'arm': arm, 'oberschenkel': ober, 'unterschenkel': unter}

    def leg(self, ps, phase, by, far):
        th = self.SCHRITT * math.cos(phase)
        bend = self.KNIEBEUGE * max(0.0, -math.sin(phase))       # Knie beugt sich beim Vorschwingen
        hip = (self.HUEFTE[0], self.HUEFTE[1] + by)
        kx, ky = rot_point(self.KNIE, self.HUEFTE, th)
        knee = (round(kx), round(ky) + by)
        o = rotate(ps['oberschenkel'], self.HUEFTE, th, hip)
        u = rotate(ps['unterschenkel'], self.KNIE, th - bend, knee)
        l = self.new(); l.alpha_composite(u); l.alpha_composite(o)
        return shade(l) if far else l

    def frame(self, i, outfit, haar, hut):
        ps = self.koerper[outfit]; c = self.new(); by = self.K[i]; ph = 2 * math.pi * i / N
        sh = (self.SCHULTER[0], self.SCHULTER[1] + by); a = self.ARMSCHWUNG * math.cos(ph)
        c.alpha_composite(shade(rotate(ps['arm'], self.SCHULTER, a, sh)))            # hinterer Arm
        c.alpha_composite(self.leg(ps, ph + math.pi, by, True))                       # hinteres Bein
        c.alpha_composite(self.leg(ps, ph, by, False))
        self.put(c, ps['torso'], 0, by)
        self.top(c, i, haar, hut, self.K)
        c.alpha_composite(rotate(ps['arm'], self.SCHULTER, -a, sh))                   # vorderer Arm
        return c


def render(path, views, rows, cell=(96, 108), scale=3, ms=100):
    """rows: Liste von (outfit, haar, hut); Spalten: unten, unten-rechts, rechts, oben, links, unten-links."""
    V = views; cols = [(V['unten'], False), (V['unten_rechts'], False), (V['seite'], False), (V['hinten'], False), (V['seite'], True), (V['unten_rechts'], True)]
    frames = []
    for i in range(N):
        bg = Image.new('RGBA', (cell[0] * len(cols), cell[1] * len(rows)), (104, 158, 80, 255))
        d = ImageDraw.Draw(bg)
        for y in range(0, bg.height, 32):
            for x in range(0, bg.width, 32):
                if (x // 32 + y // 32) % 2: d.rectangle([x, y, x + 31, y + 31], fill=(98, 150, 76, 255))
        for r, combo in enumerate(rows):
            for n, (v, flip) in enumerate(cols):
                f = v.frame(i, *combo); box = f.getbbox()
                if flip: f = f.transpose(Image.FLIP_LEFT_RIGHT)
                ox = n * cell[0] + (cell[0] - v.W) // 2; oy = r * cell[1] + cell[1] - 8 - v.FEET
                d.ellipse([n * cell[0] + cell[0] // 2 - 15, oy + v.FEET - 5, n * cell[0] + cell[0] // 2 + 15, oy + v.FEET + 3],
                          fill=(70, 116, 58, 255))
                bg.alpha_composite(f, (ox, oy))
        frames.append(bg.convert('RGB').resize((bg.width * scale, bg.height * scale), Image.NEAREST))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0)
    return frames


Unten.FEET, UntenRechts.FEET, Hinten.FEET, Seite.FEET = 92, 82, 92, 92          # Zeile der Fusssohle im jeweiligen Bild

if __name__ == '__main__':
    views = {v.name: v.build() for v in (Unten(), UntenRechts(), Seite(), Hinten())}
    rows = [('karohemd', 'zopf', True), ('karohemd', 'bob', False)]
    fr = render(ROOT + '/docs/vorschau/gliederpuppe-gehen.gif', views, rows[:2])
    chk = os.environ.get('PUPPE_CHECK')
    if chk:
        pick = [0, 1, 2, 3, 5, 6]
        sheet = Image.new('RGB', (fr[0].width // 2 * 3, fr[0].height // 2 * 2))
        for n, i in enumerate(pick):
            sheet.paste(fr[i].resize((fr[0].width // 2, fr[0].height // 2), Image.NEAREST), ((n % 3) * fr[0].width // 2, (n // 3) * fr[0].height // 2))
        sheet.save(chk)
