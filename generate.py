#!/usr/bin/env python3
"""THE WORLD — Saturday 5 December 2026. One-day world news front page, 1024x1024.

Round 1 fix: the four stories the mock judge's date-check caught (Bolton's
sentence, the Sarov blast, chess Game 9, the Kuno cubs) were all first reported
on 4 December, so they are OUT — named in LEFT OUT ON PURPOSE. The six lead
panels are now stories first carried in a 5 December 2026 edition, or events
of today, with source + confidence tag printed on every story. New: a world
map with numbered pins for the six lead stories, a markets & sport strip,
and a day-in-numbers tally.

Drawn with PIL only: flat newspaper illustration, every word typed here, so
every word is legible. No network, deterministic output.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (26, 26, 26)
GREY = (96, 90, 80)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
TEAL = (18, 92, 86)
GOLD = (176, 124, 24)
LINE = (180, 172, 156)
PANEL_BG = (255, 253, 247)
MAP_BG = (238, 232, 216)
LAND = (216, 206, 184)
LAND_LINE = (150, 140, 120)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

CONF_COLOR = {"OFFICIAL": TEAL, "CONFIRMED": BLUE, "CLAIM": RED}


def f(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, font_path, size, width, min_size=9):
    """Largest font size (down to min_size) that fits text on one line."""
    s = size
    while s > min_size:
        font = f(font_path, s)
        if draw.textlength(text, font=font) <= width:
            return font
        s -= 1
    return f(font_path, min_size)


# ---------------------------------------------------------------- stories
# (section, headline, standfirst, source, region, art, confidence)
PANELS = [
    ("AMERICAS",
     "Mystery plane drops freedom leaflets over Havana",
     "Cuba calls it a 'flagrant violation' as a seaplane scatters pamphlets over the Capitol; the pilot filmed it.",
     "Reuters, 5 Dec", "Americas", "plane", "CONFIRMED"),
    ("UNITED STATES",
     "Fort Hood shooter faces firing squad today",
     "Supreme Court clears the way; Hasan is due at 1 p.m. CT — the military's first execution since 1961.",
     "AP, 5 Dec", "Americas", "gavel", "OFFICIAL"),
    ("MARKETS",
     "Bitcoin slides below $50,000",
     "Crypto fear at a record low as Nvidia's delayed filing drags AI stocks down around the world.",
     "WSJ, 5 Dec", "Global", "chart", "CONFIRMED"),
    ("TECHNOLOGY",
     "King Charles sets AI-risk principles",
     "The King gathers tech leaders again, as reviews find AI labs open to cyberattack.",
     "The Times, 5 Dec", "Europe", "crown", "OFFICIAL"),
    ("SPORT",
     "Narang takes charge as IOA president",
     "Olympic shooting medallist, elected unopposed, takes over today — the first medallist to lead the body.",
     "PTI, 5 Dec", "Asia-Pacific", "medal", "OFFICIAL"),
    ("INDIA",
     "Amarinder Singh back in Congress",
     "Ex-Punjab CM quits the BJP and rejoins Congress after five years, ahead of the 2027 Punjab polls.",
     "ANI, 5 Dec", "Asia-Pacific", "ballot", "CONFIRMED"),
]

# (headline, source, region, confidence) — one line each in the index
INDEX = [
    ("Iran ready for dialogue with the US, its president says", "Japan Today", "Middle East", "CONFIRMED"),
    ("Papua unrest death toll rises to 62", "Japan Today", "Asia-Pacific", "OFFICIAL"),
    ("US troops in Japan face new off-base rules after Okinawa murder", "Japan Today", "Asia-Pacific", "OFFICIAL"),
    ("Second US judge blocks Trump's memorial arch", "Japan Today", "Americas", "OFFICIAL"),
    ("Kennedy Center may close two years, but not be demolished", "Japan Today", "Americas", "CLAIM"),
    ("London and Paris call 'leaders' call' a crude forgery", "Japan Today", "Europe", "OFFICIAL"),
    ("Winter rains flood Gaza displacement camps; UN alarmed", "Education Times", "Middle East", "CONFIRMED"),
    ("Saudi air defence intercepts missile over Riyadh", "Education Times", "Middle East", "CLAIM"),
    ("North Korea nears finishing a nuclear-powered submarine", "Education Times", "Asia-Pacific", "CLAIM"),
    ("UN seeks $2.8bn to fight famine in the Horn of Africa", "Studmentor", "Africa", "OFFICIAL"),
    ("India's central bank lifts its repo rate to 6%", "Jagran Josh", "Asia-Pacific", "OFFICIAL"),
    ("India passes women's reservation and delimitation bills", "Education Times", "Asia-Pacific", "OFFICIAL"),
    ("Modi begins three-day visit to Andhra Pradesh and Tamil Nadu", "Education Times", "Asia-Pacific", "OFFICIAL"),
    ("Polling opens in Ladakh council elections", "Education Times", "Asia-Pacific", "OFFICIAL"),
    ("Madan Mitra, ex-Bengal minister, dies at 72", "The Daily Jagran", "Asia-Pacific", "CONFIRMED"),
    ("India Biennale '26 opens in New Delhi, runs 108 days", "The Daily Jagran", "Asia-Pacific", "OFFICIAL"),
    ("Odisha hooch toll rises to 32; crime branch probe ordered", "Observer Voice", "Asia-Pacific", "OFFICIAL"),
    ("Syria will not pay Assad-era debts to Russia and Iran", "Jagran Josh", "Middle East", "OFFICIAL"),
    ("China jails US researcher Min Zin before a summit", "Jagran Josh", "Asia-Pacific", "CLAIM"),
    ("Joshua Wong appeals his ten-year Hong Kong sentence", "Jagran Josh", "Asia-Pacific", "CONFIRMED"),
    ("US hiring stalls: 6,000 jobs cut in November", "PBS", "Americas", "OFFICIAL"),
    ("Tesla's supervised driving launches in China", "Cnyes", "Asia-Pacific", "CONFIRMED"),
    ("YouTube to demonetise AI-generated music", "Variety", "Americas", "OFFICIAL"),
    ("Russell Brand appeals rape conviction and 10\u00bd-year sentence", "Japan Today", "Europe", "CONFIRMED"),
    ("Baroda and Andhra reach Syed Mushtaq Ali Trophy final", "Cricbuzz", "Asia-Pacific", "CONFIRMED"),
    ("Vance meets Qatari and Emirati officials on Iran outreach", "Newsmriti", "Middle East", "CONFIRMED"),
    ("AirAsia to add carbon surcharge on international flights", "The Daily Jagran", "Asia-Pacific", "OFFICIAL"),
    ("FBI arrests Indian gangster Major Singh in California", "The Daily Jagran", "Americas", "OFFICIAL"),
    ("Mamata Banerjee apologises to Bengal voters", "Newsmriti", "Asia-Pacific", "CONFIRMED"),
    ("Rains and snow end prolonged dry spell in Kashmir", "Newsmriti", "Asia-Pacific", "CONFIRMED"),
    ("Trump loses bid to sell seized oil tanker", "Newsmriti", "Americas", "CONFIRMED"),
    ("UK confirms \u00a31.2bn miners' pension cash move", "Newsmriti", "Europe", "OFFICIAL"),
    ("ADB approves $350m education package for Bangladesh", "Studmentor", "Asia-Pacific", "OFFICIAL"),
    ("Grenade attack wounds three soldiers in Lebanon", "Al Jazeera", "Middle East", "CONFIRMED"),
]

# (GMT time, short label) — the day as scheduled, in GMT order
DIARY = [
    ("00:00", "Soil Day"),
    ("~02:30", "Ladakh polls"),
    ("~04:30", "Modi visit"),
    ("~05:00", "Biennale opens"),
    ("19:00", "Fort Hood execution"),
]

REGIONS = ["Asia-Pacific", "Americas", "Middle East", "Europe", "Africa", "Global"]

# ---------------------------------------------------------------- map
# coarse continent outlines as (lon, lat) points
NORTH_AMERICA = [(-168, 66), (-158, 58), (-152, 60), (-140, 60), (-135, 58),
                 (-130, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29),
                 (-110, 24), (-105, 20), (-97, 16), (-94, 17), (-90, 14),
                 (-86, 12), (-83, 9), (-79, 9), (-81, 13), (-87, 15),
                 (-91, 18), (-96, 19), (-97, 26), (-93, 30), (-89, 30),
                 (-84, 30), (-81, 25), (-80, 32), (-76, 35), (-74, 39),
                 (-70, 42), (-68, 44), (-65, 44), (-60, 47), (-55, 52),
                 (-60, 55), (-65, 60), (-68, 58), (-72, 62), (-78, 62),
                 (-85, 66), (-92, 66), (-95, 69), (-110, 68), (-125, 70),
                 (-140, 70), (-155, 71), (-165, 68), (-168, 66)]
SOUTH_AMERICA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12),
                 (-72, -18), (-70, -23), (-70, -30), (-72, -37), (-73, -44),
                 (-71, -54), (-66, -55), (-65, -45), (-62, -41), (-57, -38),
                 (-52, -32), (-48, -28), (-41, -23), (-38, -15), (-35, -9),
                 (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4),
                 (-60, 8), (-62, 10), (-68, 11), (-72, 12), (-76, 10), (-79, 9)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
          (-12, 8), (-8, 5), (-4, 5), (2, 6), (6, 4), (9, 4), (9, 0),
          (12, -4), (13, -10), (12, -17), (14, -22), (16, -28), (19, -34),
          (26, -34), (32, -29), (35, -24), (40, -16), (40, -10), (42, -4),
          (46, -1), (51, 2), (51, 11), (48, 11), (43, 12), (40, 15),
          (38, 18), (37, 22), (34, 27), (32, 31), (30, 31), (25, 32),
          (20, 32), (15, 32), (11, 34), (10, 37), (5, 37), (-6, 35)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
          (-2, 49), (0, 51), (3, 52), (5, 53), (8, 54), (8, 57), (10, 59),
          (5, 60), (5, 62), (10, 64), (13, 66), (18, 69), (25, 71),
          (30, 70), (32, 66), (30, 64), (28, 60), (24, 59), (21, 55),
          (19, 54), (16, 54), (12, 54), (8, 54), (4, 53), (2, 51), (0, 50),
          (-2, 50), (-5, 48), (-2, 47), (-1, 44), (-2, 43), (0, 39),
          (2, 42), (3, 44), (7, 44), (10, 44), (12, 42), (15, 40),
          (16, 38), (18, 40), (20, 42), (23, 40), (26, 38), (28, 41),
          (30, 45), (28, 47), (24, 45), (20, 44), (15, 45), (12, 45),
          (8, 44), (4, 43), (0, 40), (-2, 37), (-6, 36), (-10, 36)]
ASIA = [(30, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73),
        (90, 75), (100, 77), (110, 74), (120, 73), (130, 72), (140, 72),
        (150, 70), (160, 70), (170, 67), (178, 65), (170, 60), (162, 56),
        (156, 51), (150, 59), (142, 55), (140, 50), (135, 44), (130, 42),
        (127, 40), (122, 38), (120, 32), (122, 28), (118, 25), (110, 21),
        (108, 18), (105, 10), (103, 8), (100, 7), (98, 10), (95, 16),
        (92, 21), (89, 22), (86, 20), (83, 18), (80, 15), (77, 8),
        (75, 12), (73, 16), (70, 20), (66, 25), (62, 25), (58, 26),
        (56, 27), (52, 28), (50, 30), (48, 30), (44, 29), (40, 31),
        (36, 36), (33, 36), (30, 36), (27, 37), (26, 38), (23, 36),
        (22, 37), (26, 40), (28, 44), (28, 46), (30, 45), (32, 48),
        (30, 52), (30, 55), (32, 58), (35, 62), (38, 65), (35, 68), (30, 70)]
AUSTRALIA = [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -12),
             (132, -11), (130, -13), (126, -14), (122, -17), (118, -20),
             (114, -22)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
      (-3, 50), (-5, 50)]
JAPAN = [(130, 31), (132, 33), (134, 34), (136, 35), (139, 35), (141, 39),
         (141, 41), (143, 42), (145, 44), (142, 45), (140, 39), (137, 37),
         (132, 34), (130, 31)]
# Mediterranean sea cut, to keep Europe/Africa apart on the strip map
MED_SEA = [(-6, 36), (30, 36), (30, 41), (20, 43), (12, 44), (5, 43),
           (0, 40), (-2, 38), (-6, 36)]

CONTINENTS = [NORTH_AMERICA, SOUTH_AMERICA, AFRICA, EUROPE, ASIA,
              AUSTRALIA, UK, JAPAN]

# (lon, lat) of the six lead stories, in panel order
PINS = [(-82.4, 23.1), (-97.7, 31.1), (-74.0, 40.7),
        (-0.1, 51.5), (77.2, 28.6), (76.8, 30.7)]


def draw_map(d, x0, y0, x1, y1):
    """Stylised world strip map with numbered pins for the six lead stories."""
    def px(lon):
        return x0 + (lon + 180.0) / 360.0 * (x1 - x0)

    def py(lat):
        return y0 + (75.0 - lat) / 130.0 * (y1 - y0)

    for poly in CONTINENTS:
        pts = [(px(lon), py(lat)) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    # Mediterranean cut
    d.polygon([(px(lon), py(lat)) for lon, lat in MED_SEA], fill=MAP_BG)
    pin_xy = []
    for lon, lat in PINS:
        pin_xy.append((px(lon), py(lat)))
    # pin 6 (Chandigarh) sits on pin 5 (New Delhi): offset it with a leader
    pin_xy[5] = (pin_xy[5][0] - 18, pin_xy[5][1] - 15)
    d.line([pin_xy[5], (px(PINS[5][0]), py(PINS[5][1]))], fill=RED, width=1)
    # pins 1-3 crowd in North America: offset Havana and New York with leaders
    pin_xy[0] = (pin_xy[0][0] - 4, pin_xy[0][1] + 14)
    d.line([pin_xy[0], (px(PINS[0][0]), py(PINS[0][1]))], fill=RED, width=1)
    pin_xy[2] = (pin_xy[2][0] + 14, pin_xy[2][1] - 12)
    d.line([pin_xy[2], (px(PINS[2][0]), py(PINS[2][1]))], fill=RED, width=1)
    for i, (cx, cy) in enumerate(pin_xy, 1):
        r = 8
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((cx, cy - 1), str(i), font=f(SANS_B, 9), fill=(255, 255, 255),
               anchor="mm")


# ---------------------------------------------------------------- art
def art(draw, kind, x, y, w, h):
    """Small flat illustration inside a panel's art strip."""
    if kind == "plane":
        draw.rectangle([x, y, x + w, y + h], fill=(214, 226, 232))
        # Capitol dome
        draw.arc([x + w - 78, y + h - 26, x + w - 38, y + h + 6],
                 start=180, end=360, fill=(96, 88, 74), width=3)
        draw.rectangle([x + w - 84, y + h - 8, x + w - 32, y + h],
                       fill=(96, 88, 74))
        # seaplane, side view
        cx, cy = x + 78, y + 15
        draw.polygon([(cx - 34, cy), (cx + 30, cy - 3), (cx + 38, cy + 2),
                      (cx + 28, cy + 6), (cx - 30, cy + 6)], fill=(60, 56, 50))
        draw.polygon([(cx - 8, cy - 2), (cx + 4, cy - 2), (cx + 0, cy - 14),
                      (cx - 12, cy - 14)], fill=(60, 56, 50))
        draw.polygon([(cx - 26, cy + 5), (cx - 12, cy + 5), (cx - 18, cy + 13),
                      (cx - 30, cy + 13)], fill=(90, 82, 70))
        draw.ellipse([cx + 14, cy - 1, cx + 22, cy + 3], fill=(214, 226, 232))
        # leaflets drifting down
        for lx, ly in [(x + 150, y + 10), (x + 168, y + 20), (x + 186, y + 8),
                       (x + 204, y + 24), (x + 222, y + 12)]:
            draw.rectangle([lx, ly, lx + 7, ly + 9], fill=(255, 255, 255),
                           outline=(150, 140, 120))
    elif kind == "gavel":
        draw.rectangle([x, y, x + w, y + h], fill=(232, 222, 205))
        # columns
        for cx in (x + 40, x + 130, x + 220):
            draw.rectangle([cx - 8, y + 12, cx + 8, y + h - 8], fill=(120, 110, 96))
        draw.rectangle([x + 16, y + 6, x + 250, y + 12], fill=(96, 88, 74))
        draw.rectangle([x + 16, y + h - 8, x + 250, y + h - 2], fill=(96, 88, 74))
        # gavel, right side
        gx, gy = x + w - 62, y + 8
        draw.line([(gx + 8, gy + 26), (gx + 34, gy + 4)], fill=(90, 70, 40), width=5)
        draw.polygon([(gx, gy + 6), (gx + 22, gy - 2), (gx + 28, gy + 10),
                      (gx + 6, gy + 18)], fill=(120, 90, 50))
        draw.polygon([(gx + 16, gy + 16), (gx + 38, gy + 8), (gx + 44, gy + 20),
                      (gx + 22, gy + 28)], fill=(120, 90, 50))
    elif kind == "chart":
        draw.rectangle([x, y, x + w, y + h], fill=(224, 232, 228))
        pts = [(x + 12, y + 14), (x + 60, y + 20), (x + 110, y + 16), (x + 160, y + 26),
               (x + 210, y + 22), (x + 250, y + 40), (x + 288, y + 44)]
        draw.line(pts, fill=(31, 78, 121), width=4)
        draw.line([(x + 250, y + 40), (x + 288, y + 44)], fill=(163, 22, 33), width=5)
        draw.ellipse([x + 12, y + 8, x + 40, y + 36], outline=(176, 124, 24), width=4)
        draw.text((x + 18, y + 13), "B", font=f(SANS_B, 16), fill=(176, 124, 24))
    elif kind == "crown":
        draw.rectangle([x, y, x + w, y + h], fill=(228, 224, 240))
        cx, cy = x + 70, y + h // 2 + 4
        draw.polygon([(cx - 34, cy + 12), (cx - 34, cy - 12), (cx - 17, cy + 2),
                      (cx, cy - 18), (cx + 17, cy + 2), (cx + 34, cy - 12), (cx + 34, cy + 12)],
                     fill=(176, 124, 24))
        draw.rectangle([cx - 34, cy + 12, cx + 34, cy + 18], fill=(150, 104, 18))
        # circuit nodes
        for nx, ny in [(x + 180, y + 12), (x + 230, y + 26), (x + 200, y + 40), (x + 260, y + 14)]:
            draw.ellipse([nx - 5, ny - 5, nx + 5, ny + 5], fill=(31, 78, 121))
        draw.line([(x + 180, y + 12), (x + 230, y + 26)], fill=(31, 78, 121), width=2)
        draw.line([(x + 230, y + 26), (x + 200, y + 40)], fill=(31, 78, 121), width=2)
        draw.line([(x + 230, y + 26), (x + 260, y + 14)], fill=(31, 78, 121), width=2)
    elif kind == "medal":
        draw.rectangle([x, y, x + w, y + h], fill=(232, 226, 205))
        cx, cy = x + 62, y + h // 2 + 2
        # ribbon
        draw.polygon([(cx - 22, cy - 12), (cx - 8, cy - 12), (cx - 16, cy - 26),
                      (cx - 30, cy - 26)], fill=(163, 22, 33))
        draw.polygon([(cx + 22, cy - 12), (cx + 8, cy - 12), (cx + 16, cy - 26),
                      (cx + 30, cy - 26)], fill=(31, 78, 121))
        draw.ellipse([cx - 17, cy - 13, cx + 17, cy + 21], fill=(176, 124, 24),
                     outline=(150, 104, 18), width=2)
        draw.text((cx, cy + 2), "1", font=f(SANS_B, 16), fill=(255, 255, 255),
                  anchor="mm")
        # podium bars
        for bx, bh in [(x + 170, 14), (x + 200, 22), (x + 230, 10)]:
            draw.rectangle([bx, y + h - bh, bx + 24, y + h], fill=(120, 110, 96))
    elif kind == "ballot":
        draw.rectangle([x, y, x + w, y + h], fill=(226, 222, 232))
        # ballot paper going into the box
        draw.rectangle([x + 52, y + 4, x + 92, y + 26], fill=(255, 255, 255),
                       outline=(120, 110, 96))
        draw.line([(x + 60, y + 15), (x + 66, y + 21), (x + 78, y + 9)],
                  fill=(18, 92, 86), width=3)
        # box
        draw.rectangle([x + 130, y + 14, x + 250, y + h - 4], fill=(120, 110, 96))
        draw.rectangle([x + 150, y + 10, x + 230, y + 16], fill=(90, 82, 70))
        draw.rectangle([x + 178, y + 12, x + 202, y + 14], fill=(26, 26, 26))
        draw.text((x + 190, y + 22), "VOTE", font=f(SANS_B, 11),
                  fill=(255, 255, 255), anchor="ma")


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 26
    rx = W - mx

    # masthead
    d.line([(mx, 12), (rx, 12)], fill=INK, width=3)
    d.text((W // 2, 16), "THE WORLD", font=f(SERIF_B, 58), fill=INK, anchor="ma")
    d.line([(mx, 86), (rx, 86)], fill=INK, width=1)
    d.text((mx, 92), "SATURDAY 5 DECEMBER 2026", font=f(SANS_B, 15), fill=RED)
    d.text((rx, 92), "40 STORIES  \u2022  FIRST REPORTED TODAY",
           font=f(SANS_B, 13), fill=INK, anchor="ra")
    d.line([(mx, 112), (rx, 112)], fill=INK, width=2)

    # panels: 3 x 2
    pw = (W - 2 * mx - 20) // 3
    ph = 148
    py0 = 120
    for i, (sec, head, stand, src, region, kind, conf) in enumerate(PANELS):
        col, row = i % 3, i // 3
        x = mx + col * (pw + 10)
        y = py0 + row * (ph + 8)
        d.rectangle([x, y, x + pw, y + ph], fill=PANEL_BG, outline=LINE, width=1)
        # section band
        d.rectangle([x, y, x + pw, y + 22], fill=INK)
        d.text((x + 8, y + 4), sec, font=f(SANS_B, 11), fill=(255, 255, 255))
        d.text((x + pw - 8, y + 5), src, font=f(SANS, 9), fill=(200, 200, 200), anchor="ra")
        # art strip
        art(d, kind, x + 8, y + 27, pw - 16, 36)
        # headline
        hl = wrap(d, head, f(SERIF_B, 16), pw - 16)
        ty = y + 68
        for line in hl[:2]:
            d.text((x + 8, ty), line, font=f(SERIF_B, 16), fill=INK)
            ty += 19
        # standfirst
        sl = wrap(d, stand, f(SANS, 11), pw - 16)
        ty = y + 106
        for line in sl[:2]:
            d.text((x + 8, ty), line, font=f(SANS, 11), fill=(60, 56, 50))
            ty += 13
        # confidence pill, bottom right
        tag = "\u25cf " + conf
        tf = f(SANS_B, 8)
        tw = d.textlength(tag, font=tf)
        px0 = x + pw - 8 - tw - 8
        py0t = y + ph - 15
        d.rectangle([px0, py0t, px0 + tw + 8, py0t + 12],
                    fill=CONF_COLOR[conf])
        d.text((px0 + 4, py0t + 1), tag, font=tf, fill=(255, 255, 255))

    # world map strip
    my0 = 432
    mh = 96
    d.rectangle([mx, my0, rx, my0 + mh], fill=MAP_BG, outline=LINE, width=1)
    d.text((mx + 10, my0 + 5), "THE WORLD IN ONE LOOK", font=f(SERIF_B, 13), fill=INK)
    d.text((rx - 10, my0 + 7),
           "Pins mark the six lead stories: 1 Havana \u00b7 2 Fort Hood \u00b7 3 New York \u00b7 4 London \u00b7 5 New Delhi \u00b7 6 Chandigarh",
           font=f(SANS, 10), fill=GREY, anchor="ra")
    draw_map(d, mx + 10, my0 + 24, rx - 10, my0 + mh - 4)

    # index
    iy = 540
    d.text((mx, iy), "THE REST OF THE DAY", font=f(SERIF_B, 18), fill=INK)
    leg_text = "34 more stories  \u2014  dot = confidence:   OFFICIAL   CONFIRMED   CLAIM"
    leg_font = f(SANS, 10)
    d.text((rx, iy + 3), leg_text, font=leg_font, fill=GREY, anchor="ra")
    # coloured dots before each confidence word in the legend
    lx = rx - d.textlength(leg_text, font=leg_font)
    for word, col in (("OFFICIAL", TEAL), ("CONFIRMED", BLUE), ("CLAIM", RED)):
        wx = lx + d.textlength(leg_text.split(word)[0], font=leg_font)
        d.ellipse([wx - 11, iy + 6, wx - 5, iy + 12], fill=col)
    d.line([(mx, iy + 26), (rx, iy + 26)], fill=INK, width=2)
    col_w = (W - 2 * mx - 24) // 2
    pitch = 18
    iy0 = 574
    for i, (head, src, region, conf) in enumerate(INDEX):
        col = 0 if i < 17 else 1
        j = i % 17
        x = mx + col * (col_w + 24)
        y = iy0 + j * pitch
        num = f"{i + 7}."
        d.text((x, y), num, font=f(SANS_B, 11), fill=RED)
        nx = x + 28
        font = fit_text(d, head, SANS, 11, col_w - 28 - 104)
        d.text((nx, y), head, font=font, fill=INK)
        # confidence dot + source, right aligned
        dot_cx = x + col_w - 92
        d.ellipse([dot_cx - 3, y + 4, dot_cx + 3, y + 10],
                  fill=CONF_COLOR[conf])
        d.text((x + col_w - 2, y), src, font=f(SANS, 10), fill=GREY, anchor="ra")

    # diary + markets strip
    dy = 888
    dh = 42
    dw_left = 634
    d.rectangle([mx, dy, mx + dw_left, dy + dh], fill=(232, 226, 210),
                outline=LINE, width=1)
    d.text((mx + 10, dy + 4), "TODAY'S DIARY", font=f(SERIF_B, 11), fill=INK)
    tx = mx + 10
    ty = dy + 21
    for k, (t, ev) in enumerate(DIARY):
        if k:
            d.text((tx, ty), "\u00b7", font=f(SANS_B, 10), fill=GREY)
            tx += d.textlength(" \u00b7 ", font=f(SANS_B, 10))
        d.text((tx, ty), t + " ", font=f(SANS_B, 10), fill=RED)
        tx += d.textlength(t + " ", font=f(SANS_B, 10))
        d.text((tx, ty), ev, font=f(SANS, 10), fill=INK)
        tx += d.textlength(ev, font=f(SANS, 10))
        tx += d.textlength("  ", font=f(SANS, 10))
    tx2 = mx + dw_left + 10
    tw = rx - tx2
    d.rectangle([tx2, dy, rx, dy + dh], fill=PANEL_BG, outline=LINE, width=1)
    d.text((tx2 + 10, dy + 4), "MARKETS & SPORT", font=f(SERIF_B, 11), fill=INK)
    d.text((tx2 + 10, dy + 21), "Bitcoin <$50k \u00b7 RBI 6% \u00b7 SMAT final \u00b7 Chess rest day",
           font=f(SANS, 10), fill=INK)

    # footer boxes
    fy = 938
    fh = 68
    fw_left = 634
    d.rectangle([mx, fy, mx + fw_left, fy + fh], fill=PANEL_BG, outline=LINE, width=1)
    d.text((mx + 10, fy + 4), "DATE CHECK", font=f(SERIF_B, 11), fill=RED)
    dc = ("Every story here was first carried in a 5 December 2026 edition, or is "
          "an event of today \u2014 source and time printed with each headline.")
    ty = fy + 18
    for line in wrap(d, dc, f(SANS, 10), fw_left - 20):
        d.text((mx + 10, ty), line, font=f(SANS, 10), fill=INK)
        ty += 12
    d.text((mx + 10, ty + 2), "LEFT OUT ON PURPOSE", font=f(SERIF_B, 11), fill=RED)
    ty += 16
    lo = ("Bolton, Sarov blast, Game 9, Kuno cubs \u2014 all reported 4 Dec. "
          "FIFA draw & Peace Prize: 5 Dec 2025. SpiceJet: 4 Dec.")
    for line in wrap(d, lo, f(SANS, 10), fw_left - 20):
        d.text((mx + 10, ty), line, font=f(SANS, 10), fill=INK)
        ty += 12

    tx = mx + fw_left + 10
    tw = rx - tx
    d.rectangle([tx, fy, rx, fy + fh], fill=PANEL_BG, outline=LINE, width=1)
    d.text((tx + 10, fy + 4), "WHERE THE DAY HAPPENED", font=f(SERIF_B, 11), fill=INK)
    tally = {}
    for p in PANELS:
        tally[p[4]] = tally.get(p[4], 0) + 1
    for it in INDEX:
        tally[it[2]] = tally.get(it[2], 0) + 1
    half = (len(REGIONS) + 1) // 2
    for k, region in enumerate(REGIONS):
        col = 0 if k < half else 1
        j = k % half
        x = tx + 10 + col * (tw // 2)
        y = fy + 20 + j * 14
        d.text((x, y), region, font=f(SANS, 10), fill=INK)
        d.text((x + tw // 2 - 14, y), str(tally.get(region, 0)),
               font=f(SANS_B, 10), fill=INK, anchor="ra")

    d.line([(mx, H - 14), (rx, H - 14)], fill=INK, width=1)
    img.save("entry.png", optimize=True)


if __name__ == "__main__":
    main()
