import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
DUR = 13.134
NF = int(DUR * FPS)  # 394

GREEN = (1, 153, 102)
LIME = (198, 240, 78)
LIGHT_TOP = (240, 240, 238)
LIGHT_BOT = (216, 216, 214)
DARK_BG = (9, 9, 9)
GREY_MID_TOP = (172, 172, 170)
GREY_MID_BOT = (142, 142, 140)
GHOST_LIGHT = (188, 188, 186)
GHOST_DARK = (88, 88, 86)
WHITE = (250, 250, 250)
BLACK_TXT = (18, 18, 18)

INTER = 'fonts/Inter.ttf'
ARCHIVO = 'fonts/ArchivoBlack.ttf'

_font_cache = {}
def font(size, weight=800):
    key = (size, weight)
    if key not in _font_cache:
        f = ImageFont.truetype(INTER, size)
        try:
            f.set_variation_by_axes([14, weight])
        except Exception:
            pass
        _font_cache[key] = f
    return _font_cache[key]

def archivo(size):
    key = ('a', size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(ARCHIVO, size)
    return _font_cache[key]

def vgrad(w, h, top, bot):
    t = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top) * (1 - t) + np.array(bot) * t)
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), 'RGB')

def radial_glow(w, h, center, radius, inner, outer):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - center[0]) ** 2 + (yy - center[1]) ** 2) / radius
    d = np.clip(d, 0, 1)[..., None]
    arr = np.array(inner) * (1 - d) + np.array(outer) * d
    return Image.fromarray(arr.astype(np.uint8), 'RGB')

def hblur(img, radius):
    if radius < 1:
        return img
    a = np.array(img).astype(np.float32)
    k = int(radius) * 2 + 1
    csum = np.cumsum(np.pad(a, ((0, 0), (k, k), (0, 0))), axis=1)
    out = (csum[:, k:, :] - csum[:, :-k, :]) / k
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode)

def text_sprite(txt, fnt, fill, tracking=0):
    d = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    if tracking:
        widths = [d.textlength(ch, font=fnt) + tracking for ch in txt]
        wid = int(sum(widths)) + 10
        hei = int(fnt.size * 1.4)
        im = Image.new('RGBA', (wid, hei), (0, 0, 0, 0))
        dd = ImageDraw.Draw(im)
        x = 5
        for ch, wd in zip(txt, widths):
            dd.text((x, fnt.size * 0.2), ch, font=fnt, fill=fill)
            x += wd
        return im
    bb = d.textbbox((0, 0), txt, font=fnt)
    wid, hei = bb[2] - bb[0] + 20, bb[3] - bb[1] + 20
    im = Image.new('RGBA', (wid, hei), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.text((10 - bb[0], 10 - bb[1]), txt, font=fnt, fill=fill)
    return im

def paste_shadow(base, sprite, pos, blur=18, alpha=90, dy=14):
    sh = Image.new('RGBA', sprite.size, (0, 0, 0, 0))
    sh.paste(Image.new('RGBA', sprite.size, (0, 0, 0, alpha)), (0, 0), sprite)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(sh, (pos[0] - 20, pos[1] - 20 + dy))
    base.alpha_composite(sprite, pos)

def qr_sprite(size=110, dark=(40, 40, 40)):
    n = 25
    rng = np.random.RandomState(7)
    m = (rng.rand(n, n) > 0.52).astype(np.uint8)
    def finder(y, x):
        m[y:y+7, x:x+7] = 1
        m[y+1:y+6, x+1:x+6] = 0
        m[y+2:y+5, x+2:x+5] = 1
    finder(0, 0); finder(0, n-7); finder(n-7, 0)
    m[10:14, 10:14] = 0
    cell = size // n
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    for yy in range(n):
        for xx in range(n):
            if m[yy, xx]:
                dd.rectangle([xx*cell, yy*cell, xx*cell+cell-1, yy*cell+cell-1], fill=dark+(255,))
    return im

def barcode_sprite(w=180, h=64, dark=(40, 40, 40)):
    rng = np.random.RandomState(3)
    x = 0
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    while x < w - 4:
        bw = int(rng.choice([2, 3, 4, 6, 8]))
        if rng.rand() > 0.45:
            dd.rectangle([x, 0, min(x+bw, w-1), h-1], fill=dark+(255,))
        x += bw + int(rng.choice([2, 3, 4]))
    return im

def badge_sprite(d=96, label='026'):
    im = Image.new('RGBA', (d, d), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.ellipse([0, 0, d-1, d-1], fill=GREEN + (255,))
    f = font(int(d*0.34), 800)
    tw = dd.textlength(label, font=f)
    dd.text(((d-tw)/2, d*0.32), label, font=f, fill=WHITE)
    return im

def dotted_ellipse(base, center, rx, ry, color, dots=64, r=2):
    dd = ImageDraw.Draw(base, 'RGBA')
    for i in range(dots):
        a = 2*math.pi*i/dots
        x = center[0] + rx*math.cos(a)
        y = center[1] + ry*math.sin(a)
        dd.ellipse([x-r, y-r, x+r, y+r], fill=color + (200,))

def corner_lines(base, x0, y0, x1, y1, leg=70, width=3, color=(176, 176, 174)):
    dd = ImageDraw.Draw(base, 'RGBA')
    for (cx, cy, dx, dy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        dd.line([(cx, cy), (cx + dx*leg, cy)], fill=color + (255,), width=width)
        dd.line([(cx, cy), (cx, cy + dy*leg)], fill=color + (255,), width=width)

def corner_brackets(base, x0, y0, x1, y1, leg=70, width=5, color=WHITE):
    corner_lines(base, x0, y0, x1, y1, leg, width, color)

def planet(base, center, r, light_from=0.6):
    d = r * 2
    yy, xx = np.mgrid[0:d, 0:d]
    dx = (xx - r) / r
    dy = (yy - r) / r
    rr = np.sqrt(dx**2 + dy**2)
    disc = rr <= 1
    lx, ly = math.cos(light_from), -math.sin(light_from)
    lam = np.clip(dx*lx + dy*ly, 0, 1) ** 0.7
    shade = 0.25 + 0.75 * lam
    limb = np.clip(1.15 - rr, 0, 1) ** 0.5
    g = np.clip(shade * (0.45 + 0.55 * limb), 0, 1)
    craters = np.random.RandomState(11).rand(d, d)
    crat = ((craters > 0.985) & disc).astype(float) * 0.25
    g = np.clip(g - crat, 0, 1)
    arr = (g * 215).astype(np.uint8)
    alpha = (disc * 255).astype(np.uint8)
    sp = Image.fromarray(np.dstack([arr, arr, arr, alpha]), 'RGBA')
    sp = sp.filter(ImageFilter.GaussianBlur(1.2))
    base.alpha_composite(sp, (int(center[0]-r), int(center[1]-r)))

def moon_edge(base, center, r, light_from=2.4):
    planet(base, center, r, light_from)

def load_cutout(name):
    return Image.open(f'assets/{name}.png').convert('RGBA')

def fit(im, tw, th=None):
    if th is None:
        th = int(im.height * tw / im.width)
    return im.resize((tw, th), Image.LANCZOS)

# ---------------- poster scene builders ----------------
# Each returns a draw function frame(t, i) -> PIL.Image 1080x1920

def ease(t):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0), 1))

def push(z0, z1, focus=(0.5, 0.5), t0=0.0, t1=1.0):
    def f(p):
        u = ease((p - t0) / (t1 - t0)) if t1 > t0 else 1
        return z0 + (z1 - z0) * u, focus
    return f

def word_anim(word_sprites, times, ghost, final, base_pos, rise=12, dur=0.14):
    def draw(canvas, t, pos_shift=(0, 0)):
        for sp, tt in zip(word_sprites, times):
            if t < tt:
                img, col = sp['ghost'], ghost
            else:
                u = min((t - tt) / dur, 1.0)
                a = u
                img = sp['blend'](a) if u < 1 else sp['final']
                col = final
            dy = int((1 - min((t - tt) / dur, 1.0)) * rise) if t >= tt else 0
            pos = (base_pos[0] + pos_shift[0], base_pos[1] + pos_shift[1] + dy)
            if col == 'shadowed':
                paste_shadow(canvas, img, pos, blur=10, alpha=70, dy=6)
            else:
                canvas.alpha_composite(img, pos)
    return draw

def make_word(txt, size, weight, ghost_col, final_col, tracking=0):
    fg = text_sprite(txt, font(size, weight), final_col + (255,), tracking)
    gg = text_sprite(txt, font(size, weight), ghost_col + (255,), tracking)
    def blend(a):
        out = gg.copy()
        out.alpha_composite(fg, (0, 0), ) if False else None
        arr_g = np.array(gg).astype(np.float32)
        arr_f = np.array(fg).astype(np.float32)
        arr = arr_g * (1 - a) + arr_f * a
        return Image.fromarray(arr.astype(np.uint8), 'RGBA')
    return {'ghost': gg, 'final': fg, 'blend': blend}

# poster 1
def build_p1():
    bg = vgrad(W, H, LIGHT_TOP, LIGHT_BOT)
    qr = qr_sprite()
    bc = barcode_sprite()
    bd = badge_sprite()
    man = fit(load_cutout('c1_man'), 700)
    words = [make_word(w, 96, 800, GHOST_LIGHT, WHITE) for w in ['getting', 'good', 'at', 'cutting']]
    times = [0.02, 0.60, 0.85, 1.05]
    menu = text_sprite('W O R K     A B O U T     A R C H I V E     C O N T A C T', font(24, 600), (120, 120, 118, 255), tracking=2)
    def frame(p, t, i):
        c = bg.copy().convert('RGBA')
        z, foc = push(1.0, 1.06)(p)
        dd = ImageDraw.Draw(c, 'RGBA')
        ccx, ccy = 478, 689
        rr = 291
        dd.ellipse([ccx-rr, ccy-rr, ccx+rr, ccy+rr], fill=GREEN + (255,))
        dotted_ellipse(c, (540, 1120), 400, 330, (150, 150, 148), dots=70, r=2)
        mx = int(540 - man.width / 2)
        my = int(1440 - man.height)
        paste_shadow(c, man, (mx, my), blur=22, alpha=80, dy=16)
        c.alpha_composite(menu, (int(540 - menu.width/2), 96))
        c.alpha_composite(qr, (120, 1560))
        c.alpha_composite(bc, (760, 1620))
        c.alpha_composite(bd, (820, 1430))
        for k, (sp, tt) in enumerate(zip(words, times)):
            if t < tt:
                img = sp['ghost']
            else:
                u = min((t - tt) / 0.14, 1.0)
                img = sp['final'] if u >= 1 else sp['blend'](u)
            dy = int((1 - min((t - tt)/0.14, 1.0)) * 12) if t >= tt else 0
            paste_shadow(c, img, (150, 880 + k * 128 + dy), blur=8, alpha=60, dy=5)
        return apply_zoom(c, z, foc)
    return frame

def apply_zoom(canvas, z, foc):
    if z <= 1.0001:
        return canvas.convert('RGB')
    cw, ch = int(W / z), int(H / z)
    cx, cy = int(foc[0] * W), int(foc[1] * H)
    x0 = min(max(cx - cw // 2, 0), W - cw)
    y0 = min(max(cy - ch // 2, 0), H - ch)
    return canvas.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS).convert('RGB')

# poster 2
def build_p2():
    bg = vgrad(W, H, LIGHT_TOP, LIGHT_BOT)
    brain = fit(load_cutout('c2_brain'), 470)
    brain_green = Image.new('RGBA', brain.size, (0, 0, 0, 0))
    tint = Image.new('RGBA', brain.size, GREEN + (255,))
    brain_green.paste(tint, (0, 0), brain)
    talent = archivo(340)
    tal_sp = text_sprite('TALENT', talent, (233, 233, 231, 255))
    small = [make_word(w, 62, 600, GHOST_LIGHT, WHITE) for w in ["it's", 'not', 'about']]
    big = [make_word(w, 118, 800, GHOST_LIGHT, WHITE) for w in ['the', 'talent']]
    t_small = [1.55, 1.80, 1.95]
    t_big = [2.25, 2.40]
    menu = text_sprite('WELCOME TO MY EDIT VAULT      MORE      COLOR GRADE TIPS', font(26, 600), (128, 128, 126, 255), tracking=1)
    def frame(p, t, i):
        c = bg.copy().convert('RGBA')
        dd = ImageDraw.Draw(c, 'RGBA')
        dd.rectangle([333, 507, 773, 1012], fill=GREEN + (255,))
        dd.rectangle([316, 490, 790, 1029], outline=(154, 154, 152, 255), width=3)
        bob = int(10 * math.sin(t * 1.8))
        bx = int(560 - brain.width / 2)
        by = int(760 - brain.height / 2) + bob
        paste_shadow(c, brain, (bx, by), blur=20, alpha=70, dy=12)
        mini = fit(brain_green, 150)
        c.alpha_composite(mini, (96, 150))
        c.alpha_composite(menu, (int(540 - menu.width / 2), 1150))
        slide = -8 * p
        tl = hblur(tal_sp, int(2 + 10 * abs(math.sin(t * 0.7))))
        c.alpha_composite(tl, (int(300 + slide), 1690 - tl.height // 2))
        for k, (sp, tt) in enumerate(zip(small, t_small)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            paste_shadow(c, img, (int(280 - sp['final'].width / 2), 900 + dy), blur=8, alpha=60, dy=4)
        for k, (sp, tt) in enumerate(zip(big, t_big)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            paste_shadow(c, img, (int(280 - sp['final'].width / 2), 1000 + k * 130 + dy), blur=8, alpha=60, dy=4)
        z, foc = push(1.02, 1.07, (0.5, 0.52))(p)
        return apply_zoom(c, z, foc)
    return frame

# poster 3
def build_p3():
    bg = Image.new('RGBA', (W, H), DARK_BG + (255,))
    rng = np.random.RandomState(5)
    stars = [(rng.randint(0, W), rng.randint(0, H), int(rng.randint(1, 3))) for _ in range(50)]
    small = [make_word(w, 62, 600, GHOST_DARK, WHITE) for w in ["it's", 'about', 'how']]
    big = [make_word(w, 122, 800, GHOST_DARK, WHITE) for w in ['you', 'decode']]
    t_small = [3.40, 3.45, 3.58]
    t_big = [3.76, 3.88]
    def frame(p, t, i):
        c = bg.copy()
        dd = ImageDraw.Draw(c, 'RGBA')
        for (sx, sy, sr) in stars:
            dd.ellipse([sx, sy, sx+sr, sy+sr], fill=(200, 200, 200, 60))
        moon_edge(c, (1130, -180), 470, light_from=2.2)
        planet(c, (210, 1700 - int(14 * p)), 300, light_from=0.8)
        for k, (sp, tt) in enumerate(zip(small, t_small)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            c.alpha_composite(img, (int(540 - img.width / 2), 800 + dy))
        for k, (sp, tt) in enumerate(zip(big, t_big)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            c.alpha_composite(img, (int(540 - img.width / 2), 920 + k * 140 + dy))
        z, foc = push(1.0, 1.08, (0.5, 0.55))(p)
        return apply_zoom(c, z, foc)
    return frame

# poster 4
def build_p4():
    bg = radial_glow(W, H, (540, 960), 1500, (252, 252, 252), (222, 222, 220))
    sil = fit(load_cutout('c4_sil'), 640)
    words = [make_word(w, 78, 700, GHOST_LIGHT, WHITE) for w in ['the', 'edits', 'you', 'see']]
    times = [4.30, 4.62, 4.84, 5.02]
    label = text_sprite('EDIT  /  VHS  026', font(26, 600), (120, 120, 118, 255), tracking=2)
    def frame(p, t, i):
        c = bg.copy().convert('RGBA')
        corner_lines(c, 130, 500, 950, 1560, leg=64, width=3)
        sx = int(540 - sil.width / 2)
        sy = int(1560 - sil.height)
        paste_shadow(c, sil, (sx, sy), blur=24, alpha=90, dy=14)
        c.alpha_composite(label, (130, 1620))
        total = sum(w['final'].width for w in words) + 30 * 3
        x = 540 - total // 2
        for sp, tt in zip(words, times):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            paste_shadow(c, img, (x, 700 + dy), blur=8, alpha=60, dy=4)
            x += sp['final'].width + 30
        z, foc = push(1.04, 1.10, (0.5, 0.55))(p)
        return apply_zoom(c, z, foc)
    return frame

# poster 5
def build_p5():
    bg = vgrad(W, H, GREY_MID_TOP, GREY_MID_BOT)
    ppl = fit(load_cutout('c5_people'), 700)
    logo = text_sprite('STUDIO SOUND', font(34, 800), (30, 30, 30, 255), tracking=4)
    either = make_word('either', 132, 800, (210, 210, 208), WHITE)
    inseries = [make_word(w, 132, 800, (210, 210, 208), WHITE) for w in ['in', 'series']]
    t_either = 5.75
    t_in = [6.40, 6.55]
    def frame(p, t, i):
        c = bg.copy().convert('RGBA')
        dd = ImageDraw.Draw(c, 'RGBA')
        ccx, ccy, rr = 600, 1000, 290
        dd.ellipse([ccx-rr, ccy-rr, ccx+rr, ccy+rr], fill=GREEN + (255,))
        px = int(540 - ppl.width / 2)
        py = int(1500 - ppl.height)
        paste_shadow(c, ppl, (px, py), blur=24, alpha=90, dy=14)
        c.alpha_composite(logo, (110, 130))
        tt2 = 0.16
        u = min(max((t - t_either) / tt2, 0), 1)
        off = int((1 - u) * 320)
        sp = either['ghost'] if t < t_either else (either['final'] if u >= 1 else either['blend'](u))
        img = hblur(sp, int((1 - u) * 16))
        c.alpha_composite(img, (900 - img.width + off, 660))
        for k, (w, tt) in enumerate(zip(inseries, t_in)):
            u2 = min(max((t - tt) / tt2, 0), 1)
            s2 = w['ghost'] if t < tt else (w['final'] if u2 >= 1 else w['blend'](u2))
            im2 = hblur(s2, int((1 - u2) * 16))
            off2 = int((1 - u2) * 320)
            c.alpha_composite(im2, (900 - im2.width + off2, 820 + k * 150))
        z, foc = push(1.0, 1.22, (0.42, 0.44))(p)
        return apply_zoom(c, z, foc)
    return frame

# poster 6
def build_p6():
    bg = vgrad(W, H, (228, 228, 226), (206, 206, 204))
    koala = fit(load_cutout('c6_koala'), 620)
    small = [make_word(w, 64, 700, (196, 196, 194), BLACK_TXT) for w in ['or', 'animated']]
    big = [make_word(w, 122, 800, (196, 196, 194), BLACK_TXT) for w in ['clips']]
    t_small = [6.80, 7.42]
    t_big = [7.68]
    menu = text_sprite('SHOWREEL      NEW REEL      MOTION      EDITING', font(26, 600), (110, 110, 108, 255), tracking=1)
    def frame(p, t, i):
        c = bg.copy().convert('RGBA')
        dd = ImageDraw.Draw(c, 'RGBA')
        ccx, ccy, rr = 540, 1050, 280
        dd.ellipse([ccx-rr, ccy-rr, ccx+rr, ccy+rr], fill=GREEN + (255,))
        for (dx, dy, r) in [(-420, -120, 9), (430, -40, 7), (360, 220, 9), (-380, 260, 7)]:
            dd.ellipse([ccx+dx-r, ccy+dy-r, ccx+dx+r, ccy+dy+r], fill=GREEN + (220,))
        kx = int(540 - koala.width / 2)
        ky = int(1500 - koala.height)
        paste_shadow(c, koala, (kx, ky), blur=22, alpha=80, dy=14)
        c.alpha_composite(menu, (int(540 - menu.width / 2), 100))
        for k, (sp, tt) in enumerate(zip(small, t_small)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            c.alpha_composite(img, (int(540 - img.width / 2), 620 + k * 84 + dy))
        for k, (sp, tt) in enumerate(zip(big, t_big)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            c.alpha_composite(img, (int(540 - img.width / 2), 760 + dy))
        z, foc = push(1.0, 1.05)(p)
        return apply_zoom(c, z, foc)
    return frame

# poster 7
def build_p7():
    bg = Image.new('RGBA', (W, H), DARK_BG + (255,))
    cams = load_cutout('c7_cameras')
    arr = np.array(cams).astype(np.float32)
    lum = arr[:, :, :3].mean(axis=2)
    inv = np.clip(255 - lum * 0.9, 0, 255)
    arr[:, :, 0] = inv
    arr[:, :, 1] = inv
    arr[:, :, 2] = inv
    cams = Image.fromarray(arr.astype(np.uint8), 'RGBA')
    cams = fit(cams, 720)
    small = [make_word(w, 62, 600, GHOST_DARK, WHITE) for w in ['watching', 'the', 'work']]
    big = [make_word(w, 116, 800, GHOST_DARK, WHITE) for w in ['of', 'other', 'giants']]
    t_small = [8.72, 8.75, 8.92]
    t_big = [9.16, 9.48, 9.88]
    tag = text_sprite('DISCOVER', font(40, 800), WHITE + (255,), tracking=3)
    label = text_sprite('SYS.CAM 07 — LIVE', font(24, 600), (110, 110, 108, 255), tracking=2)
    def frame(p, t, i):
        c = bg.copy()
        corner_brackets(c, 110, 460, 970, 1560, leg=70, width=5)
        rise = ease((t - 8.8) / 0.8)
        cy = int(1450 - cams.height / 2 + (1 - rise) * 420)
        c.alpha_composite(cams, (int(540 - cams.width / 2), cy))
        c.alpha_composite(Image.new('RGBA', (16, 64), LIME + (255,)), (110, 200))
        c.alpha_composite(tag, (150, 205))
        c.alpha_composite(label, (int(540 - label.width / 2), 1640))
        for k, (sp, tt) in enumerate(zip(small, t_small)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            c.alpha_composite(img, (int(540 - img.width / 2), 560 + k * 84 + dy))
        for k, (sp, tt) in enumerate(zip(big, t_big)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            c.alpha_composite(img, (int(540 - img.width / 2), 820 + k * 132 + dy))
        z, foc = push(1.0, 1.32, (0.52, 0.50), t0=0.72, t1=1.0)(p)
        return apply_zoom(c, z, foc)
    return frame

# poster 8
def build_p8():
    bg = Image.new('RGBA', (W, H), DARK_BG + (255,))
    girl = fit(load_cutout('c8_girl'), 560)
    big_type1 = text_sprite('getting', archivo(300), (56, 56, 54, 255))
    big_type2 = text_sprite('good', archivo(300), (56, 56, 54, 255))
    small = [make_word(w, 60, 600, GHOST_DARK, WHITE) for w in ['and', 'interpreting', 'it']]
    big = [make_word(w, 116, 800, GHOST_DARK, WHITE) for w in ['in', 'your', 'own', 'voice']]
    t_small = [11.10, 11.20, 11.56]
    t_big = [11.84, 11.92, 12.04, 12.26]
    def frame(p, t, i):
        c = bg.copy()
        drift = -60 * p
        c.alpha_composite(big_type1, (int(140 + drift), 420))
        c.alpha_composite(big_type2, (int(420 + drift), 760))
        gx = int(560 - girl.width / 2 - 70 * p)
        gy = int(1500 - girl.height)
        paste_shadow(c, girl, (gx, gy), blur=26, alpha=70, dy=10)
        for k, (sp, tt) in enumerate(zip(small, t_small)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            c.alpha_composite(img, (int(540 - img.width / 2), 1090 + k * 80 + dy))
        for k, (sp, tt) in enumerate(zip(big, t_big)):
            img = sp['ghost'] if t < tt else (sp['final'] if (t - tt) / 0.14 >= 1 else sp['blend']((t - tt) / 0.14))
            dy = int((1 - min((t - tt) / 0.14, 1.0)) * 10) if t >= tt else 0
            c.alpha_composite(img, (int(540 - img.width / 2), 1330 + k * 132 + dy))
        z, foc = push(1.02, 1.10, (0.5, 0.55))(p)
        return apply_zoom(c, z, foc)
    return frame

# ---------------- timeline ----------------
CUTS = [0.0, 1.433, 3.033, 4.467, 5.733, 7.2, 8.8, 10.5, DUR]
BUILDERS = [build_p1, build_p2, build_p3, build_p4, build_p5, build_p6, build_p7, build_p8]

def main():
    frames_fn = [b() for b in BUILDERS]
    whip_after = {42, 90, 133, 171, 215, 263, 314}
    import os
    os.makedirs('out_frames', exist_ok=True)
    for i in range(NF):
        t = i / FPS
        pi = 0
        for k in range(len(CUTS) - 1):
            if CUTS[k] <= t < CUTS[k + 1]:
                pi = k
                break
        else:
            pi = len(CUTS) - 2
        p = (t - CUTS[pi]) / (CUTS[pi + 1] - CUTS[pi])
        img = frames_fn[pi](p, t, i)
        if i in whip_after:
            img = hblur(img.convert('RGB'), 26).convert('RGB')
        elif i - 1 in whip_after:
            img = hblur(img.convert('RGB'), 12).convert('RGB')
        img.save(f'out_frames/f_{i:04d}.png')
        if i % 50 == 0:
            print('frame', i, flush=True)
    print('done', NF)

if __name__ == '__main__':
    main()
