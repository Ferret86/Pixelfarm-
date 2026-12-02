"""Gliederpuppen-Test.

Zerlegt die deckungsgleichen Quellbilder (unten, unten_links, seite, hinten) in Teile und
rendert eine Geh-Animation mit tauschbaren Frisuren, Outfits und Hut.
Aufruf: python3 tools/puppe_test.py
"""
from PIL import Image, ImageDraw
import json, math, os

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
ZELLE = (176, 144)             # Zelle im Spritesheet; viel groesser als die Figur, weil die Sense weit ausholt
FUSSZEILE = 104                # Zeile der Fusssohle innerhalb einer Zelle
STAND_ANIMATIONEN = ('maehen_stand', 'graben', 'saeen', 'giessen')   # Beine und Kopf bleiben ruhig

GIESSKANNE = Image.open(ROOT + '/game/assets/werkzeug/giesskanne.png').convert('RGBA')
KANNE_GRIFF = (6, 9)               # hier fasst die Hand den Henkel
KANNE_TUELLE = (30, 5)             # hier tritt das Wasser aus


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

    # --- Sense ------------------------------------------------------------------------------------
    # Vorbild ist das echte Maehen: Die linke Hand haelt den oberen Griff am Stielende, die rechte den
    # unteren Griff. Das Blatt liegt flach am Boden und zeigt nach links. Der Schnitt ist ein weiter
    # Bogen von rechts nach links um den Koerper (Bilder 0-4); danach wird die Sense leicht angehoben
    # nach rechts zurueckgefuehrt (Bilder 5-7). Gerechnet wird in einem einfachen Raummodell
    # (seitlich, vorwaerts, Hoehe in Pixeln relativ zur Figur), das um die Koerperachse gedreht und
    # dann schraeg von oben auf den Bildschirm abgebildet wird.
    SENSE_DREHUNG = [55, 25, -10, -42, -55, -30, 8, 40]     # Grad; + = zur rechten Seite der Figur
    SENSE_HUB = [0, 0, 0, 0, 1, 4, 5, 3]                    # Blatt beim Zurueckfuehren angehoben
    SENSE_SCHNEIDET = [False, True, True, True, True, False, False, False]
    # Punkte im Sensen-Modell: (seitlich: + = rechts der Figur, vorwaerts, Hoehe)
    S_LINKS, S_RECHTS = (-6.0, 5.0, 22.0), (9.0, 9.0, 23.0)     # Haende
    S_FERSE = (20.0, 40.0, 0.0)                                  # Stiel trifft das Blatt
    S_SPITZE = (-10.0, 46.0, 0.0)                                # Blattspitze, zeigt nach links
    BODEN = 0.55                                                 # Stauchung der Bodenebene im Bild

    # --- Spaten: Umgraben ------------------------------------------------------------------------
    # Ansetzen, mit dem Fuss eintreten, Stiel nach hinten hebeln, Scholle anheben, zur Seite wenden.
    # Je Bild: Blattspitze und Stielende im Raummodell (seitlich, vorwaerts, Hoehe); negative Hoehe
    # heisst, das Blatt steckt im Boden. Die rechte Hand haelt den Griff oben, die linke fuehrt den Stiel.
    SPATEN = [((2, 14, 8), (1, 6, 46)), ((2, 15, 0), (1, 8, 42)), ((2, 15, -6), (1, 9, 36)),
              ((2, 15, -6), (1, 0, 31)), ((3, 17, 5), (1, 3, 36)), ((13, 14, 7), (2, 4, 36)),
              ((13, 14, 3), (2, 5, 38)), ((5, 14, 7), (1, 6, 44))]
    SPATEN_SCHOLLE = [0, 0, 0, 0, 1, 1, 2, 0]              # 1 = Scholle auf dem Blatt, 2 = faellt herunter
    SPATEN_IN_KNIEN = [0, 1, 2, 1, 0, 0, 0, 0]
    SPATEN_STICHT = 3                                       # in diesem Bild wird der Boden gewendet
    SPATEN_BLATT = 12.0                                     # Laenge des Blatts

    def by_fuer(self, i, anim):
        if anim == 'maehen_gehen': return self.K[i]
        if anim == 'graben': return self.SPATEN_IN_KNIEN[i]
        if anim == 'saeen': return self.SAEEN_IN_KNIEN[i]
        if anim == 'giessen': return 0
        return 1                                                             # Maehen im Stand: leicht in den Knien

    def abbild(self, drehung, by):
        """Liefert eine Funktion Modellpunkt -> (Bildpunkt, Tiefe); Tiefe > 0 = naeher an der Kamera."""
        fx, fy = self.MAEH['vor']; rx, ry = -fy, fx                           # rechts der Figur
        ph = math.radians(drehung); c, sn = math.cos(ph), math.sin(ph)
        fuss = self.MAEH['fuss']
        def ab(p, hub=0.0):
            sx, d = p[0] * c + p[1] * sn, -p[0] * sn + p[1] * c               # Drehung um die Koerperachse
            gx, gy = rx * sx + fx * d, ry * sx + fy * d                       # auf den Boden gelegt
            hoch = p[2] + hub + (0 if p[2] <= 0 else -by)                     # Haende federn mit dem Koerper
            return (fuss[0] + gx, fuss[1] + gy * self.BODEN - hoch), gy
        return ab

    def sense_abbild(self, i, anim): return self.abbild(self.SENSE_DREHUNG[i], self.by_fuer(i, anim))

    def sense_punkte(self, i, anim):
        ab = self.sense_abbild(i, anim); hub = self.SENSE_HUB[i]
        L, tl = ab(self.S_LINKS); R, tr = ab(self.S_RECHTS)
        B, tb = ab(self.S_FERSE, hub); T, tt = ab(self.S_SPITZE, hub)
        E = (L[0] + (L[0] - R[0]) * 0.3, L[1] + (L[1] - R[1]) * 0.3)          # Stielende ueber der linken Hand
        # Blatt als gebogene, zur Spitze schmaler werdende Flaeche in der Bodenebene
        aussen, innen = [], []
        for k in range(9):
            t = k / 8.0
            m = [self.S_FERSE[j] + (self.S_SPITZE[j] - self.S_FERSE[j]) * t for j in range(3)]
            m[1] += 5.0 * math.sin(math.pi * t)                               # Woelbung nach vorn
            w = 4.2 * (1 - t) ** 0.7 + 0.6
            aussen.append(ab((m[0], m[1] + w, 0.0), hub)[0]); innen.append(ab((m[0], m[1] - w, 0.0), hub)[0])
        return {'L': L, 'R': R, 'B': B, 'T': T, 'E': E, 'tiefe': {'L': tl, 'R': tr, 'B': tb},
                'blatt': aussen + innen[::-1], 'grat': aussen}

    def spaten_punkte(self, i, anim):
        ab = self.abbild(0.0, self.by_fuer(i, anim))
        spitze, ende = self.SPATEN[i]
        mix = lambda t: tuple(ende[j] + (spitze[j] - ende[j]) * t for j in range(3))
        laenge = math.dist(spitze, ende)
        blatt_ab = 1.0 - self.SPATEN_BLATT / laenge                           # hier beginnt das Blatt
        boden = 1.0 if spitze[2] >= 0 else ende[2] / (ende[2] - spitze[2])    # was im Boden steckt, bleibt unsichtbar
        R, tr = ab(mix(0.04)); L, tl = ab(mix(0.5))
        E, _ = ab(ende); A, ta = ab(mix(blatt_ab)); S, _ = ab(mix(min(1.0, boden)))
        quer = (S[1] - A[1], A[0] - S[0]); n = math.hypot(*quer) or 1.0      # quer zum Stiel, fuer die Blattbreite
        q = (quer[0] / n * 3.6, quer[1] / n * 3.6)
        blatt = [(A[0] + q[0], A[1] + q[1]), (S[0] + q[0] * 0.8, S[1] + q[1] * 0.8),
                 (S[0] - q[0] * 0.8, S[1] - q[1] * 0.8), (A[0] - q[0], A[1] - q[1])]
        return {'L': L, 'R': R, 'E': E, 'A': A, 'S': S, 'blatt': blatt, 'griff': q,
                'sichtbar': boden > blatt_ab + 0.02, 'scholle': self.SPATEN_SCHOLLE[i],
                'tiefe': {'L': tl, 'R': tr, 'A': ta}}

    # --- Saeen und Giessen: die rechte Hand arbeitet, die linke haengt ruhig -------------------------
    HAND_SAEEN = [(8, 6, 22), (8, 10, 24), (7, 14, 24), (6, 16, 21), (6, 16, 19), (6, 16, 21), (7, 12, 24), (8, 8, 23)]
    HAND_GIESSEN = (8, 12, 25)
    KANNE_NEIGUNG = [0, 12, 28, 34, 34, 34, 20, 6]          # Grad, Tuelle nach unten
    SAEEN_IN_KNIEN = [0, 0, 1, 2, 2, 1, 0, 0]

    def hand_punkte(self, i, anim):
        ab = self.abbild(0.0, self.by_fuer(i, anim))
        R, tr = ab(self.HAND_SAEEN[i] if anim == 'saeen' else self.HAND_GIESSEN)
        links = self.MAEH['arme'][self.MAEH.get('links', 'arm')]['hand']      # linke Hand bleibt in Ruhe
        vorn = self.MAEH['vor'][1] >= 0 and 'links' in self.MAEH
        return {'R': R, 'L': links, 'tiefe': {'R': tr, 'L': 1.0 if vorn else -5.0}}

    def werkzeug_punkte(self, i, anim):
        if anim == 'graben': return self.spaten_punkte(i, anim)
        if anim in ('saeen', 'giessen'): return self.hand_punkte(i, anim)
        return self.sense_punkte(i, anim)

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

    def werkzeug_ebenen(self, i, anim):
        """Werkzeug in zwei Ebenen (hinter und vor dem Koerper), je nachdem wo seine Teile gerade liegen."""
        ebenen = {'hinten': Image.new('RGBA', ZELLE), 'vorn': Image.new('RGBA', ZELLE)}
        if i is None or anim == 'gehen': return ebenen
        g = self.werkzeug_punkte(i, anim); ox, oy = self.zell_versatz()
        z = lambda p: (p[0] + ox, p[1] + oy)
        wo = lambda t: 'vorn' if t >= -1.0 else 'hinten'
        def stiel(d, pts):
            d.line([z(q) for q in pts], fill=(26, 16, 14, 255), width=4, joint='curve')
            d.line([z(q) for q in pts], fill=(150, 98, 62, 255), width=2, joint='curve')
        stahl, stahl_rand, glanz = (196, 204, 214, 255), (30, 30, 40, 255), (238, 242, 246, 255)
        if anim == 'saeen':                                                   # Saatkoerner rieseln aus der Hand
            d = ImageDraw.Draw(ebenen[wo(g['tiefe']['R'])])
            if 3 <= i <= 5:
                hx, hy = z(g['R'])
                for k, (dx, dy) in enumerate([(-2, 5), (1, 8), (3, 4), (-1, 11), (2, 13)]):
                    d.point((hx + dx, hy + dy + (i - 3) * 3 + k % 2), fill=(232, 208, 150, 255))
            return ebenen
        if anim == 'giessen':                                                 # Kanne an der rechten Hand, geneigt
            nach_links = self.MAEH['vor'][0] < 0
            kanne = GIESSKANNE.transpose(Image.FLIP_LEFT_RIGHT) if nach_links else GIESSKANNE
            griff = (kanne.width - 1 - KANNE_GRIFF[0], KANNE_GRIFF[1]) if nach_links else KANNE_GRIFF
            tuelle = (kanne.width - 1 - KANNE_TUELLE[0], KANNE_TUELLE[1]) if nach_links else KANNE_TUELLE
            neigung = self.KANNE_NEIGUNG[i] * (1 if nach_links else -1)
            gross = Image.new('RGBA', ZELLE); gross.alpha_composite(kanne, (60, 60))
            hand = tuple(round(v) for v in z(g['R']))
            ebene = ebenen[wo(g['tiefe']['R'])]
            ebene.alpha_composite(rotate(gross, (60 + griff[0], 60 + griff[1]), neigung, hand))
            if self.KANNE_NEIGUNG[i] >= 25:                                   # Wasserstrahl aus der Tuelle
                tx, ty = tuelle[0] - griff[0], tuelle[1] - griff[1]
                c, sn = math.cos(math.radians(neigung)), math.sin(math.radians(neigung))
                sx, sy = hand[0] + tx * c + ty * sn, hand[1] - tx * sn + ty * c   # gedrehte Tuellenspitze
                d = ImageDraw.Draw(ebene); richtung = -1 if nach_links else 1
                boden = z(self.MAEH['fuss'])[1] + 8
                for k in range(0, int(boden - sy), 3):
                    for versatz in (-2, 0, 2):
                        x = sx + richtung * (2 + k * 0.28) + versatz + ((k + i) % 2)
                        d.point((x, sy + k + abs(versatz)), fill=(150, 205, 240, 255) if (k + versatz + i) % 2 else (215, 238, 252, 255))
            return ebenen
        if anim == 'graben':
            d = ImageDraw.Draw(ebenen[wo(g['tiefe']['A'])])
            stiel(d, [g['E'], g['A']])
            q = g['griff']                                                    # Quergriff am Stielende
            stiel(d, [(g['E'][0] - q[0] * 0.8, g['E'][1] - q[1] * 0.8), (g['E'][0] + q[0] * 0.8, g['E'][1] + q[1] * 0.8)])
            if g['sichtbar']:
                d.polygon([z(q) for q in g['blatt']], fill=stahl, outline=stahl_rand)
                d.line([z(g['A']), z(g['S'])], fill=glanz, width=1)
            if g['scholle']:                                                  # Erdscholle auf dem Blatt bzw. im Fall
                cx, cy = z(g['S']); cy += 5 if g['scholle'] == 2 else -3
                d.ellipse([cx - 5, cy - 4, cx + 5, cy + 3], fill=(96, 62, 40, 255), outline=(40, 24, 18, 255))
                d.point([(cx - 2, cy - 2), (cx + 1, cy - 1), (cx + 3, cy)], fill=(138, 92, 58, 255))
            return ebenen
        d = ImageDraw.Draw(ebenen[wo(g['tiefe']['B'])])                       # unteres Stielstueck und Sensenblatt
        stiel(d, [g['R'], g['B']])
        d.polygon([z(q) for q in g['blatt']], fill=stahl, outline=stahl_rand)
        d.line([z(q) for q in g['grat'][1:-1]], fill=glanz, width=1)
        d = ImageDraw.Draw(ebenen[wo((g['tiefe']['L'] + g['tiefe']['R']) / 2)])  # Stielstueck zwischen den Haenden
        stiel(d, [g['E'], g['L'], g['R']])
        return ebenen

    def haende_ebenen(self, i, outfit, anim):
        """Beide Arme in zwei Ebenen (hinter und vor dem Koerper); die Haende liegen am Stiel."""
        ebenen = {'hinten': self.new(), 'vorn': self.new()}
        if i is not None and anim != 'gehen':
            g = self.werkzeug_punkte(i, anim)
            for griff, (teil, gelenk, hand, dunkel) in self.sensen_arme(outfit).items():
                arm = self.arm_an(teil, gelenk, hand, g[griff])
                ebenen['vorn' if g['tiefe'][griff] >= -1.0 else 'hinten'].alpha_composite(shade(arm) if dunkel else arm)
        return {k: self.in_zelle(v) for k, v in ebenen.items()}

    def spaten_stich(self):
        """Stelle am Boden, an der der Spaten sticht, relativ zu den Fuessen (fuer das Spiel)."""
        ab = self.abbild(0.0, 0); f = self.MAEH['fuss']; t = self.SPATEN[self.SPATEN_STICHT][0]
        (x, y), _ = ab((t[0], t[1] + 4, 0.0))
        return (round(x - f[0], 1), round(y - f[1], 1))

    def sense_schwerpunkt(self, i):
        """Mitte des Blatts am Boden relativ zu den Fuessen (fuer das Maehen im Spiel)."""
        ab = self.sense_abbild(i, 'maehen_stand'); f = self.MAEH['fuss']
        m = [(self.S_FERSE[j] + self.S_SPITZE[j]) / 2 for j in range(3)]
        (x, y), _ = ab(m)
        return (round(x - f[0], 1), round(y - f[1], 1))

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
        amp = 0 if ruhe or anim in STAND_ANIMATIONEN else 1          # Beine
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
        dreh = 0
        if not (anim == 'gehen' or ruhe):                                    # Oberkoerper dreht mit dem Schwung
            by = self.by_fuer(i, anim)
            if anim.startswith('maehen'):
                rx = -self.MAEH['vor'][1]
                dreh = round(1.6 * rx * math.sin(math.radians(self.SENSE_DREHUNG[i])))
        self.put(c, ps['torso'], dreh, by)
        if kopf: self.top(c, i if amp else None, haar, hut, self.K)
        return c


def _schreiten_arme(self, outfit):
    ps = self.koerper[outfit]; m = self.MAEH
    def arm(seite):
        a = m['arme'][seite]
        return (ps['arm_' + seite], a['gelenk'], a['hand'], False)
    return {'L': arm(m['links']), 'R': arm(m['rechts'])}


Schreiten.sensen_arme = _schreiten_arme


class Unten(Schreiten):
    """Streng frontale Ansicht (Blick zur Kamera)."""
    name = 'unten'; W, H = 88, 96
    MAEH = {'vor': (0.0, 1.0), 'fuss': (46, 91), 'bauch': (46, 67), 'links': 'r', 'rechts': 'l',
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
    MAEH = {'vor': (-0.7, 0.7), 'fuss': (35, 81), 'bauch': (32, 57), 'links': 'r', 'rechts': 'l',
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
    MAEH = {'vor': (0.0, -1.0), 'fuss': (45, 91), 'bauch': (45, 60), 'links': 'l', 'rechts': 'r',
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
    MAEH = {'vor': (-0.7, -0.7), 'fuss': (44, 91), 'bauch': (40, 60), 'links': 'l', 'rechts': 'r',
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
        amp = 0 if ruhe or anim in STAND_ANIMATIONEN else 1
        ps = self.koerper[outfit]; c = self.new(); by = amp and self.K[i]; ph = 2 * math.pi * (i or 0) / N
        sh = (self.SCHULTER[0], self.SCHULTER[1] + by)
        maehen = not (anim == 'gehen' or ruhe)
        if maehen: by = self.by_fuer(i, anim)                                  # Arme liegen in den Haende-Ebenen
        else:
            vorn = -amp * self.ARMSCHWUNG * math.cos(ph)                       # Arme gegengleich
            c.alpha_composite(shade(rotate(ps['arm'], self.SCHULTER, -vorn, sh)))     # hinterer Arm
        c.alpha_composite(self.leg(ps, ph + math.pi, by, True, amp))                  # hinteres Bein
        c.alpha_composite(self.leg(ps, ph, by, False, amp))
        self.put(c, ps['torso'], 0, by)
        if kopf: self.top(c, i if amp else None, haar, hut, self.K)
        if not maehen: c.alpha_composite(rotate(ps['arm'], self.SCHULTER, vorn, sh))  # vorderer Arm
        return c

    def sensen_arme(self, outfit):
        # Blick nach rechts: der kameranahe Arm ist der rechte (unterer Griff), der ferne der linke
        a = self.MAEH['arme']['arm']; teil = self.koerper[outfit]['arm']
        return {'L': (teil, a['gelenk'], a['hand'], True), 'R': (teil, a['gelenk'], a['hand'], False)}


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


ANIMATIONEN = ['gehen', 'maehen_gehen', 'maehen_stand', 'graben', 'saeen', 'giessen']   # je 8 Spalten nach der Ruhepose
WERKZEUGE = {'sense': ['maehen_gehen', 'maehen_stand'], 'spaten': ['graben'], 'saatgut': ['saeen'], 'giesskanne': ['giessen']}


def export_sheets(V, out):
    """Spritesheets fuer Godot: je Ebene ein Blatt, Zeilen = 8 Richtungen (unten, dann gegen den
    Uhrzeigersinn ueber rechts), Spalte 0 = Ruhepose, danach je 8 Spalten pro Animation
    (siehe ANIMATIONEN). Ebenen von unten nach oben: Werkzeug hinten, Haende hinten, Koerper,
    Werkzeug vorn, Haende vorn, Kopf. Was hinter und was vor dem Koerper liegt, entscheidet das
    Skript pro Bild; die Haende liegen immer ueber dem Stiel."""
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
        for lage in ('hinten', 'vorn'):
            sheet(lambda v, i, a: v.haende_ebenen(i, o, a)[lage]).save(f'{out}haende_{o}_{lage}.png')
    leer = Image.new('RGBA', ZELLE)
    for werkzeug, anims in WERKZEUGE.items():                 # je Werkzeug nur seine eigenen Animationen
        for lage in ('hinten', 'vorn'):
            sheet(lambda v, i, a: v.werkzeug_ebenen(i, a)[lage] if a in anims else leer).save(f'{out}werkzeug_{werkzeug}_{lage}.png')
    # Wo das Blatt je Richtung und Bild am Boden liegt und ob es gerade schneidet - fuer das Spiel
    daten = {'schneidet': View.SENSE_SCHNEIDET, 'blatt': []}
    for name, flip in RICHTUNGEN:
        zeile = [V[name].sense_schwerpunkt(i) for i in range(N)]
        daten['blatt'].append([[-x if flip else x, y] for x, y in zeile])
    os.makedirs(ROOT + '/game/data', exist_ok=True)
    with open(ROOT + '/game/data/sense.json', 'w') as f: json.dump(daten, f)
    spaten = {'bild': View.SPATEN_STICHT, 'stich': []}        # wo der Spaten je Richtung in den Boden sticht
    for name, flip in RICHTUNGEN:
        x, y = V[name].spaten_stich()
        spaten['stich'].append([-x if flip else x, y])
    with open(ROOT + '/game/data/spaten.json', 'w') as f: json.dump(spaten, f)
    for f in FRISUREN:
        # der Kopf wippt nur mit, wenn die Beine gehen
        kopf = lambda v, i, a, hut: v.kopf_ebene(None if a in STAND_ANIMATIONEN else i, f, hut)
        sheet(lambda v, i, a: kopf(v, i, a, False)).save(f'{out}kopf_{f}.png')
        sheet(lambda v, i, a: kopf(v, i, a, True)).save(f'{out}kopf_{f}_strohhut.png')
    return outfits


if __name__ == '__main__':
    views = {v.name: v.build() for v in (Unten(), UntenLinks(), Seite(), Hinten(), ObenLinks())}
    render_kompass(ROOT + '/docs/vorschau/gehen-8-richtungen.gif', views, ('karohemd', 'zopf', True))
    render(ROOT + '/docs/vorschau/gliederpuppe-gehen.gif', views, [('karohemd', 'zopf', True), ('karohemd', 'bob', False)])
    print('Godot-Sheets:', export_sheets(views, ROOT + '/game/assets/character/puppe/sheets/'))
