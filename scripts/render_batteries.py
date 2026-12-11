"""Render the themed battery artwork and all charge frames. Requires Pillow."""

from argparse import ArgumentParser
from pathlib import Path
import json
import math
from random import Random

from PIL import Image, ImageColor, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SCALE = 5
SIZE = (96, 64)
ARTWORK_PATH = "themed"


def mix(a, b, amount):
    return tuple(round(x + (y - x) * amount) for x, y in zip(ImageColor.getrgb(a), ImageColor.getrgb(b)))


class Art:
    def __init__(self):
        self.image = Image.new("RGBA", tuple(v * SCALE for v in SIZE))
        self.draw = ImageDraw.Draw(self.image)

    def _scale(self, values):
        return tuple(round(v * SCALE) for v in values)

    def shape(self, kind, box, fill, outline=None, width=1, radius=4):
        box = self._scale(box)
        options = dict(fill=fill, outline=outline, width=max(1, round(width * SCALE)))
        if kind == "ellipse":
            self.draw.ellipse(box, **options)
        elif kind == "rect":
            self.draw.rectangle(box, **options)
        else:
            self.draw.rounded_rectangle(box, round(radius * SCALE), **options)

    def poly(self, points, fill, outline=None, width=1):
        self.draw.polygon([self._scale(point) for point in points], fill=fill)
        if outline:
            self.line([*points, points[0]], outline, width)

    def line(self, points, fill, width=1):
        self.draw.line([self._scale(point) for point in points], fill=fill,
                       width=max(1, round(width * SCALE)), joint="curve")

    def arc(self, box, start, end, color, width=1):
        self.draw.arc(self._scale(box), start, end, fill=color, width=max(1, round(width * SCALE)))

    def dot(self, x, y, r, color):
        self.shape("ellipse", (x-r, y-r, x+r, y+r), color)

    def star(self, x, y, r, color, arms=4, angle=-90):
        points = []
        for i in range(arms * 2):
            a = math.radians(angle + i * 180 / arms)
            length = r if i % 2 == 0 else r * .43
            points.append((x + math.cos(a) * length, y + math.sin(a) * length))
        self.poly(points, color)

    def bar(self, box, level, palette, kind="round", radius=6, vertical=False,
            cells=0, decorate=None):
        """Paint an empty well and reveal its decorated fill behind a charge mask."""
        x0, y0, x1, y1 = box
        ink, rim, low, high = palette
        self.shape(kind, box, ink, rim, 1.35, radius)
        inset = 3.3
        inner = x0+inset, y0+inset, x1-inset, y1-inset
        x, y, right, bottom = inner
        fill = Art()
        for row in range(round(y * SCALE), round(bottom * SCALE) + 1):
            t = (row / SCALE - y) / max(1, bottom - y)
            fill.draw.line((round(x*SCALE), row, round(right*SCALE), row),
                           fill=mix(high, low, max(0, min(1, t))))
        if decorate:
            decorate(fill, inner)
        mask = Image.new("L", self.image.size)
        mask_draw = ImageDraw.Draw(mask)
        scaled = self._scale(inner)
        if kind == "ellipse":
            mask_draw.ellipse(scaled, fill=255)
        elif kind == "rect":
            mask_draw.rectangle(scaled, fill=255)
        else:
            mask_draw.rounded_rectangle(scaled, round(max(1, radius - 2) * SCALE), fill=255)
        if level == 0:
            return
        if vertical:
            cutoff = round((bottom - (bottom-y) * level / 10) * SCALE)
            mask_draw.rectangle((0, 0, mask.width, cutoff-1), fill=0)
        else:
            cutoff = round((x + (right-x) * level / 10) * SCALE)
            mask_draw.rectangle((cutoff+1, 0, mask.width, mask.height), fill=0)
        if cells:
            for n in range(1, cells):
                fraction = n / cells
                if vertical:
                    mark = round((y + (bottom-y) * fraction) * SCALE)
                    mask_draw.rectangle((0, mark-3, mask.width, mark+3), fill=0)
                else:
                    mark = round((x + (right-x) * fraction) * SCALE)
                    mask_draw.rectangle((mark-3, 0, mark+3, mask.height), fill=0)
        self.image.paste(fill.image, (0, 0), mask)

    def export(self):
        return self.image.resize((384, 256), Image.Resampling.LANCZOS)


def frame(a, box, level, palette, *, tip=True, vertical=False, kind="round", radius=6,
          cells=0, decorate=None):
    x0, y0, x1, y1 = box
    ink, rim, _, high = palette
    if tip:
        if vertical:
            mid = (x0+x1)/2
            a.shape("round", (mid-6, y0-5, mid+6, y0+4), rim, ink, 1, 2)
        else:
            mid = (y0+y1)/2
            a.shape("round", (x1-4, mid-5, x1+5, mid+5), rim, ink, 1, 2)
    a.bar(box, level, palette, kind, radius, vertical, cells, decorate)


def ring(a, level, palette, *, x=48, y=32, radius=22, segments=0, start=-90, span=360):
    ink, rim, low, high = palette
    box = x-radius, y-radius, x+radius, y+radius
    a.shape("ellipse", box, ink, rim, 1.5)
    track = x-radius+5, y-radius+5, x+radius-5, y+radius-5
    if segments:
        for step in range(segments):
            left = start + step * span / segments
            right = left + span / segments - 6
            a.arc(track, left, right, mix(ink, rim, .33), 5)
            lit = min(right, start + level * span / 10)
            if lit > left:
                a.arc(track, left, lit, high, 5)
    else:
        a.arc(track, start, start+span, mix(ink, rim, .33), 5)
        if level:
            a.arc(track, start, start+level*span/10, high, 5)
    a.dot(x, y, 6, low)
    a.dot(x, y-1, 3, high)


def bolt(a, x, y, size, color, outline=None):
    a.poly([(x+size*.12,y-size), (x-size*.63,y+size*.10), (x-size*.12,y+size*.10),
            (x-size*.27,y+size), (x+size*.65,y-size*.19), (x+size*.11,y-size*.19)],
           color, outline, 1.25)


def colorway(low, high, ink="#242739", rim="#f6f4ed"):
    return ink, rim, low, high


def swatch(i, colors, ink, rim):
    low, high = colors[i % len(colors)]
    return colorway(low, high, ink, rim)


def candy(a, i, level, vertical):
    palette = swatch(i, [
        ("#ea4377","#ffbedd"),("#eaa32c","#ffeb87"),("#43bfa1","#b5ffdf"),
        ("#a951cb","#e0a3f7"),("#2298d2","#a0edff"),("#f57859","#ffdca7"),
        ("#56ab51","#c1f482"),("#c53558","#ffa8ae"),("#e0a76a","#fff6d6"),
        ("#684285","#c3a5df"),("#ef67ad","#ffd0e9"),("#5bb0e6","#e3b2ff")],
        "#3b2046", "#fff0f8")
    ink, rim, low, high = palette

    def sugar(fill, box):
        x, y, right, bottom = box
        if i in (7, 9, 15, 16):
            for shift in range(-30, 85, 9):
                fill.line([(x+shift, bottom), (x+shift+21, y)], rim, 2)
        else:
            rng = Random(i)
            for _ in range(20):
                px, py = rng.uniform(x, right), rng.uniform(y, bottom)
                if i == 17:
                    fill.line([(px, py), (px+2, py-3)], rng.choice(("#ffffff","#ff537e","#634de3")), 1.5)
                else:
                    fill.dot(px, py, rng.uniform(.35, 1.1), rim)

    if i in (1, 4, 6, 13, 14, 18):
        a.bar((28 if i != 18 else 29, 10, 68, 53), level, palette,
              "round" if i == 18 else "ellipse", 6, vertical, decorate=sugar)
        if i in (6, 13, 14):
            a.shape("round", (46, 50, 50, 61), "#fff4da", ink, 1, 2)
            if i == 13:
                a.arc((36, 19, 61, 42), 0, 303, rim, 2)
                a.arc((41, 24, 56, 37), -50, 260, rim, 2)
        if i == 1:
            for end in (20, 75):
                a.poly([(end, 29), (end+3, 24), (end+6, 31), (end+3, 36)], high)
        if i == 4:
            a.star(32, 16, 5, "#fdf6ff")
        if i == 18:
            a.line([(34, 18), (59, 18), (64, 23)], rim, 1.5)
    elif i in (5, 15, 19):
        box = (32, 12, 64, 55) if vertical or i == 19 else (16, 18, 80, 46)
        x, y, right, _ = box
        a.shape("round", ((x+right)/2-8, y-4, (x+right)/2+8, y+3), low, rim, 1.2, 2)
        a.bar(box, level, palette, "round", 8, vertical or i == 19, decorate=sugar)
    else:
        box = (20, 16, 76, 48)
        if i in (0, 2, 3, 7, 8, 10, 16):
            for left, edge in ((20, 7), (76, 89)):
                a.poly([(left, 26), (edge, 18), (edge+(-2 if edge>48 else 2), 32),
                        (edge, 46), (left, 38)], low, rim, 1.25)
                a.line([(edge, 22), (left, 31), (edge, 43)], high, 1.2)
        elif i == 11:
            for x, y, r in ((22,34,13),(30,23,12),(49,16,12),(67,21,13),(76,33,12)):
                a.dot(x, y, r, high)
        elif i == 12:
            for x in (25,48,71):
                a.shape("round", (x-11, 11, x+11, 53), "#fff3ed", low, 1.4, 9)
        a.bar(box, level, palette, "round", 10 if i != 9 else 4, decorate=sugar)
        if i in (2, 8, 12):
            a.line([(25,19), (68,19)], high, 1.3)


def cosmic(a, i, level, vertical):
    palette = swatch(i, [
        ("#8757ef","#e5baff"),("#3858cf","#9ee9ff"),("#6e79b4","#e9e9fb"),
        ("#218eb7","#72f8fb"),("#e84660","#ffb584"),("#4169e1","#8aecff"),
        ("#7852dd","#ffdfa8"),("#7874ec","#f4c3ff"),("#e25a3f","#ffd070"),
        ("#4948ba","#9e83ff")], "#19182f", "#c8c9f9")
    ink, rim, low, high = palette

    def stars(fill, box):
        x, y, right, bottom = box
        rng = Random(90+i)
        for n in range(21):
            px, py = rng.uniform(x, right), rng.uniform(y, bottom)
            if n % 7 == 0:
                fill.star(px, py, 2.8, "#fff7df")
            else:
                fill.dot(px, py, .65, "#fff7df")

    if i in (2, 4, 5, 11, 12, 13, 16):
        if i in (4, 5, 13, 16):
            for n in range(10):
                angle = n * math.tau / 10
                x,y = 48+26*math.cos(angle), 32+26*math.sin(angle)
                a.star(x,y,2.6 if i != 13 else 1.3, high)
        a.bar((25, 9, 71, 55), level, palette, "ellipse", decorate=stars)
        if i in (2, 11):
            for x,y,r in ((39,24,2),(53,36,4),(56,20,2),(39,42,3)):
                a.shape("ellipse",(x-r,y-r,x+r,y+r),None,rim,.65)
        elif i in (12, 13, 16):
            a.arc((18, 5, 78, 59), 23, 307, rim, 1.35)
            a.dot(76, 20, 2.8, high)
    elif vertical or i in (10, 18):
        a.poly([(48, 4), (60, 17), (60, 39), (69, 55), (57, 51), (39, 51),
                (27, 55), (36, 39), (36, 17)], low, rim, 1.4)
        a.bar((38, 16, 58, 50), level, palette, "round", 7, True, decorate=stars)
        a.star(48, 56, 4, high)
    elif i == 17:
        for x, y, r in ((19, 34, 12), (31, 23, 16), (48, 31, 19), (67, 35, 14), (79, 29, 9)):
            a.dot(x, y, r, low)
        a.bar((13, 21, 84, 47), level, palette, "ellipse", decorate=stars)
        for x, y, r in ((23, 21, 5), (48, 13, 2), (67, 31, 4), (79, 43, 3)):
            a.star(x, y, r, "#ffedfa")
    else:
        if i in (1, 3, 6, 7, 19):
            for x,y,r in ((13,22,4),(22,53,2),(77,48,3),(84,13,4),(65,10,2)):
                a.star(x,y,r,high)
        if i in (1, 7):
            a.arc((7,16,89,51), 8, 345, rim, 2)
        if i in (3, 8, 19):
            for dy in (-8, 0, 8):
                a.line([(7, 32+dy), (25, 28+dy)], high, 2)
        a.bar((19, 17, 78, 47), level, palette, "ellipse" if i in (1,3,7) else "round",
              11, decorate=stars)
        if i in (0, 8, 9):
            a.star(72, 18, 6, high)


def face(a, i, level, vertical):
    palette = swatch(i, [
        ("#f29235","#ffe67d"),("#e78448","#ffd29d"),("#937bd6","#d9c8ff"),
        ("#f36b3b","#ffd378"),("#43a5b8","#a2f2e5"),("#e88a31","#ffe287"),
        ("#56ab95","#b5f6d4"),("#e75988","#ffd0dd"),("#d8a537","#fff3a9"),
        ("#e47a36","#ffc47f")], "#34273e", "#fff1cd")
    _, rim, low, high = palette
    box = (25, 8, 71, 55) if vertical or i not in (3, 7, 12, 18) else (17, 11, 79, 53)
    kind = "round" if i in (4, 9, 12, 15, 16) else "ellipse"
    a.bar(box, level, palette, kind, 13, vertical=vertical)
    center, y = 48, 29
    if i == 4:
        for x in (39, 57):
            a.shape("round", (x-7,y-5,x+7,y+4), "#222337", rim, .9, 2)
        a.line([(45,y-3),(51,y-3)], rim, 1.3)
    else:
        for eye, x in enumerate((39, 57)):
            if i in (2, 7, 19) or i in (1, 15) and eye == 1:
                a.arc((x-4,y-2,x+4,y+5), 175, 360, rim, 2.4)
            elif i == 13:
                a.star(x,y,5,rim)
            elif i == 14:
                a.dot(x-2,y-2,3,"#ff6d8c")
                a.dot(x+2,y-2,3,"#ff6d8c")
                a.poly([(x-5,y-1),(x+5,y-1),(x,y+5)], "#ff6d8c")
            elif i == 10:
                a.line([(x-3,y-3),(x+3,y+3)],rim,1.7)
                a.line([(x-3,y+3),(x+3,y-3)],rim,1.7)
            else:
                a.shape("ellipse", (x-2,y-4,x+2,y+3), rim)
                if i in (8, 9, 16):
                    a.line([(x-4,y-6),(x+3,y-5 if i==8 else y-3)],rim,1.6)
    if i in (3, 5, 7, 10, 18):
        wide = 10 if i != 5 else 4
        a.shape("round",(center-wide, 35, center+wide, 43), "#433046", rim, 1.1, 3)
        if i in (3, 7, 18):
            a.line([(center-wide+2,37),(center+wide-2,37)], "#fff6e3", 1.2)
    elif i in (9, 16):
        a.arc((41,36,55,47), 203, 340, rim, 1.8)
    else:
        wide = 8 if i != 19 else 4
        a.arc((center-wide,32,center+wide,42), 8, 172, rim, 1.9)
    if i in (0, 6, 11, 14, 17):
        for x in (34,62):
            a.dot(x, 35, 2.4, "#ff829e")
    if i in (3, 12, 13, 17):
        a.star(73, 14, 4, high)
    if i == 2:
        a.dot(71,13,3,high)
        a.dot(78,8,2,rim)


def essentials(a, i, level, vertical):
    shades = [("#4580ba","#b2e5fa"),("#49a383","#9ff8c8"),("#9c7abc","#e8cff7"),
              ("#d58a56","#ffe2a7"),("#528baa","#c5edfd")]
    palette = swatch(i, shades, "#242d3d", "#eff7fa")
    ink, rim, low, high = palette
    if i in (12, 13):
        ring(a, level, palette, segments=8 if i==12 else 0, span=300 if i==12 else 360)
        return
    boxes = [(19,17,73,47),(8,21,83,43),(14,15,78,49),(25,17,67,47),(12,15,82,49),
             (12,17,80,47),(15,16,78,48),(9,18,83,46),(8,24,84,40),(20,15,73,49),
             (11,19,81,45),(16,15,77,49)]
    box = (34,10,62,56) if vertical else boxes[i % len(boxes)]
    if i == 15:
        box = (29,12,67,55)
    radius = {0:4,1:3,2:12,3:5,4:5,8:3,9:3,10:13,11:4,15:3,18:3,19:5}.get(i, 7)
    cells = {5:2,6:3,7:5,8:8,9:2,11:4,14:5,15:3,19:10}.get(i, 0)
    x,y,right,bottom = box
    if i in (6, 9, 11, 16, 17):
        a.shape("round", (x-3,y-3,right+3,bottom+3), low, rim, 1, radius+1)
    frame(a, box, level, palette, tip=i not in (4, 8, 11, 19), vertical=vertical,
          kind="rect" if i in (11,15,18) else "round", radius=radius, cells=cells)
    if i == 18:
        for py in (y+7,bottom-7):
            a.dot(right+7, py, 2, high)
    if i in (4, 16, 17):
        a.line([(x+4,y+2),(right-4,y+2)], high, 1.3)


def energy(a, i, level, vertical):
    palette = swatch(i, [
        ("#f48b29","#ffe484"),("#e7a928","#fff18b"),("#38c0d5","#b3fff3"),
        ("#ab72ee","#edceff"),("#75be32","#e9ff8c"),("#ed4955","#ff9e79"),
        ("#2887dc","#91eeff")], "#26263e", "#f9f4d9")
    ink, rim, low, high = palette
    if i in (12,13):
        ring(a, level, palette, segments=8 if i==12 else 0)
        bolt(a,48,32,9,rim,ink)
    elif i in (1,4,8,16):
        bolt(a,48,32,28,ink,rim)
        mask = Art()
        bolt(mask,48,32,24, high)
        region = Image.new("L", mask.image.size)
        if level:
            ImageDraw.Draw(region).rectangle((0,round((57-49*level/10)*SCALE),
                                               region.width,region.height),fill=255)
        a.image.paste(mask.image,(0,0),Image.composite(mask.image.getchannel("A"),Image.new("L",region.size),region))
        a.star(68 if i!=16 else 23, 19, 5, low)
        if i == 8:
            bolt(a, 25, 42, 12, low, rim)
            a.arc((56, 31, 91, 56), 201, 326, rim, 1.5)
    elif vertical:
        for x in (24, 72):
            a.line([(x,49),(x,40),(48,19)],low,3)
            a.dot(x,49,3,rim)
        frame(a,(34,10,62,57),level,palette,vertical=True,radius=4,cells=4)
    else:
        for n in range(2 if i in (5,7,9,17) else 3):
            y=19+n*12
            a.line([(7,y+7),(14+n*3,y),(28,y)],low,2.7)
            a.dot(7,y+7,2,rim)
        if i in (2,6,10,18):
            a.poly([(29,14),(75,14),(89,32),(75,50),(29,50),(18,32)],low,rim,1.4)
        frame(a,(23,17,80,47),level,palette,tip=i in (5,7,11),radius=4 if i%3 else 12,
              cells=5 if i in (5,7,9,11,17) else 0)
        if i in (3,6,10,17):
            a.line([(31,33),(40,33),(44,25),(49,39),(55,30),(69,30)],rim,1.8)
        else:
            bolt(a,71,31,9,rim,ink)


def metallic(a, i, level, vertical):
    palette = swatch(i, [
        ("#748191","#dce6ea"),("#bf8b32","#ffe9a5"),("#b97175","#ffd3c8"),
        ("#8d99aa","#f6fdff"),("#535765","#b7c2d0"),("#7c98aa","#d8f5ff"),
        ("#ab5333","#fec088"),("#65758a","#c5ddf5"),("#97714b","#f4d3a3"),
        ("#79888c","#d5e6ec")], "#262632", "#f4eee5")
    ink, rim, low, high = palette
    if i in (12,13):
        ring(a, level, palette, segments=10 if i==12 else 0, span=300)
        for angle in (45,135,225,315):
            x,y=48+19*math.cos(math.radians(angle)),32+19*math.sin(math.radians(angle))
            a.dot(x,y,1.2,rim)
        return
    x,y,right,bottom = (30,11,66,57) if vertical else (12,14,84,50)
    if i == 10:
        a.poly([(15,32),(27,11),(66,11),(82,32),(66,53),(27,53)],low,rim,1.5)
        a.line([(27,11),(34,19),(62,19),(66,11)],high,1.6)
        a.bar((25,20,71,44),level,palette,"round",8)
        return
    radius = 12 if i in (2,3,5,9,11,17) else 5
    a.shape("round",(x,y,right,bottom),low,rim,1.5,radius)
    for tick in range(4):
        edge = x+5+tick*2 if i not in (6,8,16) else x+5+tick*4
        a.line([(edge,y+5),(edge,bottom-5)],high,.85)
    for sx in (x+5,right-5):
        for sy in (y+5,bottom-5):
            a.dot(sx,sy,1.8,ink)
            a.line([(sx-1,sy),(sx+1,sy)],rim,.6)

    def brushing(fill, box):
        x0,y0,x1,y1=box
        for n in range(1,8):
            py=y0+(y1-y0)*n/8
            fill.line([(x0,py),(x1,py)],mix(high,low,n/10),.5)

    box=(x+6,y+8,right-6,bottom-8) if vertical else (x+12,y+7,right-12,bottom-7)
    frame(a,box,level,palette,tip=False,vertical=vertical,radius=5,
          cells=4 if i in (4,7,11,14,18,19) else 0,decorate=brushing)
    if i in (6,8,15,16,18):
        for px in (x+4,right-4):
            for py in range(y+10,bottom-5,5):
                a.arc((px-3,py-3,px+3,py+3), 0, 200, high, 1.4)
    if i == 16:
        for px in range(x+15,right-11,7):
            a.line([(px,bottom-3),(px+3,bottom-6)],rim,1.2)


def leaf(a, x, y, length, width, angle, fill, vein):
    theta = math.radians(angle)
    dx,dy = math.cos(theta),math.sin(theta)
    nx,ny = -dy,dx
    points = [(x,y),(x+length*.35*dx+width*nx,y+length*.35*dy+width*ny),
              (x+length*.65*dx+width*.65*nx,y+length*.65*dy+width*.65*ny),
              (x+length*dx,y+length*dy),
              (x+length*.55*dx-width*nx,y+length*.55*dy-width*ny),
              (x+length*.28*dx-width*.62*nx,y+length*.28*dy-width*.62*ny)]
    a.poly(points,fill)
    if vein:
        a.line([(x,y),(x+length*.8*dx,y+length*.8*dy)],vein,.9)


def nature(a, i, level, vertical):
    palette = swatch(i, [
        ("#51703a","#b6ed7b"),("#4b8b58","#a8e7a0"),("#566c64","#b3d4aa"),
        ("#257f57","#97e780"),("#e7a638","#fff199"),("#976344","#eac48b"),
        ("#388e9b","#a2e5da"),("#417480","#abe7d8"),("#cf6345","#ffd67f"),
        ("#b7659e","#ffd1db"),("#4b9bb1","#aef3f0")], "#253831", "#f5f8db")
    ink,rim,low,high=palette
    if i in (4,9,12,13):
        for n in range(10):
            angle = n*36
            theta = math.radians(angle)
            leaf(a,48+17*math.cos(theta),32+17*math.sin(theta),11,3.6,angle,
                 low if n%2 or i==12 else high, None)
        ring(a,level,palette,segments=6 if i==12 else 0)
        if i == 13:
            a.poly([(48,22),(55,33),(52,39),(44,39),(41,33)],high,rim,1)
    elif vertical or i in (5,10):
        for py in (19,31,43,52):
            for direction in (1,-1):
                leaf(a,48,py,25 if i==14 else 18,4,-90+direction*50,low,high)
        frame(a,(39,8,57,57),level,palette,tip=False,vertical=True,radius=4,cells=5 if i in (5,15) else 0)
    elif i == 18:
        a.poly([(10,43),(26,25),(36,28),(52,15),(67,21),(86,43)], "#b87959",rim,1.3)
        a.bar((18,29,78,49),level,colorway("#c7805b","#ffe6aa",ink,rim),"round",9)
        a.dot(74,15,7,"#ffcd77")
    elif i in (2,6,7,11,19):
        for n,(x,y,r) in enumerate(((20,40,10),(75,35,15),(61,47,10))):
            a.shape("ellipse",(x-r,y-r,x+r,y+r),low,rim,1.2)
        a.bar((16,15,79,49),level,palette,"ellipse" if i!=11 else "round",12)
        for n in range(3):
            y=42+n*3
            a.arc((22,y-4,78,y+4),14,158,high,.8)
        if i == 11:
            a.poly([(19,28),(32,13),(41,24),(56,8),(71,28)],low,rim,1.1)
    else:
        for x,y,angle,length in ((22,31,222,21),(32,28,250,18),(51,22,282,14),(68,25,310,20),
                                  (76,37,11,13),(62,45,65,15),(32,43,138,21)):
            leaf(a,x,y,length,4 if i!=8 else 7,angle,low,high)
        a.bar((18,18,78,46),level,palette,"ellipse",10)
        a.line([(24,34),(43,30),(71,30)],rim,1)
        for x in (36,49,61):
            a.line([(x,31),(x+5,24)],rim,.85)


def neon(a, i, level, vertical):
    palette = swatch(i, [
        ("#5aab35","#baff6a"),("#fb326a","#ff9bdf"),("#7851ee","#c9a9ff"),
        ("#17a3e4","#80f3ff"),("#9cc321","#e9ff66"),("#d44ab8","#ff8ee5"),
        ("#28bf9d","#94ffcc"),("#df8d42","#ffe18a"),("#3972ee","#81cfff"),
        ("#9b49bf","#ff9bdf")], "#16172e", "#f3eaff")
    ink,rim,low,high=palette
    if i in (4,12,13):
        ring(a,level,palette,segments=10 if i==12 else 0)
        a.shape("ellipse",(21,5,75,59),None,low,1.2)
        a.shape("ellipse",(18,2,78,62),None,mix(low,ink,.5),.8)
        a.star(48,32,7,high)
        return
    x,y,right,bottom=(34,9,62,55) if vertical else (15,15,80,49)
    shell = [(x+7,y),(right-7,y),(right,y+7),(right,bottom-7),(right-7,bottom),
             (x+7,bottom),(x,bottom-7),(x,y+7)]
    for width,color in ((7,mix(ink,low,.37)),(4,mix(ink,low,.68)),(1.4,high)):
        a.poly(shell,ink,color,width)
    a.bar((x+3,y+3,right-3,bottom-3),level,(ink,low,low,high),"round",4,vertical,
          cells=7 if i in (2,8,14,15,16,19) else 0)
    for side in (-1,1):
        edge = x if side == -1 else right
        py=24 if side==-1 else 39
        a.line([(edge,py),(edge+5*side,py),(edge+10*side,py-5)],low,1.8)
        a.dot(edge+10*side,py-5,2.1,high)
    if i in (1,5,7,17):
        a.line([(x+6,35),(x+15,35),(x+21,27),(x+26,38),(right-8,30)],rim,1.4)
    if i == 10:
        for px in (33,48,63):
            a.dot(px, y+5, 2.3, high)
    if i == 17:
        a.arc((29,12,81,50), 202, 325, high, 1.7)
        a.arc((18,18,75,54), 28, 149, high, 1.4)


def patterns(a, i, level, vertical):
    palette = swatch(i, [
        ("#b05672","#ffc0c9"),("#604dab","#bfc3ff"),("#2a8f91","#9de8d8"),
        ("#a87242","#ffe9ba"),("#477ea3","#bce8f9"),("#7176b4","#e3cbff")],
        "#283049", "#fef6eb")
    ink,rim,low,high=palette
    if i in (12,13):
        ring(a,level,palette,segments=12,start=-90)
        for n in range(12):
            angle = math.tau * n / 12
            x,y=48+15*math.cos(angle),32+15*math.sin(angle)
            a.line([(48,32),(x,y)], ink if n%2 else rim, 1.2)
        a.dot(48,32,5,high)
        return

    def weave(fill, box):
        x,y,right,bottom=box
        color = ink if i%3==0 and i != 15 else rim
        if i in (0,3,7,14,19):
            for j in range(-60,100,6 if i==3 else 9):
                tilt=0 if i in (3,14) else 33
                fill.line([(x+j,bottom),(x+j+tilt,y)],color,1.3 if i==3 else 2)
                if i in (7,19):
                    fill.line([(x+j,y),(x+j+tilt,bottom)],color,1.1)
        elif i in (1,2,6,11,15,17,18):
            size = 7 if i in (1,11,15,17) else 5
            rng = Random(70+i)
            for col,px in enumerate(range(int(x)-2,int(right)+3,size)):
                for row,py in enumerate(range(int(y)-2,int(bottom)+3,size)):
                    if i in (1,15):
                        if (row + col*(i==1))%2 == 0:
                            fill.shape("rect",(px,py,px+size,py+size),color)
                    elif i in (11,17):
                        if i == 11 or (row % 2 == 0 and col % 2 == 0):
                            span = size if i == 11 else 2*size
                            fill.shape("rect",(px,py,px+span,py+span),None,color,1 if i == 11 else 2)
                    elif i in (6,18):
                        fill.dot(px+rng.randint(-2,2), py+rng.randint(-2,2),
                                 rng.choice((.7,1.1,1.7)), color)
                    else:
                        fill.dot(px,py,1.3,color)
        elif i == 9:
            for col,px in enumerate(range(int(x)-5,int(right)+6,8)):
                for py in range(int(y)-8+(col%2)*5,int(bottom)+8,10):
                    pts=[(px+5*math.cos(n*math.pi/3),py+5*math.sin(n*math.pi/3)) for n in range(6)]
                    fill.line([*pts,pts[0]],color,1.15)
        else:
            for row,py in enumerate(range(int(y)-5,int(bottom)+8,7)):
                if i in (8,10):
                    for px in range(int(x)-7,int(right)+5,11):
                        fill.arc((px,py-4,px+11,py+5), 0 if i==8 or row%2==0 else 180,
                                 180 if i==8 or row%2==0 else 360, color, 1.8)
                else:
                    points=[(px,py+(3 if (col+(row if i==5 else 0))%2 else -2))
                            for col,px in enumerate(range(int(x)-8,int(right)+10,8 if i == 16 else 5))]
                    fill.line(points,color,2)

    box=(31,8,65,57) if vertical else (11,15,83,49)
    kind="ellipse" if i in (2,8,10,18) else "rect" if i in (1,7,11,15,17) else "round"
    frame(a,box,level,palette,tip=i not in (8,10,18),vertical=vertical,kind=kind,
          radius=10,decorate=weave)


def pixel(a, i, level, vertical):
    palette = swatch(i, [
        ("#44a574","#aafa8d"),("#7256c9","#c3b6fd"),("#42a8bd","#a4f8ff"),
        ("#ca6c42","#ffe49c"),("#c24d74","#ffb8c8"),("#c65151","#ffb08d"),
        ("#6385cc","#b8d7ff")], "#272842", "#f7eddf")
    ink,rim,low,high=palette
    if i in (13,17):
        silhouette = [(31,13),(65,13),(65,19),(73,19),(73,45),(65,45),(65,51),(31,51),
                      (31,45),(23,45),(23,19),(31,19)] if i==13 else [
                          (23,17),(43,17),(43,22),(53,22),(53,17),(73,17),(73,22),(79,22),
                          (79,35),(72,35),(72,41),(65,41),(65,47),(58,47),(58,52),(38,52),
                          (38,47),(31,47),(31,41),(24,41),(24,35),(17,35),(17,22),(23,22)]
        a.poly(silhouette,ink,rim,1.5)
        a.bar((27,24,69,37),level,palette,"rect",cells=7)
        return
    x,y,right,bottom=(30,8,66,56) if vertical or i==12 else (12,14,84,50)
    step=5
    a.poly([(x+step,y),(right-step,y),(right-step,y+step),(right,y+step),(right,bottom-step),
            (right-step,bottom-step),(right-step,bottom),(x+step,bottom),(x+step,bottom-step),
            (x,bottom-step),(x,y+step),(x+step,y+step)],ink,rim,1.7)
    for n in range(2):
        py=bottom-5
        px=x+7+n*5
        a.shape("rect",(px,py,px+2,py+2),low)
    if i in (6,8,11,16,18,19):
        for n in range(3):
            a.shape("rect",(right-14+n*3,y+4,right-13+n*3,y+6),low)
    if i == 16:
        a.shape("rect",(x+8,y+12,x+19,y+23),low)
        a.shape("rect",(x+11,y+9,x+16,y+26),low)
        a.dot(right-13,y+19,2.7,high)
        a.dot(right-7,y+15,2.7,low)
        box=(x+22,y+9,right-23,bottom-9)
    elif i in (8,11,18):
        box=(x+9,y+14,right-9,bottom-8)
        for px in range(x+14,right-12,6):
            a.shape("rect",(px,y+6,px+3,y+9),rim)
    else:
        box=(x+6,y+7,right-6,bottom-7)
    a.bar(box,level,palette,"rect",vertical=vertical or i==12,cells=5 if i!=5 else 10)
    if i in (0,3,4,9,10,15):
        a.poly([(right-13,25),(right-5,32),(right-13,39)],high,ink,.9)
    if i == 10:
        a.shape("rect",(x+8,y+3,x+14,y+7),high)
    if i == 18:
        a.star(right-8,y+7,3.8,high,4,45)


def monochrome(a, i, level, vertical):
    light, dark, gray = "#f4f4f3", "#242426", "#a0a0a0"
    if i in (12, 13):
        ring(a, level, (dark, light, gray, light), radius=23, segments=10 if i == 12 else 0,
             start=135 if i == 12 else -90, span=270 if i == 12 else 360)
        a.shape("ellipse", (39,23,57,41), dark, light, 1.1)
        a.line([(44,36),(52,28)], light, 1.2)
        return
    x,y,right,bottom = (35,7,61,57) if vertical else (
        (9,23,87,41) if i in (7,19) else (14,16,82,48)
    )
    if i in (2,4,9,11,16,17,19):
        cut = 6 if i != 16 else 10
        a.poly([(x+cut,y),(right,y),(right,bottom-cut),(right-cut,bottom),(x,bottom),(x,y+cut)],
               dark,light,1.35)
    else:
        a.shape("round",(x,y,right,bottom),light if i in (1,3,5,15) else dark,
                light,1.4,12 if i in (3,10) else 7 if i == 8 else 3)
    count = (1,1,2,1,4,6,3,10,1,1,1,5,0,0,4,8,1,4,2,10)[i]
    track = "#77777a" if i in (1,3,5,15) else "#55555b"
    on = dark if i in (1,3,15) else light
    inset = 5
    px,py,ex,ey = x+inset,y+inset,right-inset,bottom-inset
    step_size = ((ey-py) if vertical else (ex-px))/count
    for step in range(count):
        fraction = min(1,max(0,level*count/10-step))
        offset = step*step_size
        if vertical:
            part = (px,ey-offset-step_size+.8,ex,ey-offset)
        else:
            part = (px+offset,py,px+offset+step_size-(1.1 if count>1 else 0),ey)
        a.shape("round",part,track,None,1,2 if i in (7,8,10,19) else 1)
        if fraction:
            sx,sy,tx,ty = part
            filled = (sx,ty-(ty-sy)*fraction,tx,ty) if vertical else (sx,sy,sx+(tx-sx)*fraction,ty)
            a.shape("rect",filled,on)
    if i in (0,9,14,18):
        if vertical:
            a.shape("rect",(43,4,53,7),light)
        else:
            a.shape("rect",(right,27,right+5,37),light)
    if i == 17:
        for px in (x+8,right-8):
            a.line([(px,y-2),(px,y+3)],light,1.1)
            a.line([(px,bottom-3),(px,bottom+2)],light,1.1)


RENDERERS = {
    "candy": candy, "cosmic": cosmic, "emoji-faces": face, "energy": energy,
    "essentials": essentials, "metallic": metallic, "monochrome": monochrome,
    "nature": nature, "neon-glow": neon, "patterns": patterns, "pixel-arcade": pixel,
}

HIGHLIGHTS = {
    "candy": (0, 11, 13, 17), "cosmic": (1, 2, 14, 17),
    "emoji-faces": (4, 5, 13, 14), "energy": (1, 6, 12, 15),
    "essentials": (1, 7, 12, 14), "metallic": (1, 6, 13, 14),
    "monochrome": (1, 7, 12, 14), "nature": (0, 4, 11, 14),
    "neon-glow": (1, 8, 13, 15), "patterns": (1, 8, 9, 12),
    "pixel-arcade": (5, 8, 16, 17),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def composite_icon(canvas, icon, box):
    x, y, width, height = box
    icon = icon.crop(icon.getbbox())
    icon.thumbnail((width, height), Image.Resampling.LANCZOS)
    canvas.alpha_composite(icon, (x+(width-icon.width)//2, y+(height-icon.height)//2))


def generate(out, preview_path):
    index = read_json(ROOT / "index.json")
    layout = index["layouts"]["battery-deciles"]
    frames = {int(level)//10: filename for level, filename in layout["stateFiles"].items()}
    packs = ROOT / "releases" / index["release"] / "batteries"
    preview_rows = []
    for slug, renderer in sorted(RENDERERS.items()):
        document = read_json(packs / slug / "pack.json")
        full_frames = []
        mid_frames = []
        for position, item in enumerate(document["items"]):
            destination = out / slug / item["id"] / ARTWORK_PATH
            destination.mkdir(parents=True, exist_ok=True)
            distinct = set()
            for level, filename in sorted(frames.items()):
                art = Art()
                renderer(art, position, level, item.get("orientation") == "vertical")
                png = art.export()
                bounds = png.getchannel("A").point(lambda x: 255 if x > 64 else 0).getbbox()
                if not bounds or min(bounds[0],bounds[1],384-bounds[2],256-bounds[3]) < 2:
                    raise ValueError(f"Missing or clipped artwork: {slug}/{item['id']} at {level*10}%")
                distinct.add(png.tobytes())
                png.save(destination / filename, compress_level=6)
                if level == 10:
                    full_frames.append(png)
                elif level == 5:
                    mid_frames.append(png)
            if len(distinct) != 11:
                raise ValueError(f"Duplicate charge frames for {slug}/{item['id']}")
        sample = HIGHLIGHTS[slug]
        cover = Image.new("RGBA", (320,128))
        for column, position in enumerate(sample[:3]):
            composite_icon(cover, full_frames[position], (15+100*column,19,90,90))
        cover.save(out / slug / "cover.webp", lossless=True)
        preview_rows.append((document["name"], [full_frames[i] for i in sample],
                             [mid_frames[sample[0]],full_frames[sample[0]]]))
    if preview_path:
        write_preview(preview_path, preview_rows)


def write_preview(path, rows):
    width = 1110
    preview = Image.new("RGBA",(width,122+88*len(rows)), "#faf4ea")
    pen = ImageDraw.Draw(preview)
    title = ImageFont.load_default(size=38)
    label = ImageFont.load_default(size=22)
    small = ImageFont.load_default(size=18)
    pen.text((36,23),"Chargecraft battery packs",font=title,fill="#2a1d36")
    pen.text((36,78),"Pack",font=small,fill="#62536d")
    pen.text((206,78),"Four designs at full charge",font=small,fill="#62536d")
    pen.text((785,78),"50%         100%  ·  Small preview",font=small,fill="#62536d")
    for row,(name,full,levels) in enumerate(rows):
        y = 109 + row*88
        pen.rounded_rectangle((18,y,width-18,y+77),radius=17,fill="#fffdf7")
        pen.text((35,y+27),name,font=label,fill="#2a1d36")
        for column,icon in enumerate(full):
            composite_icon(preview,icon,(209+140*column,y+7,111,63))
        pen.rounded_rectangle((768,y+12,width-38,y+65),radius=13,fill="#302637")
        for column,icon in enumerate(levels):
            composite_icon(preview,icon,(789+87*column,y+25,48,25))
            composite_icon(preview,icon,(966+47*column,y+31,30,15))
    preview.convert("RGB").save(path, optimize=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Destination battery directory or staging directory")
    parser.add_argument("--preview", type=Path, help="Optional PNG contact sheet")
    arguments = parser.parse_args()
    generate(arguments.output, arguments.preview)
