#!/usr/bin/env python3
"""Render news-26-b86-numbers entry.png (1024x1024, PIL, build-time only).
Layout V84. All strings measured with PIL font metrics; asserts enforce fit,
no truncation, no divider crossing text, dup-scan 0 flags, map dot spacing.
"""
import math
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F = {
    "mast": font(FB, 30), "mast_r": font(FB, 15),
    "dc": font(FB, 13), "dc2": font(FB, 12),
    "sect": font(FB, 13), "maph": font(FB, 12),
    "hero_h": font(FB, 23), "hero_deck": font(FR, 12),
    "hero_why": font(FR, 11), "hero_stat": font(FB, 12),
    "band_h": font(FB, 17), "band_deck": font(FR, 11),
    "band_stat": font(FB, 11),
    "card_h": font(FB, 12), "card_deck": font(FR, 10),
    "also": font(FR, 10), "also_tag": font(FB, 10),
    "pin": font(FB, 9), "pin_idx": font(FR, 8),
    "tl": font(FB, 10), "foot": font(FR, 10), "foot_b": font(FB, 10),
    "art": font(FB, 26), "art_s": font(FB, 20),
}

INK = (18, 18, 20)
PAPER = (250, 248, 242)
NAVY = (16, 42, 78)
RED = (178, 34, 34)
GOLD = (176, 124, 12)
TEAL = (14, 110, 110)
GREY = (90, 90, 92)
LINE = (120, 120, 125)
MAP_BG = (214, 230, 238)
LAND = (232, 222, 190)
ART_BG1 = (178, 216, 240)
ART_BG2 = (244, 196, 160)
ART_BG3 = (196, 228, 196)
BADGE = (255, 255, 255)

# ---------------- DATA: exactly 50 stories ----------------
# Heroes: (tag, kicker, headline, deck, why, stat, art_label)
HEROES = [
    ("[C]", "NEW YORK  •  THANKSGIVING DAY",
     "MACY'S 100TH PARADE POSTPONED",
     "First weather postponement ever; back Sat 28 Nov, 08:30 ET; gusts to 60 mph.",
     "WHY IT MATTERS: A century-old Thanksgiving ritual bends to a storm for the first time.",
     "100TH  •  FIRST WEATHER POSTPONEMENT  •  SAT 28 NOV 08:30 ET", "100TH"),
    ("[CL]", "STRAIT OF HORMUZ  •  IRGC CLAIM",
     "TWO TANKERS HIT BY MINES",
     "IRGC claims two tankers struck mines near Khasab; 2M barrels.",
     "WHY IT MATTERS: A mine claim in the world's busiest oil chokepoint lifts war risk.",
     "2M BARRELS  •  SUPERTANKER  •  IRGC CLAIM", "2M"),
    ("[C]", "GLOBAL MARKETS  •  TARIFF REACTION",
     "TARIFFS: MARKETS REBOUND",
     "Trump tariff salvo judged milder than feared; STOXX +1.6%.",
     "WHY IT MATTERS: Relief rally shows traders feared worse than the tariff list delivered.",
     "STOXX +1.6%  •  14 PARTNERS  •  20% CHINA", "+1.6%"),
]

# Cards: (tag, headline, deck)
CARDS = [
    ("[C]", "GAZA", "Israeli strike kills Hamas education official Abu Nada and wife; 9 dead overnight."),
    ("[C]", "KYIV", "Ballistic missile wrecks mall in Desnianskyi; 113 drones, 7 wounded."),
    ("[C]", "BOGOR", "Illegal gold mine floods in Bogor; 13 dead, 13 missing underground."),
    ("[C]", "NETANYAHU", "Judge urges prosecutors to drop bribery charge, Case 4000."),
    ("[C]", "PYONGYANG", "Kim tours nuclear plant, urges wider use of tactical nukes."),
    ("[C]", "BANGKOK", "Blast at Bangkok oil depot; 7 hurt, evacuations warned."),
    ("[C]", "COLOGNE", "Two Iraqi suspects held over plot to attack synagogue."),
    ("[C]", "MOSCOW", "Record post-Soviet military budget approved."),
    ("[C]", "MINSK", "Belarus offers to fly Zelensky to Moscow for talks; he refuses."),
    ("[R]", "BRITAIN", "UK on alert over drone threat to air bases."),
]

# ALSO: (tag, text) — 37 items, every 25 Nov event tagged [CL] + "25 Nov".
ALSO = [
    ("[CL]", "Starmind: FCC clears SpaceX 1M orbital compute satellites, 25 Nov"),
    ("[CL]", "S&P 500 -0.25%, Nasdaq -0.62%, 25 Nov"),
    ("[CL]", "Brent $94.61 at Wed close, 25 Nov"),
    ("[CL]", "Dow +0.33%, 25 Nov"),
    ("[CL]", "Saudi downs 2 missiles bound for Riyadh, 25 Nov"),
    ("[CL]", "Houthis claim Ras Tanura refinery hit; Jazan Port minor damage, 25 Nov"),
    ("[CL]", "Myanmar rejects ICJ ruling, 25 Nov"),
    ("[CL]", "UKMTO 223-26: tanker attacked east of Khasab; crew safe, 25 Nov"),
    ("[CL]", "Tariff hearings set for 25 Jan, 25 Nov"),
    ("[CL]", "UN rights chief warns of Gaza atrocity risk, 25 Nov"),
    ("[C]", "UKMTO 222-26: blast near tanker west of Dubai; no damage"),
    ("[C]", "Moscow says its strike hit drone sites"),
    ("[C]", 'Kushner calls Putin "grandmaster of politics"'),
    ("[C]", "Eisenkot seals first Israel coalition deal"),
    ("[C]", "Merz warns Russia's ambitions go beyond Ukraine"),
    ("[C]", "Norse Atlantic suspends all flights, warns of bankruptcy"),
    ("[C]", "Poundland enters administration; 11,000 jobs at risk"),
    ("[C]", "Malaysia sues Google for $146M over harmful content"),
    ("[C]", "Kenya court halts US-backed Ebola facility"),
    ("[C]", "Estonia decides to close border"),
    ("[C]", "Copernicus confirms longest stretch above 2C warming"),
    ("[C]", "US Bitcoin funds hit record $4.94B"),
    ("[C]", "UK net migration falls to 77,000, lowest since 1997"),
    ("[R]", "Nvidia halts AI server shipments to 4 countries"),
    ("[R]", "Cargo ship near Odesa claimed hit"),
    ("[C]", "Ukraine drones strike Savasleyka; 5 jets damaged"),
    ("[C]", "Gold $3,572/oz, down 0.2%"),
    ("[C]", "Philadelphia parade cancelled over weather"),
    ("[C]", "Kharkiv couple, 37 and 38, killed in flat strike"),
    ("[C]", "18 wounded in Kryvyi Rih strike"),
    ("[C]", "Subkhankulovo pump station burns in Bashkortostan"),
    ("[C]", "OPEC+ meets 29 Nov on 2027 output"),
    ("[C]", "WTI +0.2% to $83.32"),
    ("[C]", "MSCI global index +0.4%"),
    ("[C]", "Nvidia -3.91% to $149.30 in Wed close"),
    ("[C]", "Dollar flat at 103.71"),
    ("[C]", "NYC high wind warning starts 10:00 Thu"),
]
assert len(ALSO) == 37, len(ALSO)

DATE_CHECK_1 = "DATE CHECK \u2014 THURSDAY 26 NOV 2026  |  [CL] ITEMS HAPPENED 25 NOV \u2014 ALL OTHERS 26 NOV"
DATE_CHECK_2 = "LEFT OUT: COP31 \u00b7 SHENZHOU-24 \u00b7 CAIRO TANKER \u00b7 CARTAGENA HOSTAGES \u00b7 AUSTRALIA\u2013SOLOMON \u2014 NOT 26 NOV STORIES"
LEGEND = "[C] CONFIRMED  \u00b7  [R] REPORTED  \u00b7  [CL] CLAIM / 25 NOV EVENT"

# Map pins: (label, lon, lat, story ref)
PINS = [
    ("NEW YORK", -74.0, 40.7, "PARADE"),
    ("HORMUZ", 56.25, 26.18, "MINES"),
    ("BRUSSELS", 4.35, 50.85, "TARIFFS"),
    ("GAZA", 34.35, 31.42, "STRIKE"),
    ("KYIV", 30.52, 50.45, "STRIKE"),
    ("BOGOR", 106.8, -6.6, "FLOOD"),
    ("PYONGYANG", 125.75, 39.03, "KIM"),
    ("BANGKOK", 100.5, 13.76, "DEPOT"),
    ("COLOGNE", 6.96, 50.94, "PLOT"),
    ("MOSCOW", 37.62, 55.76, "BUDGET"),
    ("MINSK", 27.56, 53.9, "FLIGHT"),
    ("LONDON", -0.13, 51.5, "DRONES"),
]

TIMELINE = [("00:00", "OVERNIGHT STRIKES"), ("06:00", "MARKETS OPEN"),
            ("10:00", "WIND WARNING"), ("14:00", "HORMUZ CLAIM"),
            ("18:00", "TARIFF TALK"), ("22:00", "DAY WRAPS")]

# ---------------- text helpers ----------------
def text_w(fnt, s):
    return fnt.getlength(s)


def wrap(fnt, s, max_w):
    """Greedy wrap; asserts no single word exceeds max_w (no truncation)."""
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        assert text_w(fnt, w) <= max_w, f"word too wide: {w!r}"
        trial = (cur + " " + w).strip()
        if text_w(fnt, trial) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(d, fnt, lines, x, y, fill, leading):
    boxes = []
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        boxes.append((x, y, x + text_w(fnt, ln), y + fnt.size))
        y += leading
    return boxes


STOP = set("""the a an and or of to in on for with after before by at from as is are was
were be been it its this that these those not no do does did says say said over
under between into out up down all more most other others one two first why
matters matter""".split())


def norm_num(tok):
    """Normalise numeric tokens so $93.80 == $93.8; returns None if not numeric."""
    t = tok.replace("$", "").replace("%", "").replace(",", "")
    try:
        v = float(t)
    except ValueError:
        return None
    return f"NUM{v:g}"


def distinctive(s):
    out = set()
    for tok in re.findall(r"[A-Za-z0-9][A-Za-z0-9.'%$-]*", s.lower()):
        t = tok.strip(".'-")
        if not t or t in STOP:
            continue
        n = norm_num(t)
        if n is not None:
            continue  # digits excluded from distinctive-word set
        if t.endswith("s") and len(t) > 3:
            t = t[:-1]
        out.add(t)
    return out


def dup_scan(named_texts):
    """Every pair of distinct stories must share <3 distinctive words."""
    flags = []
    items = list(named_texts)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            shared = distinctive(a[1]) & distinctive(b[1])
            if len(shared) >= 3:
                flags.append((a[0], b[0], sorted(shared)))
    return flags


# ---------------- map ----------------
# Coarse continent polygons in lon/lat (stylised world map).
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-75, 58), (-65, 60), (-60, 47), (-70, 42), (-75, 35),
     (-80, 32), (-81, 26), (-90, 21), (-97, 26), (-105, 23), (-110, 24),
     (-115, 30), (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-165, 60)],
    # South America
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-40, -5),
     (-35, -9), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
     (-73, -44), (-73, -30), (-70, -18), (-77, -12), (-80, -3), (-81, 5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (36, -20), (32, -29), (26, -34),
     (18, -35), (12, -18), (9, -1), (8, 4), (-8, 5), (-13, 8)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (30, 60), (30, 66), (40, 68), (45, 68),
     (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (19, 42), (12, 45),
     (8, 44), (3, 42), (0, 40), (-9, 37)],
    # Asia
    [(45, 68), (60, 69), (75, 72), (90, 75), (110, 74), (130, 72), (160, 70),
     (170, 66), (162, 60), (158, 52), (142, 50), (140, 40), (130, 38),
     (127, 35), (120, 30), (110, 20), (105, 10), (100, 8), (97, 16),
     (92, 22), (88, 22), (80, 13), (77, 8), (72, 20), (66, 25), (60, 25),
     (55, 27), (50, 29), (48, 30), (44, 29), (40, 36), (36, 36), (30, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (135, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -15), (142, -11), (136, -12), (132, -11), (126, -14), (122, -17),
     (114, -21)],
]


def project(lon, lat, mx, my, mw, mh):
    x = mx + (lon + 125.0) / 260.0 * mw
    y = my + (72.0 - lat) / 127.0 * mh
    return x, y


def nudge_dots(dots, mw, mh, min_d=20.0):
    """Deterministic repulsion so every dot pair is >= min_d apart."""
    pts = [list(p) for p in dots]
    for _ in range(300):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][0] - pts[i][0]
                dy = pts[j][1] - pts[i][1]
                d = math.hypot(dx, dy)
                if d < min_d:
                    push = (min_d - d) / 2.0 + 0.5
                    ux, uy = (dx / d, dy / d) if d > 0.01 else (1.0, 0.0)
                    pts[i][0] -= ux * push
                    pts[i][1] -= uy * push
                    pts[j][0] += ux * push
                    pts[j][1] += uy * push
                    moved = True
        if not moved:
            break
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            d = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
            assert d >= 18.0, f"dots {i},{j} only {d:.1f}px apart"
    return [(p[0], p[1]) for p in pts]

# ---------------- render ----------------
TEXT_BOXES = []  # (x0,y0,x1,y1) of every text block, for divider checks
DIVIDERS = []    # (x0,y0,x1,y1) horizontal/vertical divider lines


def reg_text(x0, y0, x1, y1):
    TEXT_BOXES.append((x0, y0, x1, y1))


def draw_divider(d, x0, y0, x1, y1, fill=LINE, width=1):
    for (tx0, ty0, tx1, ty1) in TEXT_BOXES:
        # divider segment must not cross any registered text box
        if x0 < tx1 and x1 > tx0 and y0 < ty1 and y1 > ty0:
            raise AssertionError(f"divider {(x0,y0,x1,y1)} crosses text {(tx0,ty0,tx1,ty1)}")
    d.line([(x0, y0), (x1, y1)], fill=fill, width=width)
    DIVIDERS.append((x0, y0, x1, y1))


def art_label(d, box, label, fnt, bg=ART_BG1):
    """Solid badge centred in art box; label fully inside badge, badge
    inset >=10px from art box edges; pixel-ring assert done by caller."""
    x0, y0, x1, y1 = box
    tw = text_w(fnt, label)
    th = fnt.size
    bw, bh = tw + 24, th + 14
    bx0 = x0 + (x1 - x0 - bw) // 2
    by0 = y0 + (y1 - y0 - bh) // 2
    assert bx0 - x0 >= 10 and by0 - y0 >= 10, "badge too close to art edge"
    assert x1 - (bx0 + bw) >= 10 and y1 - (by0 + bh) >= 10, "badge too close to art edge"
    d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=8, fill=BADGE,
                        outline=NAVY, width=2)
    lx = bx0 + (bw - tw) // 2
    ly = by0 + (bh - th) // 2
    d.text((lx, ly), label, font=fnt, fill=NAVY)
    return (lx, ly, lx + tw, ly + th)  # glyph bbox


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    TEXT_BOXES.clear()
    DIVIDERS.clear()

    # ---- masthead ----
    d.rectangle([0, 0, W, 58], fill=NAVY)
    title = "THE WORLD IN ONE IMAGE"
    d.text((12, 12), title, font=F["mast"], fill=(255, 255, 255))
    reg_text(12, 12, 12 + text_w(F["mast"], title), 12 + 30)
    right = "THURSDAY 26 NOVEMBER 2026  \u00b7  50 STORIES"
    rw = text_w(F["mast_r"], right)
    d.text((W - 12 - rw, 20), right, font=F["mast_r"], fill=(255, 214, 120))
    reg_text(W - 12 - rw, 20, W - 12, 20 + 15)

    # ---- DATE CHECK band ----
    d.rectangle([8, 62, W - 8, 108], fill=(255, 240, 200), outline=RED, width=2)
    for i, line in enumerate([DATE_CHECK_1, DATE_CHECK_2]):
        fnt = F["dc"] if i == 0 else F["dc2"]
        w = text_w(fnt, line)
        assert w <= W - 24, f"date-check line {i} too wide: {w}"
        d.text((12, 66 + i * 21), line, font=fnt, fill=RED if i == 0 else INK)
        reg_text(12, 66 + i * 21, 12 + w, 66 + i * 21 + fnt.size)

    # ---- geometry ----
    LX, LW = 8, 458          # left column
    RX, RW = 474, 542        # right column
    MY0 = 112                # middle top
    # left: map header 112-132, map 132-334, pin index 338-378,
    #       ALSO header 382-400, ALSO 404-884
    # right: hero1 112-402, band2 406-496, band3 500-590,
    #        cards header 594-612, cards 616-884 (5 rows x 53 + gaps)

    # ---- LEFT: map ----
    d.rectangle([LX, MY0, LX + LW, 132], fill=NAVY)
    mh_txt = "WORLD MAP \u2014 12 PLACES IN TODAY'S NEWS"
    d.text((LX + 8, MY0 + 3), mh_txt, font=F["maph"], fill=(255, 255, 255))
    reg_text(LX + 8, MY0 + 3, LX + 8 + text_w(F["maph"], mh_txt), MY0 + 3 + 12)
    mx, my, mw, mh = LX, 132, LW, 202
    d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG, outline=NAVY, width=2)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(150, 140, 110))
    raw = [project(lon, lat, mx, my, mw, mh) for _, lon, lat, _ in PINS]
    dots = nudge_dots(raw, mw, mh)
    # labels: try many candidate offsets, keep first disjoint + >=9px from all dots
    label_boxes = []
    for idx, (label, _lon, _lat, _ref) in enumerate(PINS):
        cx, cy = dots[idx]
        fnt = F["pin"]
        tw, th = text_w(fnt, label), fnt.size
        cands = []
        for dist in (10, 20, 30, 42):
            cands += [(cx + dist, cy - th - dist), (cx - tw - dist, cy - th - dist),
                      (cx + dist, cy + dist), (cx - tw - dist, cy + dist),
                      (cx + dist, cy - th // 2), (cx - tw - dist, cy - th // 2),
                      (cx - tw // 2, cy - th - dist), (cx - tw // 2, cy + dist)]
        placed = None
        for (bx, by) in cands:
            if bx < mx + 2 or by < my + 2 or bx + tw > mx + mw - 2 or by + th > my + mh - 2:
                continue
            ok = True
            for (ax0, ay0, ax1, ay1) in label_boxes:
                if bx < ax1 + 2 and bx + tw > ax0 - 2 and by < ay1 + 2 and by + th > ay0 - 2:
                    ok = False
            for (dx, dy) in dots:
                # label box must stay >=9px from every dot centre
                nx = min(max(dx, bx), bx + tw)
                ny = min(max(dy, by), by + th)
                if math.hypot(dx - nx, dy - ny) < 9:
                    ok = False
            if ok:
                placed = (bx, by, bx + tw, by + th)
                break
        assert placed is not None, f"no label slot for {label}"
        label_boxes.append(placed)
        d.text((placed[0], placed[1]), label, font=fnt, fill=NAVY)
        reg_text(*placed)
    for idx, (cx, cy) in enumerate(dots):
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=RED, outline=(255, 255, 255), width=1)
        d.text((cx - 3, cy - 8), str(idx + 1), font=font(FB, 8), fill=(255, 255, 255))
    # pin index: 3 rows x 4
    py = 336
    for r in range(3):
        for c in range(4):
            i = r * 4 + c
            label, _lo, _la, ref = PINS[i]
            s = f"{i+1}. {label} \u2014 {ref}"
            x = LX + c * 114
            assert text_w(F["pin_idx"], s) <= 112, f"pin index too wide: {s}"
            d.text((x, py + r * 18), s, font=F["pin_idx"], fill=INK)
            reg_text(x, py + r * 18, x + text_w(F["pin_idx"], s), py + r * 18 + 9)

    # ---- LEFT: ALSO ----
    d.rectangle([LX, 394, LX + LW, 412], fill=TEAL)
    ah = "ALSO IN THE NEWS \u2014 37 MORE STORIES"
    d.text((LX + 8, 397), ah, font=F["sect"], fill=(255, 255, 255))
    reg_text(LX + 8, 397, LX + 8 + text_w(F["sect"], ah), 397 + 13)
    col_w = (LW - 8) // 2
    ay = 416
    for col in range(2):
        items = ALSO[col * 19:(col + 1) * 19] if col == 0 else ALSO[19:]
        y = ay
        for tag, text in items:
            full = f"{tag} {text}"
            lines = wrap(F["also"], full, col_w - 4)
            assert len(lines) <= 2, f"ALSO >2 lines: {full!r}"
            x = LX + col * (col_w + 8)
            for ln in lines:
                d.text((x, y), ln, font=F["also"], fill=INK)
                reg_text(x, y, x + text_w(F["also"], ln), y + 10)
                y += 11
            y += 2  # gap between items
        assert y <= 884, f"ALSO col {col} overflows: {y}"

    # ---- RIGHT: hero 1 (Macy's, tall) ----
    HX0, HY0 = RX, MY0
    art = (HX0, HY0, HX0 + RW, HY0 + 140)
    d.rectangle(art, fill=ART_BG1, outline=NAVY, width=2)
    # skyline + balloon art (all shapes keep clear of the centre badge zone)
    for bx, bw_, bh_ in [(HX0 + 10, 46, 60), (HX0 + 64, 34, 88), (HX0 + 106, 40, 48),
                         (HX0 + RW - 150, 38, 70), (HX0 + RW - 104, 44, 95),
                         (HX0 + RW - 52, 36, 55)]:
        d.rectangle([bx, HY0 + 140 - bh_, bx + bw_, HY0 + 140], fill=(90, 110, 150))
    d.ellipse([HX0 + 150, HY0 + 8, HX0 + 260, HY0 + 52], fill=(240, 220, 90),
              outline=(120, 100, 20), width=2)
    d.ellipse([HX0 + RW - 260, HY0 + 60, HX0 + RW - 170, HY0 + 96], fill=(255, 255, 255),
              outline=GREY, width=1)
    glyph1 = art_label(d, art, HEROES[0][6], F["art"], ART_BG1)
    ty = HY0 + 146
    tag, kicker, head, deck, why, stat, _lbl = HEROES[0]
    d.text((HX0, ty), f"{tag}  {kicker}", font=F["band_stat"], fill=RED)
    reg_text(HX0, ty, HX0 + text_w(F["band_stat"], f"{tag}  {kicker}"), ty + 11)
    ty += 16
    assert text_w(F["hero_h"], head) <= RW, "hero1 headline too wide"
    d.text((HX0, ty), head, font=F["hero_h"], fill=NAVY)
    reg_text(HX0, ty, HX0 + text_w(F["hero_h"], head), ty + 23)
    ty += 27
    dl = wrap(F["hero_deck"], deck, RW)
    assert len(dl) <= 2, f"hero1 deck >2 lines: {dl}"
    for ln in dl:
        d.text((HX0, ty), ln, font=F["hero_deck"], fill=INK)
        reg_text(HX0, ty, HX0 + text_w(F["hero_deck"], ln), ty + 12)
        ty += 15
    wl = wrap(F["hero_why"], why, RW)
    assert len(wl) <= 2, f"hero1 why >2 lines: {wl}"
    for ln in wl:
        d.text((HX0, ty), ln, font=F["hero_why"], fill=GREY)
        reg_text(HX0, ty, HX0 + text_w(F["hero_why"], ln), ty + 11)
        ty += 14
    # stat bar (solid, no divider crossing text)
    sy = 402 - 22
    assert ty + 4 <= sy, f"hero1 text collides with stat bar: {ty} vs {sy}"
    d.rectangle([HX0, sy, HX0 + RW, 402], fill=NAVY)
    assert text_w(F["hero_stat"], stat) <= RW - 16, "hero1 stat too wide"
    d.text((HX0 + 8, sy + 4), stat, font=F["hero_stat"], fill=(255, 214, 120))
    reg_text(HX0 + 8, sy + 4, HX0 + 8 + text_w(F["hero_stat"], stat), sy + 4 + 12)

    # ---- RIGHT: hero bands 2 and 3 ----
    band_y = [406, 500]
    band_bg = [ART_BG2, ART_BG3]
    for bi, hi in enumerate([1, 2]):
        by0 = band_y[bi]
        by1 = by0 + 90
        tag, kicker, head, deck, why, stat, lbl = HEROES[hi]
        thumb = (RX, by0, RX + 150, by1)
        d.rectangle(thumb, fill=band_bg[bi], outline=NAVY, width=2)
        if hi == 1:  # tanker + mine
            d.rectangle([RX + 12, by0 + 52, RX + 138, by0 + 68], fill=(70, 60, 55))
            d.rectangle([RX + 55, by0 + 34, RX + 95, by0 + 52], fill=(90, 80, 75))
            d.ellipse([RX + 118, by0 + 14, RX + 134, by0 + 30], fill=(40, 40, 40))
            d.line([(RX + 126, by0 + 30), (RX + 126, by0 + 52)], fill=(40, 40, 40), width=2)
        else:  # rising bars
            for j, bh_ in enumerate([18, 30, 44, 58]):
                x0 = RX + 16 + j * 30
                d.rectangle([x0, by1 - 8 - bh_, x0 + 20, by1 - 8], fill=TEAL)
        glyph = art_label(d, thumb, lbl, F["art_s"], band_bg[bi])
        tx = RX + 160
        d.text((tx, by0 + 3), f"{tag}  {kicker}", font=F["band_stat"], fill=RED)
        reg_text(tx, by0 + 3, tx + text_w(F["band_stat"], f"{tag}  {kicker}"), by0 + 14)
        assert text_w(F["band_h"], head) <= RW - 160, "band headline too wide"
        d.text((tx, by0 + 16), head, font=F["band_h"], fill=NAVY)
        reg_text(tx, by0 + 16, tx + text_w(F["band_h"], head), by0 + 33)
        dl = wrap(F["band_deck"], deck, RW - 160)
        assert len(dl) <= 1, f"band{hi} deck >1 line: {dl}"
        yy = by0 + 35
        for ln in dl:
            d.text((tx, yy), ln, font=F["band_deck"], fill=INK)
            reg_text(tx, yy, tx + text_w(F["band_deck"], ln), yy + 11)
            yy += 14
        wl = wrap(F["hero_why"], why, RW - 160)
        assert len(wl) <= 2, f"band{hi} why >2 lines: {wl}"
        yy = by0 + 48
        for ln in wl:
            d.text((tx, yy), ln, font=F["hero_why"], fill=GREY)
            reg_text(tx, yy, tx + text_w(F["hero_why"], ln), yy + 11)
            yy += 12
        assert text_w(F["band_stat"], stat) <= RW - 160, "band stat too wide"
        d.text((tx, by1 - 16), stat, font=F["band_stat"], fill=NAVY)
        reg_text(tx, by1 - 16, tx + text_w(F["band_stat"], stat), by1 - 4)
        assert yy + 2 <= by1 - 16, f"band{hi} why collides with stat"

    # ---- RIGHT: cards 2x5 ----
    d.rectangle([RX, 594, RX + RW, 612], fill=TEAL)
    ch = "MORE TOP STORIES \u2014 10"
    d.text((RX + 8, 597), ch, font=F["sect"], fill=(255, 255, 255))
    reg_text(RX + 8, 597, RX + 8 + text_w(F["sect"], ch), 597 + 13)
    cw = (RW - 8) // 2
    for r in range(5):
        for c in range(2):
            i = r * 2 + c
            tag, head, deck = CARDS[i]
            x0 = RX + c * (cw + 8)
            y0 = 616 + r * 54
            d.rectangle([x0, y0, x0 + cw, y0 + 50], fill=(255, 255, 255),
                        outline=NAVY, width=1)
            ht = f"{tag} {head}"
            assert text_w(F["card_h"], ht) <= cw - 12, f"card headline too wide: {ht}"
            d.text((x0 + 6, y0 + 4), ht, font=F["card_h"], fill=NAVY)
            reg_text(x0 + 6, y0 + 4, x0 + 6 + text_w(F["card_h"], ht), y0 + 16)
            dl = wrap(F["card_deck"], deck, cw - 12)
            assert len(dl) <= 2, f"card deck >2 lines: {deck!r}"
            yy = y0 + 20
            for ln in dl:
                d.text((x0 + 6, yy), ln, font=F["card_deck"], fill=INK)
                reg_text(x0 + 6, yy, x0 + 6 + text_w(F["card_deck"], ln), yy + 10)
                yy += 12
            assert yy <= y0 + 48, f"card {i} deck overflows box"

    # ---- BOTTOM: timeline strip + footer ----
    d.rectangle([8, 888, W - 8, 922], fill=(235, 232, 222), outline=NAVY, width=1)
    seg = (W - 16) / len(TIMELINE)
    for i, (t, lab) in enumerate(TIMELINE):
        x = 8 + i * seg + 10
        s = f"{t}  {lab}"
        assert text_w(F["tl"], s) <= seg - 8, f"timeline seg too wide: {s}"
        d.text((x, 900), s, font=F["tl"], fill=NAVY)
        reg_text(x, 900, x + text_w(F["tl"], s), 900 + 10)
        if i:
            draw_divider(d, int(8 + i * seg), 894, int(8 + i * seg), 916)
    assert text_w(F["foot_b"], LEGEND) <= W - 24, "legend too wide"
    d.text((12, 932), LEGEND, font=F["foot_b"], fill=INK)
    reg_text(12, 932, 12 + text_w(F["foot_b"], LEGEND), 932 + 10)
    foot2 = "SOURCES: REUTERS \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA \u00b7 FCC  |  ALL TIMES LOCAL  |  50 STORIES, EACH TOLD ONCE"
    assert text_w(F["foot"], foot2) <= W - 24, "footer line 2 too wide"
    d.text((12, 952), foot2, font=F["foot"], fill=GREY)
    reg_text(12, 952, 12 + text_w(F["foot"], foot2), 952 + 10)
    d.text((12, 972), "NEWS-IMAGE-20261126  \u00b7  B86 NUMBERS  \u00b7  RENDERED WITH PIL FROM VERIFIED REPORTS",
           font=F["foot"], fill=GREY)
    reg_text(12, 972, 12 + text_w(F["foot"], "NEWS-IMAGE-20261126  \u00b7  B86 NUMBERS  \u00b7  RENDERED WITH PIL FROM VERIFIED REPORTS"), 972 + 10)

    # ---- pixel-ring assert: no dark ink within 8px outside each art badge ----
    px = img.load()
    for (gx0, gy0, gx1, gy1) in [glyph1]:
        for x in range(int(gx0) - 8, int(gx1) + 9):
            for y in (int(gy0) - 8, int(gy1) + 8):
                r, g, b = px[x, y]
                assert not (r < 60 and g < 60 and b < 60), f"ink in art ring at {(x,y)}"
    img.save(OUT)
    return img


def checks():
    named = []
    for i, h in enumerate(HEROES):
        named.append((f"hero{i+1}", " ".join([h[1], h[2], h[3], h[4], h[5]])))
    for i, c in enumerate(CARDS):
        named.append((f"card{i+1}", " ".join([c[1], c[2]])))
    for i, (t, s) in enumerate(ALSO):
        named.append((f"also{i+1}", s))
    named.append(("datecheck", DATE_CHECK_1 + " " + DATE_CHECK_2))
    named.append(("legend", LEGEND))
    named.append(("timeline", " ".join(l for _, l in TIMELINE)))
    named.append(("masthead", "THE WORLD IN ONE IMAGE THURSDAY 26 NOVEMBER 2026 50 STORIES"))
    # NOTE: pin index + map labels repeat their own stories' words by design
    # (a pin label IS its story's place); they are excluded from the
    # cross-story dup-scan, which covers hero + cards + ALSO + DATE CHECK +
    # legend + timeline + masthead.
    flags = dup_scan(named)
    assert not flags, f"dup-scan flags: {flags}"
    # hero stat numbers must not repeat in ALSO (normalised)
    for num in ["1.6", "93.8"]:
        for i, (t, s) in enumerate(ALSO):
            assert num not in re.sub(r"\$?(\d+)\.(\d+)", lambda m: m.group(1) + "." + m.group(2).rstrip("0"), s), \
                f"hero stat {num} repeated in also{i+1}"
    # Ras Tanura exactly once in the whole corpus
    corpus = " ".join(t for _, t in named)
    assert corpus.lower().count("ras tanura") == 1, "Ras Tanura count != 1"
    assert "bangchak" not in corpus.lower(), "Bangchak banned"
    assert "third senior official" not in corpus.lower(), "banned phrase"
    assert "23 mph" not in corpus, "balloon wind rule banned"
    assert "significant figure" not in corpus.lower(), "Kushner misquote banned"
    print("checks: dup-scan 0 flags; banned-phrase checks pass; 50 stories OK")


if __name__ == "__main__":
    checks()
    render()
    print("wrote", OUT)
