"""Gliederpuppen-Test.

Zerlegt die deckungsgleichen Quellbilder (unten, unten_links, seite, hinten) in Teile und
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


RICHTUNGEN = [('unten', False), ('unten_links', True), ('seite', False), ('oben_links', True),
              ('hinten', False), ('oben_links', False), ('seite', True), ('unten_links', False)]
ZELLE = (128, 128)             # Zelle im Spritesheet; groesser als die Figur, damit die Sense Platz hat
FUSSZEILE = 100                # Zeile der Fusssohle innerhalb einer Zelle

_sense = Image.open(ROOT + '/game/assets/werkzeug/sense.png').convert('RGBA')
SENSENBLATT = _sense.crop((0, 0, 40, 17))      # Blatt mit Tuelle; der Stiel wird passend zur Haltung gezeichnet
SENSE_ANSATZ = (35, 8)                         # Stelle, an der der Stiel ins Blatt laeuft
SENSE_STIEL = (-14.0, 58.0)                    # Richtung des Stiels in der Vorlage (vom Blatt zum Ende)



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

    # --- Sense: die Haende fuehren den Stiel, das Blatt schwingt ueber den Boden -----------------
    # Je Ansicht in MAEH: vor = Blickrichtung im Bild, fuss = Punkt zwischen den Fuessen,
    # bauch = Stelle vor dem Koerper, an der die Haende den Stiel halten,
    # arme = je Arm das Gelenk (Aermelende bzw. Schulter) und die Mitte des Handschuhs im Teilbild,
    # oben = Arm, der das Stielende haelt (linke Hand der Figur), unten = Arm naeher am Blatt.
    SENSE_RADIUS, SENSE_WINKEL, BODEN = 23.0, 62.0, 0.55

    def by_fuer(self, i, anim):
        return self.K[i] if anim == 'maehen_gehen' else 0

    def maeh_geometrie(self, i, anim):
        m = self.MAEH; fx, fy = m['vor']; lx, ly = fy, -fx                    # links der Figur
        th = math.radians(-self.SENSE_WINKEL * math.sin(2 * math.pi * i / N))
        boden = lambda vx, vy: (vx, vy * self.BODEN)                          # Bodenebene, perspektivisch gestaucht
        bx, by_ = boden(self.SENSE_RADIUS * (fx * math.cos(th) + lx * math.sin(th)),
                        self.SENSE_RADIUS * (fy * math.cos(th) + ly * math.sin(th)))
        blatt = (m['fuss'][0] + bx, m['fuss'][1] + by_ + 2)
        hx, hy = boden(5 * lx * math.sin(th), 5 * ly * math.sin(th))
        halt = (m['bauch'][0] + hx, m['bauch'][1] + hy + self.by_fuer(i, anim))
        d = math.hypot(blatt[0] - halt[0], blatt[1] - halt[1]) or 1.0
        u = ((blatt[0] - halt[0]) / d, (blatt[1] - halt[1]) / d)              # Stielrichtung zum Blatt
        return {'blatt': blatt, 'u': u, 'ende': (halt[0] - u[0] * 5, halt[1] - u[1] * 5),
                'oben': halt, 'unten': (halt[0] + u[0] * 11, halt[1] + u[1] * 11)}

    def arm_an(self, teil, gelenk, hand, ziel):
        """Dreht ein Arm-Teilbild um sein Gelenk zur Zielstelle und schiebt es so nach, dass die Hand
        genau dort liegt (der kleine Rest verschwindet unter dem Aermel)."""
        win = lambda v: math.degrees(math.atan2(v[0], v[1]))
        d0 = (hand[0] - gelenk[0], hand[1] - gelenk[1]); d1 = (ziel[0] - gelenk[0], ziel[1] - gelenk[1])
        l0, l1 = math.hypot(*d0), math.hypot(*d1) or 1.0
        erreicht = (gelenk[0] + d1[0] / l1 * l0, gelenk[1] + d1[1] / l1 * l0)
        nach = (round(gelenk[0] + ziel[0] - erreicht[0]), round(gelenk[1] + ziel[1] - erreicht[1]))
        return rotate(teil, gelenk, win(d1) - win(d0), nach)

    def zell_versatz(self): return ((ZELLE[0] - self.W) // 2, FUSSZEILE - self.FEET)

    def werkzeug_ebene(self, i, anim):
        """Stiel und Sensenblatt in Zellengroesse (groesser als das Figurenbild, weil das Blatt weit ausholt)."""
        c = Image.new('RGBA', ZELLE)
        if i is None or anim == 'gehen': return c
        g = self.maeh_geometrie(i, anim); ox, oy = self.zell_versatz()
        z = lambda p: (p[0] + ox, p[1] + oy)
        d = ImageDraw.Draw(c)
        d.line([z(g['ende']), z(g['blatt'])], fill=(26, 16, 14, 255), width=4)   # Stiel mit dunklem Rand
        d.line([z(g['ende']), z(g['blatt'])], fill=(150, 98, 62, 255), width=2)
        win = lambda v: math.degrees(math.atan2(v[0], v[1]))
        blatt = Image.new('RGBA', ZELLE); blatt.alpha_composite(SENSENBLATT, (40, 40))
        ansatz = (40 + SENSE_ANSATZ[0], 40 + SENSE_ANSATZ[1])
        c.alpha_composite(rotate(blatt, ansatz, win((-g['u'][0], -g['u'][1])) - win(SENSE_STIEL), tuple(round(v) for v in z(g['blatt']))))
        return c

    def in_zelle(self, im):
        c = Image.new('RGBA', ZELLE); c.alpha_composite(im, self.zell_versatz()); return c

    def kopf_ebene(self, i, haar, hut):
        c = self.new(); self.top(c, i, haar, hut, self.K); return c

    def top(self, c, i, haar, hut, K):
        ky, hy = (0, 0) if i is None else (K[(i - 1) % N], K[(i - 2) % N])   # Kopf und Hut schwingen leicht nach
        kopf = self.koepfe[haar]
        if hut:
            self.put(c, self.hut_unten[haar], 0, hy)
            kopf = kopf.copy()                               # Haare oberhalb der Hutkante ausblenden
            for x in range(self.W):
                for y in range(0, min(self.H, self.hutkante[x] + hy - ky + 1)):
                    kopf.putpixel((x, y), (0, 0, 0, 0))
        self.put(c, kopf, 0, ky)
        if hut: self.put(c, self.hut, 0, hy)


class Schreiten(View):
    """Gehen fuer alle Ansichten, in denen die Figur auf die Kamera zu oder von ihr weg laeuft
    (unten, oben und die Diagonalen). Die Beine drehen sich nicht zur Seite, sondern bewegen sich
    in die Tiefe: das vordere Bein rueckt in Laufrichtung, das hintere dagegen; beim Vorschwingen
    hebt sich der Fuss. Unterklassen legen Masken und Laufrichtung fest."""
    TIEFE = 2            # Pixel nach unten fuer das vordere Bein (negativ = Figur laeuft von der Kamera weg)
    SEIT = 0             # Pixel nach rechts fuer das vordere Bein (Diagonalen)
    HEBEN, ARMWEG = 4, 2
    SCHWUNG = 4          # Pixel, um die beide Arme beim Sensenschwung seitlich wandern
    BEINFOLGE = ('l', 'r')          # zuerst gezeichnetes Bein liegt hinten
    K = [1, 0, -1, 0, 1, 0, -1, 0]

    def body(self, outfit):
        src = self.src[SRC_OUTFIT[outfit]]
        free = lambda x, y: not self.is_head(x, y)
        torso = self.cut(src, lambda x, y, p: free(x, y) and not self.in_arm(x, y) and
                         (y < self.LEG_TOP or (y == self.LEG_TOP and dark(p))))
        parts = {'torso': extend_up(torso, 2)}
        for side in ('l', 'r'):
            leg = lambda x, y: free(x, y) and not self.in_arm(x, y) and y >= self.LEG_TOP and ((x <= self.SPLIT_X) == (side == 'l'))
            arm = self.cut(src, lambda x, y, p: free(x, y) and self.in_arm(x, y) == side and not (dark(p) and y <= self.ARM_TOP + 1))
            parts['arm_' + side] = extend_up(arm, 2, skip=1)
            parts['ober_' + side] = extend_up(self.cut(src, lambda x, y, p: leg(x, y) and y <= self.KNIE_Y + 1), 5, skip=1)
            parts['unter_' + side] = self.cut(src, lambda x, y, p: leg(x, y) and y >= self.KNIE_Y)
        return parts

    def frame(self, i, outfit, haar=None, hut=False, kopf=True, anim='gehen'):
        """i = Bild im Zyklus oder None fuer die Ruhepose; kopf=False liefert nur den Koerper.
        anim: 'gehen', 'maehen_gehen' (Beine gehen, Arme schwingen die Sense) oder 'maehen_stand'."""
        ruhe = i is None
        amp = 0 if ruhe or anim == 'maehen_stand' else 1            # Beine
        schwung = 0.0 if ruhe or anim == 'gehen' else math.sin(2 * math.pi * i / N)
        ps = self.koerper[outfit]; c = self.new(); by = amp and self.K[i]; ph = 2 * math.pi * (i or 0) / N
        phase = {'l': ph, 'r': ph + math.pi}
        for side in self.BEINFOLGE:
            co = amp * math.cos(phase[side])
            tief, seit = round(self.TIEFE * co), round(self.SEIT * co)
            heben = round(amp * self.HEBEN * max(0.0, -math.sin(phase[side])))     # Fuss hebt sich beim Vorschwingen
            unter = (ps['unter_' + side], seit, tief - heben)
            ober = (ps['ober_' + side], round(seit / 2), max(-1, min(1, tief)))
            # von hinten gesehen klappt der Unterschenkel vor den Oberschenkel, von vorn dahinter
            for part in ((ober, unter) if self.TIEFE < 0 else (unter, ober)): self.put(c, *part)
        for side in ('l', 'r'):                                              # Arme gegengleich zu den Beinen
            if anim == 'gehen' or ruhe:
                co = amp * math.cos(phase[side] + math.pi)
                self.put(c, ps['arm_' + side], round(self.SEIT * co / 2), by + round(self.ARMWEG * (1 if self.TIEFE > 0 else -1) * co))
            # beim Maehen liegen die Arme in der Haende-Ebene (siehe haende_ebene)
        self.put(c, ps['torso'], round(schwung * 0.9), by)                   # Oberkoerper dreht leicht mit
        if kopf: self.top(c, i if amp else None, haar, hut, self.K)
        return c


class _SchreitenHaende:
    pass


def _schreiten_haende(self, i, outfit, anim):
    """Beide Unterarme mit Handschuhen, so gedreht, dass die Haende am Stiel liegen."""
    c = self.new()
    if i is None or anim == 'gehen': return self.in_zelle(c)
    g = self.maeh_geometrie(i, anim); ps = self.koerper[outfit]; m = self.MAEH
    for side, griff in ((m['oben'], 'oben'), (m['unten'], 'unten')):
        a = m['arme'][side]
        c.alpha_composite(self.arm_an(ps['arm_' + side], a['gelenk'], a['hand'], g[griff]))
    return self.in_zelle(c)


Schreiten.haende_ebene = _schreiten_haende


class Unten(Schreiten):
    """Streng frontale Ansicht (Blick zur Kamera)."""
    name = 'unten'; W, H = 88, 96
    MAEH = {'vor': (0.0, 1.0), 'fuss': (46, 91), 'bauch': (46, 67), 'oben': 'r', 'unten': 'l',
            'arme': {'l': {'gelenk': (33, 61), 'hand': (31, 70)}, 'r': {'gelenk': (57, 61), 'hand': (58, 70)}}}
    OUTFITS = ('karohemd',)
    LEG_TOP, SPLIT_X, KNIE_Y, ARM_TOP = 75, 46, 79, 62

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


class UntenLinks(Schreiten):
    """Diagonale nach vorne links (die gewaehlte Grundfigur schaut nach links unten).
    Das rechte Bein im Bild ist das kameranahe und liegt vorn."""
    name = 'unten_links'; W, H = 72, 88
    MAEH = {'vor': (-0.7, 0.7), 'fuss': (35, 81), 'bauch': (32, 57), 'oben': 'r', 'unten': 'l',
            'arme': {'l': {'gelenk': (24, 51), 'hand': (22, 60)}, 'r': {'gelenk': (48, 51), 'hand': (49, 60)}}}
    LEG_TOP, SPLIT_X, KNIE_Y, ARM_TOP = 64, 35, 70, 52
    TIEFE, SEIT = 2, -1.6
    BEINFOLGE = ('l', 'r')
    HUTFARBEN = {(236, 181, 101), (199, 133, 66), (174, 109, 60), (156, 93, 52), (111, 60, 43)}

    def __init__(self):
        self.src = {n: load(self.name, n) for n in ('mit_hut', 'zopf', 'bob', 'latzhose')}
        b, l = self.src['bob'], self.src['latzhose']
        # Kopf = alles ueber den Schultern; im Uebergang nur, was in beiden Outfits gleich ist
        self.HEAD = {(x, y) for y in range(43) for x in range(self.W)
                     if b.getpixel((x, y))[3] and (y <= 37 or near(b.getpixel((x, y)), l.getpixel((x, y))))}

    def is_head(self, x, y): return (x, y) in self.HEAD

    def in_arm(self, x, y):
        if y < self.ARM_TOP or y > 65: return None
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


class Hinten(Schreiten):
    """Rueckansicht: die Figur laeuft von der Kamera weg, das vordere Bein rueckt nach oben."""
    name = 'hinten'; W, H = 88, 96
    MAEH = {'vor': (0.0, -1.0), 'fuss': (45, 91), 'bauch': (45, 60), 'oben': 'l', 'unten': 'r',
            'arme': {'l': {'gelenk': (33, 62), 'hand': (31, 70)}, 'r': {'gelenk': (56, 62), 'hand': (58, 70)}}}
    LEG_TOP, SPLIT_X, KNIE_Y, ARM_TOP = 75, 45, 79, 63
    TIEFE = -2

    def __init__(self): self.src = {n: load('hinten', n) for n in ('mit_hut', 'zopf', 'bob', 'latzhose')}
    def is_head(self, x, y): return y <= 49

    def in_arm(self, x, y):
        if y < self.ARM_TOP or y > 76: return None
        if x <= (34 if y <= 65 else 35): return 'l'
        return 'r' if x >= (54 if y <= 65 else 55) else None

    def head(self, f):
        s, b = self.src[f], self.src['bob']
        return self.cut(s, lambda x, y, p: y <= 49 or (f == 'zopf' and y <= 80 and not near(p, b.getpixel((x, y)))))

    def hat(self):
        s, z = self.src['mit_hut'], self.src['zopf']
        return fill_holes(self.cut(s, lambda x, y, p: y <= 50 and not near(p, z.getpixel((x, y)))), s)


class ObenLinks(Schreiten):
    """Diagonale nach hinten links: die Figur laeuft von der Kamera weg nach links oben.
    Das linke Bein im Bild ist das kameranahe und liegt vorn."""
    name = 'oben_links'; W, H = 88, 96
    MAEH = {'vor': (-0.7, -0.7), 'fuss': (44, 91), 'bauch': (40, 60), 'oben': 'l', 'unten': 'r',
            'arme': {'l': {'gelenk': (33, 62), 'hand': (31, 70)}, 'r': {'gelenk': (55, 62), 'hand': (56, 70)}}}
    OUTFITS = ('karohemd',)
    LEG_TOP, SPLIT_X, KNIE_Y, ARM_TOP = 75, 44, 79, 63
    TIEFE, SEIT = -2, -1.6
    BEINFOLGE = ('r', 'l')

    def __init__(self): self.src = {n: load(self.name, n) for n in ('mit_hut', 'zopf', 'bob')}
    def is_head(self, x, y): return y <= 48

    def in_arm(self, x, y):
        if y < self.ARM_TOP or y > 76: return None
        if x <= (35 if y <= 66 else 34): return 'l'
        return 'r' if x >= 54 else None

    def head(self, f):
        s, b = self.src[f], self.src['bob']
        return self.cut(s, lambda x, y, p: y <= 48 or (f == 'zopf' and y <= 80 and not near(p, b.getpixel((x, y)))))

    def hat(self):
        s, z = self.src['mit_hut'], self.src['zopf']
        return fill_holes(self.cut(s, lambda x, y, p: y <= 50 and not near(p, z.getpixel((x, y)))), s)


class Seite(View):
    """Seitenansicht (Blick nach rechts) mit drehbaren Gelenken: Schulter, Huefte, Knie."""
    name = 'seite'; W, H = 88, 96
    MAEH = {'vor': (1.0, 0.0), 'fuss': (44, 91), 'bauch': (52, 66),
            'arme': {'arm': {'gelenk': (43, 55), 'hand': (43, 71)}}}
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

    def leg(self, ps, phase, by, far, amp=1):
        th = amp * self.SCHRITT * math.cos(phase)
        bend = amp * self.KNIEBEUGE * max(0.0, -math.sin(phase))       # Knie beugt sich beim Vorschwingen
        hip = (self.HUEFTE[0], self.HUEFTE[1] + by)
        kx, ky = rot_point(self.KNIE, self.HUEFTE, th)
        knee = (round(kx), round(ky) + by)
        o = rotate(ps['oberschenkel'], self.HUEFTE, th, hip)
        u = rotate(ps['unterschenkel'], self.KNIE, th - bend, knee)
        l = self.new(); l.alpha_composite(u); l.alpha_composite(o)
        return shade(l) if far else l

    def frame(self, i, outfit, haar=None, hut=False, kopf=True, anim='gehen'):
        ruhe = i is None
        amp = 0 if ruhe or anim == 'maehen_stand' else 1
        ps = self.koerper[outfit]; c = self.new(); by = amp and self.K[i]; ph = 2 * math.pi * (i or 0) / N
        sh = (self.SCHULTER[0], self.SCHULTER[1] + by)
        maehen = not (anim == 'gehen' or ruhe)
        a = self.MAEH['arme']['arm']
        if maehen:
            g = self.maeh_geometrie(i, anim)
            fern = self.arm_an(ps['arm'], a['gelenk'], a['hand'], g['oben'])   # linke Hand am Stielende
        else:
            vorn = -amp * self.ARMSCHWUNG * math.cos(ph)                       # Arme gegengleich
            fern = rotate(ps['arm'], self.SCHULTER, -vorn, sh)
        c.alpha_composite(shade(fern))                                                # hinterer Arm
        c.alpha_composite(self.leg(ps, ph + math.pi, by, True, amp))                  # hinteres Bein
        c.alpha_composite(self.leg(ps, ph, by, False, amp))
        self.put(c, ps['torso'], 0, by)
        if kopf: self.top(c, i if amp else None, haar, hut, self.K)
        if not maehen: c.alpha_composite(rotate(ps['arm'], self.SCHULTER, vorn, sh))  # vorderer Arm
        return c

    def haende_ebene(self, i, outfit, anim):
        """Der kameranahe Arm liegt vor dem Stiel und greift ihn weiter unten."""
        c = self.new()
        if i is None or anim == 'gehen': return self.in_zelle(c)
        g = self.maeh_geometrie(i, anim); a = self.MAEH['arme']['arm']
        c.alpha_composite(self.arm_an(self.koerper[outfit]['arm'], a['gelenk'], a['hand'], g['unten']))
        return self.in_zelle(c)


def render(path, views, rows, cell=(96, 108), scale=3, ms=100):
    """rows: Liste von (outfit, haar, hut); Spalten: unten, unten-rechts, rechts, oben, links, unten-links."""
    V = views; cols = [(V['unten'], False), (V['unten_links'], True), (V['seite'], False), (V['hinten'], False), (V['seite'], True), (V['unten_links'], False)]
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


Unten.FEET, UntenLinks.FEET, Hinten.FEET, Seite.FEET, ObenLinks.FEET = 92, 82, 92, 92, 92   # Zeile der Fusssohle


def render_kompass(path, V, combo, cell=(96, 108), scale=4, ms=100):
    """Alle 8 Richtungen als 3x3-Kompass: oben = von der Kamera weg, unten = zur Kamera."""
    grid = {(1, 2): (V['unten'], False), (2, 2): (V['unten_links'], True), (2, 1): (V['seite'], False),
            (2, 0): (V['oben_links'], True), (1, 0): (V['hinten'], False), (0, 0): (V['oben_links'], False),
            (0, 1): (V['seite'], True), (0, 2): (V['unten_links'], False)}
    frames = []
    for i in range(N):
        bg = Image.new('RGBA', (cell[0] * 3, cell[1] * 3), (104, 158, 80, 255)); d = ImageDraw.Draw(bg)
        for y in range(0, bg.height, 32):
            for x in range(0, bg.width, 32):
                if (x // 32 + y // 32) % 2: d.rectangle([x, y, x + 31, y + 31], fill=(98, 150, 76, 255))
        for (gx, gy), (v, flip) in grid.items():
            f = v.frame(i, *combo)
            if flip: f = f.transpose(Image.FLIP_LEFT_RIGHT)
            ox = gx * cell[0] + (cell[0] - v.W) // 2; oy = gy * cell[1] + cell[1] - 8 - v.FEET
            cx = gx * cell[0] + cell[0] // 2
            d.ellipse([cx - 15, oy + v.FEET - 5, cx + 15, oy + v.FEET + 3], fill=(70, 116, 58, 255))
            bg.alpha_composite(f, (ox, oy))
        frames.append(bg.convert('RGB').resize((bg.width * scale, bg.height * scale), Image.NEAREST))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0)
    return frames


ANIMATIONEN = ['gehen', 'maehen_gehen', 'maehen_stand']       # je 8 Spalten nach der Ruhepose


def export_sheets(V, out):
    """Spritesheets fuer Godot: je Ebene ein Blatt, Zeilen = 8 Richtungen (unten, dann gegen den
    Uhrzeigersinn ueber rechts), Spalte 0 = Ruhepose, danach je 8 Spalten pro Animation
    (siehe ANIMATIONEN). Ebenen von unten nach oben: Koerper, Werkzeug, Haende, Kopf - so liegen
    die Haende ueber dem Stiel, und Outfit, Frisur, Hut und Werkzeug lassen sich einzeln tauschen.
    Blickt die Figur von der Kamera weg, zeichnet das Spiel Werkzeug und Haende unter dem Koerper."""
    os.makedirs(out, exist_ok=True)
    spalten = [(None, 'gehen')] + [(i, a) for a in ANIMATIONEN for i in range(N)]
    def sheet(fn):
        im = Image.new('RGBA', (ZELLE[0] * len(spalten), ZELLE[1] * len(RICHTUNGEN)))
        for r, (name, flip) in enumerate(RICHTUNGEN):
            v = V[name]
            for col, (i, anim) in enumerate(spalten):
                f = fn(v, i, anim)
                if f.size != ZELLE: f = v.in_zelle(f)
                if flip: f = f.transpose(Image.FLIP_LEFT_RIGHT)
                im.alpha_composite(f, (col * ZELLE[0], r * ZELLE[1]))
        return im
    outfits = [o for o in OUTFITS if all(o in v.koerper for v in V.values())]
    for o in outfits:
        sheet(lambda v, i, a: v.frame(i, o, kopf=False, anim=a)).save(f'{out}koerper_{o}.png')
        sheet(lambda v, i, a: v.haende_ebene(i, o, a)).save(f'{out}haende_{o}.png')
    sheet(lambda v, i, a: v.werkzeug_ebene(i, a)).save(f'{out}werkzeug_sense.png')
    for f in FRISUREN:
        # der Kopf wippt nur mit, wenn die Beine gehen
        kopf = lambda v, i, a, hut: v.kopf_ebene(None if a == 'maehen_stand' else i, f, hut)
        sheet(lambda v, i, a: kopf(v, i, a, False)).save(f'{out}kopf_{f}.png')
        sheet(lambda v, i, a: kopf(v, i, a, True)).save(f'{out}kopf_{f}_strohhut.png')
    return outfits


if __name__ == '__main__':
    views = {v.name: v.build() for v in (Unten(), UntenLinks(), Seite(), Hinten(), ObenLinks())}
    render_kompass(ROOT + '/docs/vorschau/gehen-8-richtungen.gif', views, ('karohemd', 'zopf', True))
    render(ROOT + '/docs/vorschau/gliederpuppe-gehen.gif', views, [('karohemd', 'zopf', True), ('karohemd', 'bob', False)])
    print('Godot-Sheets:', export_sheets(views, ROOT + '/game/assets/character/puppe/sheets/'))
