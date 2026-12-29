"""
Mahsulot rasmlarini CHIZADI (foto emas): ko'ylak, chopon, do'ppi, mahsi va hokazo.
Haqiqiy fotolar tayyor bo'lguncha vaqtincha ishlatiladi. Faqat Pillow kerak.
"""
import io
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H = 1200, 1600  # ichki (katta) o'lcham; oxirida 600x800 ga kichraytiriladi
CX = W // 2


# ----------------------------------------------------------------- ranglar
def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1, c2, t):
    return tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))


def lighter(c, t=.35): return mix(c, (255, 255, 255), t)
def darker(c, t=.35): return mix(c, (0, 0, 0), t)


GOLD = (212, 175, 90)


# ----------------------------------------------------------------- shakl yordamchilari
def spline(pts, n=14, closed=True):
    """Catmull-Rom: bir necha nuqtadan silliq chiziq."""
    P = pts[:]
    m = len(P)
    out = []
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0, p1, p2, p3 = P[(i - 1) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]
        if not closed:
            p0 = P[max(i - 1, 0)]
            p3 = P[min(i + 2, m - 1)]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    return out


def sym(right):
    """O'ng yarim nuqtalar (tepadan pastga, markazdan) -> to'liq simmetrik kontur. dx = markazdan masofa."""
    r = [(CX + dx, y) for dx, y in right]
    l = [(CX - dx, y) for dx, y in reversed(right[1:-1])]
    return r + l


def mask_of(poly, blur=0):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur)) if blur else m


# ----------------------------------------------------------------- naqshlar (butun kanvas)
def pat_plain(c):
    return Image.new("RGB", (W, H), c)


def pat_satin(c):
    im = Image.new("RGB", (W, H), c)
    ov = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ov)
    for x in range(-H, W, 260):
        d.polygon([(x, 0), (x + 90, 0), (x + 90 + H // 2, H), (x + H // 2, H)], fill=70)
    ov = ov.filter(ImageFilter.GaussianBlur(40))
    return Image.composite(Image.new("RGB", (W, H), lighter(c, .55)), im, ov)


def pat_stripes(c, blur=0, width=54):
    """Adras: tik, qirralari arra tishli rangli yo'llar. blur>0 bo'lsa — ikat (xira qirra)."""
    pal = [c, lighter(c, .45), darker(c, .35), mix(c, GOLD, .5), mix(c, (255, 255, 255), .75), mix(c, (200, 40, 70), .4)]
    im = Image.new("RGB", (W, H), darker(c, .15))
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    x, i = -width, 0
    while x < W + width:
        w = width * rnd.choice([1, 1, 2])
        col = pal[i % len(pal)]
        zig = 18
        left = [(x + (zig if (y // 36) % 2 else 0), y) for y in range(0, H + 36, 36)]
        right = [(x + w + (zig if (y // 36) % 2 else 0), y) for y in range(H, -36, -36)]
        d.polygon(left + right, fill=col)
        x += w + rnd.choice([0, 14])
        i += 1
    for _ in range(260):  # barg shakllari
        px, py = rnd.randrange(W), rnd.randrange(H)
        d.ellipse([px, py, px + 14, py + 30], fill=pal[rnd.randrange(len(pal))])
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im


def _flower(d, x, y, r, col, core):
    for k in range(8):
        a = k * math.pi / 4
        px, py = x + math.cos(a) * r * .75, y + math.sin(a) * r * .75
        d.ellipse([px - r * .38, py - r * .38, px + r * .38, py + r * .38], fill=col)
    d.ellipse([x - r * .3, y - r * .3, x + r * .3, y + r * .3], fill=core)


def pat_zardozi(c):
    """Baxmal ustiga oltin tikuv gullar."""
    im = Image.new("RGB", (W, H), c)
    d = ImageDraw.Draw(im)
    step = 120
    for row, y in enumerate(range(0, H + step, step)):
        for x in range(-step, W + step, step):
            ox = step // 2 if row % 2 else 0
            _flower(d, x + ox, y, 26, GOLD, darker(c, .2))
            d.ellipse([x + ox + 52, y + 52, x + ox + 62, y + 62], fill=lighter(GOLD, .3))
    return im


def pat_brocade(c):
    """Zarbof: oltin romb to'r va nuqtalar."""
    im = Image.new("RGB", (W, H), c)
    d = ImageDraw.Draw(im)
    s = 110
    for y in range(-s, H + s, s):
        for x in range(-s, W + s, s):
            d.polygon([(x, y - 40), (x + 40, y), (x, y + 40), (x - 40, y)], outline=GOLD, width=5)
            d.ellipse([x + s // 2 - 8, y + s // 2 - 8, x + s // 2 + 8, y + s // 2 + 8], fill=lighter(GOLD, .2))
    return im


def pat_embroidery(c):
    """Do'ppi uchun: rangli ipak naqsh (marg'ilon)."""
    im = Image.new("RGB", (W, H), c)
    d = ImageDraw.Draw(im)
    cols = [(240, 200, 70), (235, 235, 235), (230, 90, 90), (90, 160, 230)]
    for y in range(40, H, 150):
        for x in range(40, W, 150):
            _flower(d, x, y, 34, cols[(x // 150 + y // 150) % 4], darker(c, .3))
    return im


PATTERNS = {"plain": pat_plain, "satin": pat_satin, "adras": pat_stripes, "ikat": lambda c: pat_stripes(c, blur=7),
            "zardozi": pat_zardozi, "brocade": pat_brocade, "embroidery": pat_embroidery}


# ----------------------------------------------------------------- shakllar (kontur nuqtalari)
def shape_dress(kind="dress"):
    if kind == "bridal":
        r = [(0, 400), (70, 350), (95, 300), (200, 290), (275, 330), (320, 500), (255, 520), (215, 450), (180, 700),
             (420, 1330), (260, 1385), (0, 1400)]
    elif kind == "kids":
        r = [(0, 560), (60, 520), (80, 480), (160, 475), (210, 500), (235, 600), (185, 615), (160, 570), (140, 720),
             (330, 1120), (170, 1160), (0, 1170)]
    else:
        r = [(0, 390), (70, 340), (95, 290), (190, 285), (262, 330), (330, 540), (255, 560), (210, 450), (175, 650),
             (340, 1260), (170, 1305), (0, 1320)]
    return [sym(r)]


def shape_vest():
    r = [(0, 420), (75, 350), (100, 305), (205, 315), (205, 450), (165, 520), (205, 640), (215, 1040), (110, 1075), (0, 1085)]
    return [sym(r)]


def shape_robe():
    r = [(0, 330), (80, 310), (255, 345), (480, 820), (400, 870), (255, 560), (285, 1000), (330, 1395), (160, 1420), (0, 1425)]
    return [sym(r)]


def shape_shirt():
    r = [(0, 380), (60, 340), (90, 295), (200, 290), (275, 330), (355, 850), (285, 880), (215, 500), (225, 1010), (112, 1030), (0, 1040)]
    return [sym(r)]


def shape_doppi():
    r = [(0, 520), (200, 540), (330, 640), (365, 800), (350, 990), (180, 1030), (0, 1040)]
    return [sym(r)]


def shape_scarf():
    return [[(CX, 330), (1060, 800), (CX, 1270), (140, 800)]]


def shape_belt():
    return [spline([(110, 640), (420, 590), (780, 690), (1090, 640), (1090, 900), (780, 960), (420, 850), (110, 900)], 12)]


def shape_boot():
    pts = [(420, 430), (770, 430), (790, 880), (900, 960), (1040, 1090), (1050, 1230), (250, 1240), (250, 1010), (380, 900)]
    return [spline(pts, 10)]


def shape_slipper():
    pts = [(160, 1030), (300, 830), (560, 760), (820, 850), (1020, 1010), (1050, 1160), (150, 1170)]
    return [spline(pts, 10)]


def shape_jacket():
    r = [(0, 420), (70, 330), (100, 295), (220, 300), (300, 345), (385, 930), (300, 955), (235, 560), (245, 1110), (0, 1120)]
    return [sym(r)]


def shape_pants():
    return [[(CX - 210, 360), (CX + 210, 360), (CX + 260, 1380), (CX + 70, 1380), (CX, 660), (CX - 70, 1380), (CX - 260, 1380)]]


def shape_skirt():
    return [sym([(0, 500), (170, 500), (360, 1250), (180, 1300), (0, 1310)])]


def shape_apron():
    return [sym([(0, 350), (130, 350), (150, 600), (330, 660), (290, 1350), (0, 1360)])]


def shape_curtain():
    return [[(130, 330), (540, 330), (500, 800), (300, 1000), (470, 1400), (130, 1400)],
            [(1070, 330), (660, 330), (700, 800), (900, 1000), (730, 1400), (1070, 1400)]]


SHAPES = {"jacket": shape_jacket, "pants": shape_pants, "skirt": shape_skirt, "apron": shape_apron, "curtain": shape_curtain,
          "dress": lambda: shape_dress("dress"), "bridal": lambda: shape_dress("bridal"), "kids": lambda: shape_dress("kids"),
          "vest": shape_vest, "robe": shape_robe, "shirt": shape_shirt, "doppi": shape_doppi, "scarf": shape_scarf,
          "belt": shape_belt, "boot": shape_boot, "slipper": shape_slipper}


# ----------------------------------------------------------------- bezaklar
def details(d, shape, base, trim):
    dk = darker(base, .45)
    if shape in ("dress", "bridal", "kids"):
        top = {"dress": 390, "bridal": 400, "kids": 560}[shape]
        bot = {"dress": 1320, "bridal": 1400, "kids": 1170}[shape]
        d.arc([CX - 90, top - 120, CX + 90, top + 60], 15, 165, fill=trim, width=10)  # yoqa
        wy = {"dress": 650, "bridal": 700, "kids": 720}[shape]
        d.line([(CX - 175, wy), (CX + 175, wy)], fill=trim, width=14)               # belbog'
        for k in range(-4, 5):                                                       # etak burmalari
            d.line([(CX + k * 16, wy + 20), (CX + k * (150 if shape != "kids" else 110), bot - 20)], fill=dk, width=3)
        d.line([(CX - 260, bot - 40), (CX + 260, bot - 40)], fill=trim, width=12)   # etak hoshiyasi
    elif shape == "jacket":
        d.polygon([(CX - 100, 295), (CX, 720), (CX + 100, 295), (CX, 340)], fill=(238, 238, 232))
        for side in (-1, 1):
            d.line([(CX + side * 100, 295), (CX + side * 135, 470), (CX, 720)], fill=dk, width=10)
            d.line([(CX + side * 90, 880), (CX + side * 200, 880)], fill=dk, width=8)
        d.line([(CX, 720), (CX, 1115)], fill=dk, width=6)
        for y in (770, 880):
            d.ellipse([CX - 34, y - 14, CX - 6, y + 14], fill=dk)
    elif shape == "pants":
        d.line([(CX - 212, 420), (CX + 212, 420)], fill=dk, width=10)
        d.line([(CX, 420), (CX, 660)], fill=dk, width=6)
        for side in (-1, 1):
            d.line([(CX + side * 110, 440), (CX + side * 165, 1370)], fill=dk, width=4)
    elif shape == "skirt":
        d.line([(CX - 180, 540), (CX + 180, 540)], fill=dk, width=12)
        for k in range(-4, 5):
            d.line([(CX + k * 34, 550), (CX + k * 75, 1280)], fill=dk, width=4)
    elif shape == "apron":
        d.line([(CX - 320, 670), (CX + 320, 670)], fill=dk, width=14)
        d.rectangle([CX - 150, 850, CX + 150, 1050], outline=dk, width=8)
    elif shape == "curtain":
        for x in range(170, 1060, 75):
            d.line([(x, 340), (x, 1390)], fill=dk, width=5)
        for x0, x1 in ((140, 520), (680, 1060)):
            d.line([(x0, 900), (x1, 900)], fill=trim, width=24)
    elif shape == "vest":
        d.line([(CX, 420), (CX, 1085)], fill=trim, width=14)
        d.line([(CX - 215, 1050), (CX + 215, 1050)], fill=trim, width=14)
        for y in range(520, 1040, 110):
            d.ellipse([CX - 12, y - 12, CX + 12, y + 12], fill=trim)
    elif shape == "robe":
        d.line([(CX, 330), (CX, 1425)], fill=dk, width=6)
        d.line([(CX - 22, 330), (CX - 22, 1425)], fill=trim, width=14)
        d.line([(CX + 22, 330), (CX + 22, 1425)], fill=trim, width=14)
        d.line([(CX - 310, 1380), (CX + 310, 1380)], fill=trim, width=12)
        d.line([(CX - 258, 800), (CX - 458, 850)], fill=trim, width=14)
        d.line([(CX + 258, 800), (CX + 458, 850)], fill=trim, width=14)
    elif shape == "shirt":
        d.polygon([(CX - 90, 295), (CX, 395), (CX + 90, 295), (CX + 60, 285), (CX, 340), (CX - 60, 285)], fill=trim)
        d.line([(CX, 395), (CX, 700)], fill=dk, width=4)
        for y in (450, 540, 630):
            d.ellipse([CX - 8, y - 8, CX + 8, y + 8], fill=dk)
        d.line([(CX - 290, 1000), (CX + 290, 1000)], fill=trim, width=10)
    elif shape == "doppi":
        d.rectangle([CX - 375, 900, CX + 375, 960], fill=trim)
        d.arc([CX - 300, 540, CX + 300, 800], 200, 340, fill=trim, width=10)
    elif shape == "scarf":
        d.polygon([(CX, 400), (990, 800), (CX, 1200), (210, 800)], outline=trim, width=14)
        d.polygon([(CX, 520), (870, 800), (CX, 1080), (330, 800)], outline=trim, width=8)
    elif shape == "belt":
        for x in range(180, 1040, 120):
            d.line([(x, 640), (x, 900)], fill=lighter(base, .3), width=4)
    elif shape == "boot":
        for k in range(8):
            d.line([(300 + k * 56, 1212), (320 + k * 56, 1212)], fill=lighter(base, .45), width=5)
        d.line([(430, 470), (760, 470)], fill=lighter(base, .4), width=8)
        d.arc([700, 900, 1000, 1100], 210, 330, fill=lighter(base, .45), width=6)
    elif shape == "slipper":
        d.arc([300, 800, 900, 1000], 200, 340, fill=lighter(base, .4), width=8)


def shading(shape, mask, base):
    """Yengil soya va yorug'lik (hajm berish uchun)."""
    g = Image.linear_gradient("L").resize((W, H)).rotate(90)  # chapdan o'ngga
    sh = Image.new("RGB", (W, H), darker(base, .55))
    lo = Image.new("RGB", (W, H), lighter(base, .5))
    a = ImageChops.multiply(g.point(lambda v: int(v * .45)), mask)
    b = ImageChops.multiply(g.point(lambda v: int((255 - v) * .22)), mask)
    return sh, a, lo, b


# ----------------------------------------------------------------- asosiy
def render(shape, pattern, color, trim=None):
    base = hex2rgb(color)
    trim = trim or (GOLD if shape == "shirt" else (lighter(base, .6) if pattern in ("plain", "satin") else GOLD))
    pat = PATTERNS[pattern](base)
    # fon
    bg = Image.new("RGB", (W, H), (251, 246, 243))
    gr = Image.linear_gradient("L").resize((W, H))
    bg = Image.composite(Image.new("RGB", (W, H), lighter(base, .85)), bg, gr.point(lambda v: int(v * .7)))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse([150, 330, 1050, 1230], fill=90)
    bg = Image.composite(Image.new("RGB", (W, H), lighter(base, .7)), bg, glow.filter(ImageFilter.GaussianBlur(120)))
    polys = SHAPES[shape]()
    full = Image.new("L", (W, H), 0)
    for p in polys:
        full = ImageChops.lighter(full, mask_of(p))
    # soya
    shadow = full.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * .35))
    shadow = ImageChops.offset(shadow, 18, 34)
    bg = Image.composite(Image.new("RGB", (W, H), (60, 40, 40)), bg, shadow)
    # mato + bezak
    item = pat.copy()
    ImageDraw.Draw(item).line([(0, 0), (0, 0)], fill=base)
    details(ImageDraw.Draw(item), shape, base, trim)
    sh, a, lo, b = shading(shape, full, base)
    item = Image.composite(sh, item, a)
    item = Image.composite(lo, item, b)
    bg.paste(item, (0, 0), full)
    # kontur
    d = ImageDraw.Draw(bg)
    for p in polys:
        d.line(p + [p[0]], fill=darker(base, .5), width=6, joint="curve")
    if shape == "boot":  # taglik
        sole = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sole).polygon([(250, 1225), (1052, 1225), (1050, 1285), (252, 1285)], fill=255)
        bg.paste(Image.new("RGB", (W, H), (35, 28, 25)), (0, 0), sole)
    if shape == "slipper":
        sole = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sole).polygon([(150, 1155), (1050, 1155), (1040, 1215), (160, 1215)], fill=255)
        bg.paste(Image.new("RGB", (W, H), (35, 28, 25)), (0, 0), sole)
    if shape == "scarf":  # popuk
        for t in range(40):
            f = t / 39
            for (x0, y0, x1, y1) in ((CX, 1270, 140, 800), (CX, 1270, 1060, 800)):
                x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
                d.line([(x, y), (x + (CX - x) * .03, y + 50)], fill=trim, width=4)
    if shape == "belt":  # popuklar
        for x in range(980, 1090, 20):
            d.line([(x, 900), (x + 8, 1130)], fill=darker(base, .2), width=7)
    return fit(bg, full), pat


def fit(bg, mask):
    """Buyumni kadrga to'ldirib, 3:4 nisbatda qirqadi."""
    x0, y0, x1, y1 = mask.getbbox()
    bw, bh = x1 - x0, y1 - y0
    ch = max(bh / .86, bw / .90 * 4 / 3)
    ch = min(ch, H)
    cw = ch * 3 / 4
    if cw > W:
        cw, ch = W, W * 4 / 3
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + ch * .02
    left = min(max(cx - cw / 2, 0), W - cw)
    top = min(max(cy - ch / 2, 0), H - ch)
    return bg.crop((int(left), int(top), int(left + cw), int(top + ch))).resize((W, H), Image.LANCZOS)


def product_image(shape, pattern, color, variant=0):
    """variant 0 = asosiy, 1 = yaqin plan, 2 = mato namunasi. 600x800 JPEG bayt qaytaradi."""
    bg, pat = render(shape, pattern, color)
    if variant == 1:  # yaqin plan: markaziy qism
        bg = bg.crop((250, 400, 950, 1333)).resize((W, H), Image.LANCZOS)
    elif variant == 2:
        bg = pat
    img = bg.resize((600, 800), Image.LANCZOS)
    b = io.BytesIO()
    img.save(b, "JPEG", quality=88)
    return b.getvalue()


def cover_image(i, size=(900, 500)):
    """Blog muqovasi: naqshli mato lentasi."""
    kinds = [("adras", "#c25b7e"), ("ikat", "#3b6ea5"), ("zardozi", "#4a1d3a"), ("brocade", "#2e6f40"), ("satin", "#c9a24a")]
    kind, col = kinds[i % len(kinds)]
    im = PATTERNS[kind](hex2rgb(col)).crop((0, 300, W, 300 + int(W * size[1] / size[0])))
    b = io.BytesIO()
    im.resize(size, Image.LANCZOS).save(b, "JPEG", quality=88)
    return b.getvalue()
