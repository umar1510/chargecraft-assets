"""Draw the Pets pack and its cover. Run with Pillow installed."""

from argparse import ArgumentParser
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


SCALE = 4
INK = "#372a3c"
CREAM = "#fff4dd"
BLUSH = "#f79fa9"


class Pet:
    def __init__(self):
        self.im = Image.new("RGBA", (512, 512))
        self.d = ImageDraw.Draw(self.im)

    def oval(self, box, fill, stroke=INK, width=2.7):
        self.d.ellipse(tuple(round(v*SCALE) for v in box), fill=fill, outline=stroke,
                       width=max(1, round(width*SCALE)))

    def line(self, points, color=INK, width=2.7):
        points = [(round(x*SCALE),round(y*SCALE)) for x,y in points]
        self.d.line(points, fill=color, width=round(width*SCALE), joint="curve")
        radius = width*SCALE/2
        for x,y in (points[0],points[-1]):
            self.d.ellipse((x-radius,y-radius,x+radius,y+radius), fill=color)

    def path(self, start, curves, fill, stroke=INK, width=2.7):
        """Draw a smooth closed silhouette from cubic Bézier segments."""
        points = [start]
        for ax,ay,bx,by,x,y in curves:
            sx,sy = points[-1]
            for step in range(1, 15):
                t = step/14
                u = 1-t
                points.append((u**3*sx+3*u*u*t*ax+3*u*t*t*bx+t**3*x,
                               u**3*sy+3*u*u*t*ay+3*u*t*t*by+t**3*y))
        if fill:
            self.d.polygon([(round(x*SCALE),round(y*SCALE)) for x,y in points], fill=fill)
        if stroke:
            self.line(points + [start] if fill else points, stroke, width)

    def dot(self, x, y, rx, ry, color):
        self.oval((x-rx,y-ry,x+rx,y+ry), color, None)

    def eye(self, x, y, size=1):
        self.dot(x,y,4.3*size,5.5*size,INK)
        self.dot(x-1.05*size,y-1.5*size,1.5*size,1.5*size,"#fff9ef")

    def sleepy(self, x, y):
        self.path((x-5,y), [(x-2,y+4,x+2,y+4,x+5,y)], None, INK, 2.2)

    def smile(self, x, y):
        self.path((x-5,y), [(x-3,y+5,x+3,y+5,x+5,y)], None, INK, 2.1)

    def cheeks(self, x1, x2, y, color=BLUSH):
        self.dot(x1,y,4.5,2.6,color)
        self.dot(x2,y,4.5,2.6,color)

    def muzzle(self, x, y, width=17, fur=CREAM):
        self.dot(x,y,width/2,7,fur)
        self.dot(x,y-2,3,2,INK)
        self.smile(x,y+2)

    def feet(self, locations, color, width=13):
        for x,y in locations:
            self.oval((x-width/2,y-5,x+width/2,y+5), color)

    def export(self):
        # A warm sticker edge keeps dark outlines readable on dark status bars.
        alpha = self.im.getchannel("A").filter(ImageFilter.MaxFilter(15))
        sticker = Image.new("RGBA", self.im.size, "#fff9ed")
        sticker.putalpha(alpha)
        sticker.alpha_composite(self.im)
        cropped = sticker.crop(sticker.getbbox())
        fitted = ImageOps.contain(cropped,(462,462),Image.Resampling.LANCZOS)
        result = Image.new("RGBA", self.im.size)
        result.alpha_composite(fitted,((512-fitted.width)//2,(512-fitted.height)//2))
        return result


def cat(p):
    p.path((89,86),[(108,97,117,78,109,66),(104,58,109,53,114,58),(129,77,117,109,91,105)],"#df905d")
    p.oval((31,57,98,111),"#f0a464")
    p.dot(65,100,25,10,CREAM)
    p.path((27,50),[(23,37,23,13,32,15),(40,17,42,25,48,29),(57,25,65,25,74,29),
                     (82,23,92,13,98,18),(101,22,100,39,97,50),(106,75,86,88,63,88),
                     (39,88,16,76,27,50)],"#ffba79")
    p.dot(35,33,4,7,"#e88687"); p.dot(89,33,4,7,"#e88687")
    for x in (54,63,72):
        p.line([(x,31),(x,38)],"#c47153",3)
    p.eye(47,57); p.sleepy(78,57); p.muzzle(63,68,24)
    p.cheeks(40,86,68)
    p.feet([(49,108),(78,108)],"#ffe4c3",16)


def puppy(p):
    p.oval((37,71,90,112),"#b97457")
    p.feet([(46,110),(83,110)],CREAM,22)
    p.oval((20,23,108,91),"#e4a26d")
    p.path((30,25),[(13,17,4,42,7,61),(9,74,27,71,31,56),(35,46,34,32,30,25)],"#8e554d")
    p.path((98,27),[(112,16,122,35,121,57),(119,71,106,74,101,60),(97,49,94,34,98,27)],"#8e554d")
    p.dot(77,52,16,19,"#bb775d")
    p.eye(46,55); p.eye(80,55)
    p.muzzle(64,69,38)
    p.oval((60,73,70,84),"#f2899d",INK,1.8)


def bunny(p):
    p.oval((38,72,90,113),"#e2ddd6")
    p.oval((27,12,52,64),"#fff2ea"); p.oval((66,5,89,63),"#fff2ea")
    p.oval((35,19,45,55),"#f4b1be",None); p.oval((73,13,82,53),"#f4b1be",None)
    p.oval((24,48,102,99),"#fff2ea")
    p.eye(48,70); p.eye(78,70); p.muzzle(63,82,21,"#ffffff")
    p.cheeks(40,86,79)
    p.feet([(45,111),(84,111)],"#fff2ea",21)
    p.path((63,99),[(58,89,45,92,47,100),(47,107,57,108,63,113),(68,107,79,105,79,99),
                     (80,91,67,91,63,99)],"#ec8e9d")


def lop(p):
    p.path((45,38),[(34,17,18,23,12,43),(7,62,12,91,27,96),(40,97,37,67,48,54)],"#b9917e")
    p.path((82,38),[(96,20,112,26,116,46),(120,67,115,93,102,96),(89,95,93,69,80,54)],"#b9917e")
    p.oval((27,44,101,107),"#f8dbbf")
    p.dot(56,67,17,17,"#fff3dd")
    p.sleepy(47,75); p.eye(79,74); p.muzzle(63,86,28)
    p.cheeks(36,91,84)
    p.feet([(43,106),(84,106)],"#fff1d9",15)


def hamster(p):
    p.oval((25,23,49,51),"#cd8660"); p.oval((79,23,103,51),"#cd8660")
    p.oval((16,33,112,111),"#f3ae76")
    p.dot(38,76,20,19,CREAM); p.dot(90,76,20,19,CREAM)
    p.dot(64,92,19,15,CREAM)
    p.eye(43,61); p.eye(85,61); p.muzzle(64,76,18)
    p.oval((60,95,70,109),"#d49760",INK,2)
    p.feet([(48,102),(80,102)],"#efb282",15)


def guinea_pig(p):
    p.oval((15,42,112,102),"#bd8b76")
    p.path((26,50),[(34,36,51,41,57,52),(63,68,65,78,83,90),(58,105,31,104,19,83),
                   (13,75,16,59,26,50)],"#754e58",None)
    p.oval((62,44,112,100),"#fff0dc")
    p.oval((62,48,80,69),"#af7569")
    p.eye(94,68)
    p.dot(106,80,4,2.8,INK); p.smile(100,84); p.dot(90,82,4,2.5,BLUSH)
    p.feet([(34,100),(96,99)],"#f5deca",19)


def mouse(p):
    p.path((82,96),[(105,113,121,101,120,84),(119,75,112,76,113,84)],None,"#cc839c",4)
    p.oval((35,57,90,109),"#a8a7bd")
    p.oval((28,20,52,52),"#b9b7ce"); p.oval((70,17,104,55),"#b9b7ce")
    p.oval((77,24,97,48),"#f3a6bc",None)
    p.path((29,56),[(30,40,57,38,74,45),(92,52,92,75,76,83),
                   (62,91,40,85,17,75),(10,72,17,63,29,56)],"#cac9dc")
    p.eye(47,60); p.dot(17,71,5,4,"#d6829a")
    p.dot(43,75,6,3,"#efacbd"); p.line([(19,78),(25,81)],INK,1.6)
    p.feet([(48,106),(74,108)],"#b9b7ce",16)


def rat(p):
    p.path((80,99),[(111,112,124,100,118,76),(115,62,103,63,104,72)],None,"#b87991",4)
    p.path((32,54),[(49,38,88,49,99,72),(115,106,79,111,49,106),
                   (28,104,21,91,32,54)],"#82778b")
    p.oval((50,34,71,58),"#a398ac"); p.dot(60,45,5,6,"#e0a3b6")
    p.path((39,50),[(52,48,69,60,59,77),(52,89,31,87,13,81),
                   (6,77,19,66,39,50)],"#b5a8bb")
    p.eye(38,65); p.dot(14,79,4.5,3.2,"#e8a0af")
    p.feet([(44,102),(76,104)],"#dbc0ca",16)


def chinchilla(p):
    p.oval((83,55,114,108),"#8f8caf"); p.oval((24,52,99,114),"#a6a6c6")
    p.dot(62,97,24,17,"#eae7f6")
    p.oval((21,14,52,53),"#a6a6c6"); p.oval((74,13,107,54),"#a6a6c6")
    p.oval((28,22,45,45),"#ebadc9",None); p.oval((81,21,99,44),"#ebadc9",None)
    p.oval((22,40,103,91),"#bebcdb")
    p.eye(46,62); p.eye(79,62); p.muzzle(63,74,31,"#f4eff9")
    p.cheeks(34,90,75)
    p.feet([(45,111),(80,111)],"#d5cfe7",19)


def ferret(p):
    p.path((38,97),[(10,106,7,88,16,74),(21,64,28,67,29,77),(26,84,26,90,42,87)],"#956b60")
    p.oval((27,61,102,109),"#a87966")
    p.oval((68,28,91,52),"#a87966"); p.oval((97,30,116,53),"#a87966")
    p.path((68,55),[(71,37,101,37,114,52),(126,65,115,83,99,88),
                   (84,89,57,77,68,55)],"#f3cba6")
    p.dot(85,60,9,11,"#9d6b62"); p.dot(109,60,7,11,"#9d6b62")
    p.eye(86,60,.85); p.eye(108,60,.8); p.muzzle(99,74,23)
    p.feet([(45,104),(85,102)],"#c39174",15)


def sugar_glider(p):
    p.path((65,96),[(68,118,100,124,104,104),(106,95,99,94,95,102),(86,111,76,104,76,91)],"#a6a7c5")
    p.path((53,47),[(30,45,21,33,11,32),(5,41,14,76,34,89),(47,103,77,105,93,88),
                   (111,74,123,41,116,32),(106,33,95,45,77,47)],"#c7bad7")
    p.dot(65,74,23,20,CREAM)
    p.oval((42,25,56,46),"#8a83a2"); p.oval((75,25,89,46),"#8a83a2")
    p.oval((38,34,93,81),"#decfdf")
    p.dot(53,57,10,13,"#9384a1"); p.dot(78,57,10,13,"#9384a1")
    p.line([(65,36),(65,46)],"#8d7590",3.4)
    p.eye(53,58,1.1); p.eye(78,58,1.1); p.muzzle(65,72,17)


def beak(p, x, y, size=1, color="#ffd075"):
    p.path((x-size*7,y),[(x-size*4,y-size*6,x+size*5,y-size*6,x+size*8,y),
                         (x+size*3,y+size*3,x,y+size*9,x-size*7,y)],color,INK,1.8)


def budgie(p):
    p.path((71,78),[(92,84,107,103,108,119),(93,118,83,109,68,95)],"#6895ab")
    p.oval((32,48,88,107),"#8bc66b")
    p.oval((27,21,77,70),"#e8e68c")
    p.path((61,57),[(74,47,98,58,94,76),(92,86,79,93,70,88),
                    (64,80,59,66,61,57)],"#489477")
    for offset in (0,8,16):
        p.path((66+offset,60),[(66+offset,67,68+offset,70,72+offset,73)],None,"#243c4c",2)
    p.eye(47,43); beak(p,30,51,.8)
    p.dot(58,54,5,3,"#8693c5")
    p.feet([(50,105),(67,105)],"#dfb88c",11)


def canary(p):
    p.path((86,70),[(104,57,115,53,117,59),(115,76,100,92,83,97)],"#edaa49")
    p.oval((26,55,99,107),"#f7be50")
    p.oval((16,27,74,79),"#ffe184")
    p.path((63,65),[(71,59,89,64,90,74),(90,86,77,95,65,94),(54,89,55,75,63,65)],"#ecae46")
    p.eye(43,53); beak(p,17,60,.9,"#ed9b6e"); p.dot(51,66,5,3,"#f5a77c")
    p.feet([(52,108),(71,108)],"#edaa78",14)


def cockatiel(p):
    p.path((47,39),[(39,26,35,10,41,8),(49,8,57,20,61,25),
                    (60,13,66,6,71,10),(75,13,73,31,72,41)],"#ffe184")
    p.path((79,82),[(106,89,119,107,115,119),(96,116,79,101,73,91)],"#a0a5b2")
    p.oval((32,59,93,111),"#9aa2b3")
    p.oval((25,29,88,83),"#f5e5a3")
    p.oval((58,67,85,101),"#dce0e5",None)
    p.eye(43,52); p.eye(68,52); beak(p,55,60,.88,"#d7a877")
    p.dot(34,64,6,5,"#f19769"); p.dot(77,64,6,5,"#f19769")
    p.feet([(50,109),(68,110)],"#d6b6a6",13)


def lovebird(p):
    p.path((61,75),[(71,72,91,81,96,95),(101,109,91,118,83,110),(67,100,61,90,61,75)],"#478b75")
    p.oval((23,51,100,108),"#70b790")
    p.oval((33,19,103,74),"#f3b07e")
    p.path((38,41),[(44,24,56,27,64,34),(78,27,91,33,94,51),
                    (94,68,78,79,64,76),(50,73,36,58,38,41)],"#f19586",None)
    p.eye(54,49); p.eye(79,49); beak(p,67,57,1,"#ffe3a7")
    p.dot(89,61,5,3,"#f9aca3")
    p.oval((38,65,62,99),"#57a888")
    p.feet([(59,107),(78,107)],"#eac2a9",11)


def pigeon(p):
    p.path((72,79),[(88,81,105,90,115,97),(100,107,85,103,72,97)],"#7985ae")
    p.oval((24,58,99,105),"#b6bcd4")
    p.oval((17,28,73,81),"#9aa4c6")
    p.path((33,65),[(37,54,58,54,66,64),(68,76,57,86,43,83),(37,79,35,73,33,65)],"#6fac9d",None)
    p.oval((54,71,87,98),"#8894b2",None)
    for x in (62,72):
        p.line([(x,78),(x+3,89)],"#56607f",3.1)
    p.eye(42,49); beak(p,18,56,.85,"#caa4a2")
    p.feet([(50,106),(69,106)],"#d18c9d",13)


def duck(p):
    p.path((86,69),[(108,69,114,62,116,71),(115,88,105,104,83,108),
                    (54,113,28,103,25,79),(28,63,71,67,86,69)],"#f7c54e")
    p.oval((24,25,76,81),"#ffdd77")
    p.path((24,56),[(13,54,4,63,10,68),(14,72,28,72,34,66),(36,62,29,58,24,56)],"#fa9f65")
    p.eye(44,50); p.dot(50,63,5,3,"#ffb47d")
    p.path((61,75),[(67,70,82,72,93,78),(90,89,78,94,68,89)],"#f2af40",None)
    p.feet([(49,105),(76,109)],"#ff9c64",17)


def axolotl(p):
    p.path((82,88),[(104,88,110,79,112,62),(124,68,125,88,112,99),(101,111,85,108,75,104)],"#f5b3c6")
    p.oval((40,69,92,111),"#f7afbf")
    for edge, step in ((34,-1),(93,1)):
        for y, end_y in ((49,29),(59,49),(69,70)):
            p.line([(edge,y),(edge+16*step,end_y),(edge+23*step,end_y-2)],"#ad597b",7)
            p.line([(edge,y),(edge+16*step,end_y),(edge+23*step,end_y-2)],"#ec8eae",4.5)
    p.oval((24,40,104,87),"#ffd2db")
    p.eye(47,61); p.eye(81,61); p.smile(64,72); p.cheeks(38,90,72)
    p.feet([(45,105),(79,105)],"#ffced9",13)


def frog(p):
    p.oval((17,70,111,108),"#70b674")
    p.oval((24,40,53,71),"#a1d883"); p.oval((76,40,105,71),"#a1d883")
    p.path((26,65),[(35,51,88,51,103,65),(126,87,104,103,64,103),
                     (29,103,8,88,26,65)],"#a8df84")
    p.eye(40,56,1.1); p.eye(89,56,1.1)
    p.smile(64,80); p.cheeks(34,94,79,"#f5af9f")
    p.feet([(33,104),(95,104)],"#81c57b",20)
    p.oval((60,24,67,33),"#9bd2e4",INK,1.4)


def betta(p):
    p.path((59,60),[(81,39,89,27,114,19),(108,33,122,42,118,54),
                    (118,67,110,73,117,87),(98,89,100,102,87,105),
                    (90,90,73,86,59,79)],"#a596ed")
    for y in (33,50,70,89):
        p.path((70,68),[(85,64,97,y,109,y)],None,"#ded3ff",2.9)
    p.path((31,51),[(46,38,65,44,84,67),(72,83,46,93,27,80),(13,69,19,58,31,51)],"#68b4d3")
    p.oval((47,65,64,83),"#88d2e1",None)
    p.eye(35,65); p.dot(30,74,5,3,"#f5a3bd")
    p.dot(11,47,4,4,"#b7eaf3"); p.dot(20,37,2.7,2.7,"#b7eaf3")


def goldfish(p):
    p.path((70,66),[(86,49,102,32,116,39),(123,50,106,63,103,66),
                    (114,65,122,77,114,88),(101,96,83,78,70,76)],"#f38b63")
    p.path((42,51),[(45,31,60,28,71,39),(71,48,63,50,63,56)],"#fbad68")
    p.oval((16,43,91,95),"#ffc565")
    p.oval((26,55,58,84),"#ffe4a6",None)
    p.eye(36,66); p.dot(27,75,5,3,"#ff9a84")
    p.path((53,67),[(62,60,74,68,72,77),(70,85,56,81,53,67)],"#fb9b57",INK,1.7)
    p.dot(10,54,4,4,"#a4def4")


def gecko(p):
    p.path((59,88),[(66,108,92,113,108,101),(125,88,111,78,104,86),
                    (108,97,93,98,79,83)],"#efa265")
    p.oval((36,56,85,96),"#ffce7e")
    for x,y in ((27,76),(85,68),(51,97),(89,91)):
        p.line([(58,77),(x,y)], INK, 9)
        p.line([(58,77),(x,y)], "#f0aa70", 6)
        for dx,dy in ((-4,4),(0,6),(4,3)):
            p.dot(x+dx,y+dy,2.5,2.5,"#f0aa70")
    p.oval((18,26,92,72),"#ffe29a")
    p.eye(40,46,1.12); p.eye(71,45,1.12); p.smile(55,60)
    for x,y in ((30,35),(48,33),(63,34),(81,40),(66,75),(56,81),(74,83),(96,101),(105,95)):
        p.dot(x,y,2.8,2.2,"#aa685c")
    p.cheeks(28,83,57,"#f4a586")


def dragon(p):
    p.path((79,78),[(95,87,108,68,118,49),(126,83,105,108,85,107)],"#b68c67")
    p.oval((27,63,99,110),"#d9ac73")
    p.feet([(32,96),(93,102)],"#c89a6f",30)
    p.path((22,61),[(28,57,26,44,39,34),(51,30,77,31,89,41),
                    (96,46,100,64,92,72),(76,92,40,88,22,61)],"#efbd86")
    for x,y in ((29,66),(41,78),(57,83),(74,81),(88,75)):
        p.path((x-5,y-2),[(x-3,y+1,x-1,y+8,x+2,y+7),(x+7,y+4,x+7,y,x+8,y-3)],"#eac08c",INK,1.5)
    p.eye(46,52); p.eye(73,52); p.smile(59,63)
    p.cheeks(35,84,63,"#e99b78")
    for x in (43,56,69,82):
        p.dot(x,95,2.7,1.5,"#a27462")


def slider(p):
    p.path((27,77),[(20,77,14,72,7,75),(10,83,18,85,27,85)],"#86b66d")
    p.oval((22,38,90,101),"#537e61")
    p.path((34,50),[(47,33,75,42,85,57),(93,71,80,85,63,87),
                    (40,88,26,69,34,50)],"#a5bc67")
    p.line([(58,46),(50,56),(54,74),(65,81)],"#628452",2.3)
    p.line([(49,59),(35,63)],"#628452",2.3)
    p.path((78,66),[(86,50,109,46,118,60),(123,71,107,90,82,89)],"#a0cf78")
    p.eye(106,64,.84); p.dot(96,69,5,3,"#de756d")
    p.feet([(43,100),(81,101)],"#83b670",22)


def tortoise(p):
    p.oval((17,28,111,105),"#9b7759")
    p.path((19,74),[(21,43,42,26,64,26),(86,26,106,42,109,74),
                    (92,84,36,84,19,74)],"#d6a779")
    for x,y,r in ((37,57,8),(63,44,10),(91,58,8)):
        p.oval((x-r,y-r,x+r,y+r),"#ae8367",None)
    p.feet([(33,102),(95,102)],"#abb37c",20)
    p.oval((37,60,91,107),"#c1c98a")
    p.eye(53,79,.9); p.eye(75,79,.9); p.smile(64,91)
    p.cheeks(47,81,88,"#e8a69c")


def corgi(p):
    p.oval((30,73,101,111),"#d78d5c")
    p.path((24,53),[(17,38,16,14,24,13),(33,12,50,25,53,38),
                    (63,34,72,34,78,38),(84,25,104,13,110,17),
                    (114,23,110,44,105,57),(115,80,94,95,64,96),
                    (34,96,14,77,24,53)],"#efa970")
    p.dot(29,32,4,9,"#d77c7f"); p.dot(102,33,4,9,"#d77c7f")
    p.path((64,36),[(63,50,54,55,45,59),(35,72,41,87,54,90),
                    (72,96,88,86,90,72),(90,60,72,58,64,36)],CREAM,None)
    p.eye(42,63); p.eye(85,63); p.muzzle(64,75,30)
    p.feet([(44,109),(84,109)],CREAM,20)


def dachshund(p):
    p.path((91,68),[(106,67,115,68,117,56),(124,58,125,74,109,79),(103,82,97,80,91,77)],"#a96b58")
    p.oval((30,62,111,96),"#a96b58")
    p.path((23,42),[(35,30,55,35,62,48),(73,64,57,77,41,78),
                    (27,82,7,77,6,67),(3,59,15,57,23,42)],"#c99269")
    p.path((47,44),[(59,38,61,48,61,62),(61,78,50,91,44,85),
                    (34,77,35,52,47,44)],"#84534e")
    p.eye(28,55); p.dot(10,65,4.8,3.8,INK)
    p.line([(64,71),(65,82)],"#e9b395",4)
    p.feet([(43,96),(98,96)],"#c28b66",20)


def hedgehog(p):
    p.path((19,79),[(10,64,13,58,21,58),(15,47,24,40,32,44),
                    (31,30,43,22,52,33),(57,19,70,20,76,33),
                    (85,24,97,33,97,47),(109,43,117,57,110,66),
                    (124,73,116,95,97,103),(70,119,35,111,19,79)],"#8e6263")
    for x,y in ((34,44),(54,40),(84,44),(102,57)):
        p.line([(x,y),(x+5,y+5)],"#c69280",3)
    p.oval((24,63,102,107),"#ecc29b")
    p.eye(48,80); p.eye(78,80); p.muzzle(63,90,19)
    p.cheeks(37,90,90)
    p.feet([(48,106),(77,106)],"#d5a88e",18)


def hermit_crab(p):
    for side in (-1,1):
        for offset in (0,8,16):
            p.line([(64+side*18,88),(64+side*(37+offset/2),92+offset/2),
                    (64+side*(42+offset/2),103+offset/2)],"#b6606b",5)
    p.oval((45,38,112,100),"#d99588")
    p.path((88,82),[(110,69,98,46,80,53),(63,57,66,76,80,76),(91,77,90,64,82,65)],None,"#fff0cf",4.2)
    p.oval((27,69,75,105),"#ef9a8d")
    p.line([(42,82),(38,62)],INK,4); p.line([(60,80),(64,61)],INK,4)
    p.eye(38,61,.92); p.eye(64,60,.92); p.smile(50,92)
    p.path((28,92),[(12,91,8,81,13,73),(18,64,25,70,24,78),
                    (31,67,42,77,37,84),(34,89,32,89,28,92)],"#f9a18a")


def spider(p):
    for sign in (-1,1):
        for n in range(4):
            x=64+sign*(43+(n%2)*6)
            start=62+n*7
            p.path((64+sign*17,start),[(x-sign*12,start-13+n*3,x,start-13+n*6,
                                        x,start+8+n*2)],None,INK,5.5)
    p.oval((38,27,90,86),"#977c9b")
    p.oval((26,53,102,104),"#b097b4")
    p.eye(47,77,1.5); p.eye(81,77,1.5)
    p.eye(35,68,.5); p.eye(93,68,.5)
    p.cheeks(38,90,89); p.smile(64,90)
    p.dot(55,45,3,4,"#f2b8cb"); p.dot(71,43,3,4,"#f2b8cb")


PETS = {
    "axolotl": axolotl, "bearded-dragon": dragon, "betta": betta, "budgie": budgie,
    "bunny": bunny, "canary": canary, "cat": cat, "chinchilla": chinchilla,
    "cockatiel": cockatiel, "domestic-rat": rat, "ferret": ferret, "frog": frog,
    "guinea-pig": guinea_pig, "hamster": hamster, "leopard-gecko": gecko,
    "lovebird": lovebird, "mouse": mouse, "puppy": puppy,
    "red-eared-slider": slider, "sugar-glider": sugar_glider,
    "corgi": corgi, "dachshund": dachshund, "duckling": duck, "goldfish": goldfish,
    "hedgehog": hedgehog, "hermit-crab": hermit_crab, "jumping-spider": spider,
    "lop-rabbit": lop, "pigeon": pigeon, "tortoise": tortoise,
}


def place(board, asset, x, y, size):
    icon = asset.resize((size, size), Image.Resampling.LANCZOS)
    board.alpha_composite(icon, (x, y))


def render(out, preview):
    out.mkdir(parents=True, exist_ok=True)
    pack = Path(__file__).resolve().parents[1] / "releases/v001/characters/pets/pack.json"
    items = json.loads(pack.read_text(encoding="utf-8"))["items"]
    if set(PETS) != {item["id"] for item in items}:
        raise ValueError("Pet renderers do not match the pack manifest")
    silhouettes = set()
    drawings = {}
    for item in items:
        slug = item["id"]
        pet = Pet()
        PETS[slug](pet)
        bounds = pet.im.getbbox()
        if bounds is None or min(bounds[0], bounds[1], 512-bounds[2], 512-bounds[3]) < 2:
            raise ValueError(f"Missing or clipped drawing for {slug}")
        image = pet.export()
        silhouettes.add(image.getchannel("A").point(lambda a: 255 if a > 127 else 0).tobytes())
        image.save(out / f"{slug}.png", optimize=True)
        drawings[slug] = image
    if len(silhouettes) != len(drawings):
        raise ValueError("Two pets have the same outline")
    cover = Image.new("RGBA", (320, 128))
    for index, slug in enumerate(("bunny", "cat", "axolotl", "duckling")):
        place(cover, drawings[slug], 2 + 79*index, 18, 80)
    cover.save(out / "cover.webp", lossless=True)
    if preview:
        sheet(preview, items, drawings)


def sheet(path, items, drawings):
    sheet = Image.new("RGBA", (1120, 1000), "#faf4e9")
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.load_default(size=47)
    body = ImageFont.load_default(size=21)
    labels = ImageFont.load_default(size=18)
    draw.text((32,24), "Chargecraft Pets", font=title, fill=INK)
    draw.text((34,80), f"{len(items)} characters   ·   Small previews on plum backgrounds", font=body, fill="#675567")
    for i, item in enumerate(items):
        x,y = 24 + i%6*180, 124 + i//6*171
        draw.rounded_rectangle((x,y,x+170,y+160), radius=19, fill="#fffdf8")
        image = drawings[item["id"]]
        place(sheet,image,x+35,y+7,101)
        draw.rounded_rectangle((x+107,y+80,x+151,y+116), radius=10, fill="#3a2942")
        place(sheet,image,x+114,y+83,30)
        draw.text((x+85,y+135), item["name"], font=labels, fill=INK, anchor="mm")
    sheet.convert("RGB").save(path, optimize=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", type=Path)
    arguments = parser.parse_args()
    render(arguments.output, arguments.preview)
