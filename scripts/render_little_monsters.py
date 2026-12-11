"""Draw the Little Monsters pack and its cover. Requires Pillow."""

from argparse import ArgumentParser
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from render_pets import BLUSH, CREAM, INK, Pet, place


MINT = "#a3ddbc"
LILAC = "#c6b5ef"
PINK = "#f6a7bd"
PEACH = "#ffbd8a"
HONEY = "#ffda83"
BLUE = "#a2d4ed"
PAPER = "#fff8e9"
PLUM = "#8d719d"


def face(p, x, y, gap=14, size=1, blush=True):
    p.eye(x-gap,y,size)
    p.eye(x+gap,y,size)
    p.smile(x,y+11)
    if blush:
        p.cheeks(x-gap-7,x+gap+7,y+9)


def limb(p, points, color, width=10):
    p.line(points,INK,width+4)
    p.line(points,color,width)


def triangle(p, a, b, c, color):
    p.path(a,[(*a,*b,*b),(*b,*c,*c),(*c,*a,*a)],color,INK,2)


def blob_with_boots(p):
    p.path((24,71),[(17,58,21,39,39,32),(55,25,66,39,82,33),(103,29,114,42,110,62),
                    (107,86,88,92,70,93),(40,95,26,88,24,71)],"#b1c7fb")
    limb(p,[(48,87),(43,102),(31,101)],"#ed957e",11)
    limb(p,[(80,84),(91,91),(102,85)],"#ed957e",11)
    p.dot(42,47,9,4,"#deebff")
    face(p,66,57,15)


def boogey_box(p):
    p.path((23,70),[(39,66,80,64,104,70),(104,81,103,103,100,111),
                    (84,119,45,119,26,109),(23,98,24,85,23,70)],"#e4a97b")
    p.path((29,56),[(31,35,50,28,66,35),(81,36,93,48,91,73),
                    (76,88,45,83,30,75)],PINK)
    p.path((24,53),[(11,54,8,45,14,40),(31,30,59,20,78,16),
                   (85,15,92,27,86,31),(72,38,43,47,24,53)],"#c795d3")
    face(p,63,55,13,.82)
    p.oval((59,99,69,108),HONEY,INK,1.6)


def cave_critter(p):
    triangle(p,(29,51),(18,16),(48,33),LILAC)
    triangle(p,(78,35),(112,21),(99,60),LILAC)
    p.path((28,68),[(13,60,7,51,8,39),(29,45,41,63,49,76),
                    (42,88,26,86,28,68)],"#ac8dc3")
    p.path((45,36),[(64,29,92,33,99,53),(111,74,96,99,68,108),
                    (48,117,30,107,33,92),(34,78,25,51,45,36)],LILAC)
    p.dot(85,85,14,16,"#e9daff")
    p.eye(63,59); p.eye(86,59,.81); p.smile(78,72); p.dot(53,71,5,3,BLUSH)
    p.feet([(50,108),(77,106)],PLUM,16)


def cyclops(p):
    p.path((33,89),[(26,68,40,19,53,14),(69,4,85,17,85,34),
                    (85,60,99,85,97,101),(89,115,47,118,33,89)],"#92c6a0")
    p.oval((43,28,82,68),PAPER)
    p.dot(62,48,10,12,INK); p.dot(59,44,3.5,3.5,"white")
    p.smile(65,79); p.dot(79,74,5,3,BLUSH); p.dot(47,74,5,3,BLUSH)
    limb(p,[(41,81),(23,76),(16,61)],"#92c6a0",8)
    p.feet([(53,108),(82,109)],"#87b595",18)


def eyeball_spider(p):
    for side in (-1,1):
        for row in range(4):
            x,y = 64+side*(37+row*3),48+row*12
            limb(p,[(64+side*17,y),(x,y-7),(x+side*(8-row),y+8)],"#876b9c",4.4)
    p.oval((38,36,90,95),"#bf9ed4")
    p.oval((45,45,83,82),PAPER)
    p.dot(64,64,12,12,"#8074ae"); p.dot(64,64,7,8,INK); p.dot(62,60,3,3,"white")
    p.smile(64,85)


def eyestalk_slug(p):
    limb(p,[(30,68),(21,41),(27,28)],"#a7d5a4",9)
    limb(p,[(49,64),(48,37),(53,20)],"#a7d5a4",9)
    p.path((14,100),[(17,86,17,66,38,61),(57,58,62,91,89,90),
                     (100,90,108,73,115,84),(128,107,100,115,78,115),
                     (50,114,22,119,14,100)],"#a7d5a4")
    p.oval((15,17,37,38),PAPER); p.oval((42,9,65,32),PAPER)
    p.eye(27,27,.76); p.eye(54,21,.78)
    p.smile(35,87); p.dot(49,82,4,2.7,BLUSH)
    p.dot(69,103,4,3,"#75af88"); p.dot(93,102,5,3,"#75af88")


def fangball(p):
    p.path((18,77),[(12,67,19,54,23,51),(17,42,25,27,37,29),
                    (38,17,51,14,62,24),(69,15,87,23,88,31),
                    (100,29,107,40,103,49),(116,55,119,69,113,77),
                    (116,94,100,102,88,102),(75,115,49,111,39,105),
                    (25,105,16,91,18,77)],PINK)
    p.eye(44,55); p.eye(81,55)
    p.oval((35,68,93,94),"#6f4b68",INK,2)
    triangle(p,(43,70),(53,70),(48,80),CREAM)
    triangle(p,(75,70),(85,70),(80,80),CREAM)
    p.dot(65,89,11,3,"#e98caa")


def flame_imp(p):
    p.path((27,82),[(17,68,16,53,25,45),(32,53,39,48,39,37),
                    (40,18,58,15,67,8),(74,23,66,31,74,39),
                    (83,46,89,29,95,33),(98,49,110,55,108,76),
                    (105,103,81,111,62,109),(44,107,36,102,27,82)],"#fa997e")
    p.path((38,83),[(33,67,54,66,57,48),(75,50,68,67,78,69),
                    (86,71,85,63,90,65),(108,85,86,107,63,105),
                    (50,104,39,96,38,83)],HONEY,None)
    face(p,66,77,14,.86,False)


def ghost(p):
    p.path((18,70),[(10,31,39,13,68,17),(96,20,107,39,104,63),
                    (103,79,116,88,121,96),(111,108,100,102,92,105),
                    (79,120,69,104,60,106),(47,113,35,105,34,92),
                    (34,80,25,89,18,70)],"#e1e9fb")
    p.path((25,62),[(18,64,16,73,11,67),(5,61,12,53,21,53)],"#e1e9fb")
    p.eye(54,48); p.eye(79,48)
    p.oval((60,58,69,68),INK,None)
    p.cheeks(43,90,62,"#eeb3d3")


def horned_gremlin(p):
    triangle(p,(34,44),(30,13),(54,30),HONEY)
    triangle(p,(74,31),(98,13),(94,48),HONEY)
    p.path((34,46),[(25,33,17,34,9,45),(9,66,30,77,45,65)],MINT)
    p.path((91,48),[(102,38,119,38,120,52),(119,72,103,77,87,65)],MINT)
    p.oval((27,37,102,95),MINT)
    p.oval((44,77,86,112),"#80c29a")
    p.feet([(46,109),(88,109)],MINT,16)
    p.eye(47,60); p.sleepy(79,60); p.muzzle(65,73,21,"#d8efc6")


def little_yeti(p):
    p.path((26,97),[(19,108,8,101,11,89),(8,82,7,69,14,66),(8,53,17,40,29,41),
                    (27,30,37,20,51,25),(56,15,74,15,77,26),(96,18,104,36,99,42),
                    (112,49,116,64,108,72),(121,93,106,108,95,103),
                    (86,120,51,123,26,97)],"#e1e9fb")
    p.oval((36,45,93,92),BLUE,None)
    face(p,64,60,14,1,False)
    p.oval((33,92,56,110),BLUE); p.oval((73,92,97,110),BLUE)


def lollipop_ghoul(p):
    p.path((16,82),[(18,62,19,39,37,31),(55,20,80,28,87,47),
                    (98,67,77,93,60,99),(63,109,49,116,44,105),
                    (39,103,35,110,28,104),(20,99,23,91,16,82)],"#9b85c3")
    limb(p,[(96,101),(96,40)],CREAM,6)
    p.oval((78,22,115,59),"#f3afc2")
    p.path((93,48),[(76,39,100,25,107,37),(111,45,101,51,97,43)],None,CREAM,3)
    limb(p,[(73,84),(86,78),(95,73)],"#9b85c3",8)
    face(p,47,53,13,.91)


def mini_kraken(p):
    for start,end in (((41,75),(9,86)),((51,82),(29,110)),((66,83),(65,116)),
                      ((79,82),(96,111)),((86,75),(117,80))):
        x,y = end
        p.path(start,[(x,y+9,x-6,y+1,x,y)],None,INK,12)
        p.path(start,[(x,y+9,x-6,y+1,x,y)],None,"#a699df",8)
        p.dot(x,y,2.5,2.5,"#ead9f8")
    p.oval((30,25,99,90),LILAC)
    p.dot(51,38,12,4,"#ede5ff")
    face(p,65,55,15)


def mummy(p):
    limb(p,[(48,81),(37,101),(47,111)],"#e5c597",11)
    limb(p,[(75,83),(85,103),(76,113)],"#e5c597",11)
    limb(p,[(58,65),(34,73),(12,64)],CREAM,10)
    limb(p,[(74,62),(93,66),(113,56)],CREAM,10)
    p.oval((37,56,89,100),"#dfbe91")
    p.path((32,55),[(22,39,36,20,56,18),(81,15,101,31,97,55),
                    (92,74,49,75,32,55)],CREAM)
    p.oval((38,32,89,53),"#5c4d66",INK,1.9)
    for x in (51,75):
        p.dot(x,42,4,5,HONEY)
    for a,b in (((34,54),(83,63)),((45,74),(80,82)),((47,93),(80,89))):
        p.line([a,b],"#a77e6e",2.8)
    p.path((84,88),[(99,86,103,92,109,103),(104,105,100,104,97,100)],None,"#b98f76",4)


def puddle_phantom(p):
    p.oval((8,81,119,108),"#9aafed")
    p.oval((20,87,106,101),None,"#d8e6fd",2)
    p.path((26,79),[(15,61,26,43,45,42),(66,39,68,61,83,61),
                    (99,61,107,46,113,35),(124,52,107,74,92,85),
                    (69,102,37,96,26,79)],"#b5c6fa")
    p.sleepy(40,62); p.eye(57,62); p.smile(47,73)
    p.dot(100,35,4,5,BLUE); p.dot(17,70,3,4,BLUE)


def skeleton(p):
    limb(p,[(58,88),(39,100),(24,99)],CREAM,8)
    limb(p,[(72,88),(94,99),(106,91)],CREAM,8)
    limb(p,[(55,66),(33,64),(25,49)],CREAM,8)
    limb(p,[(77,67),(97,56),(99,42)],CREAM,8)
    p.oval((44,53,86,100),"#8e7f9a")
    for y in (69,78,87):
        p.line([(53,y),(76,y)],CREAM,4)
    p.oval((34,15,94,66),PAPER)
    p.oval((45,55,82,72),PAPER)
    p.dot(50,40,7.5,8,INK); p.dot(75,39,8,8,INK)
    p.dot(51,38,2.6,2.6,PEACH); p.dot(76,37,2.6,2.6,PEACH)
    p.dot(64,51,3,2.5,INK); p.smile(64,59)


def slime(p):
    p.path((18,90),[(5,83,20,71,34,70),(34,52,40,34,57,29),
                    (79,22,91,45,91,59),(92,70,119,74,116,90),
                    (117,102,96,103,78,105),(49,109,24,105,18,90)],"#a1dca8")
    p.path((29,92),[(48,91,29,101,66,98),(91,96,93,94,106,92)],None,"#68b290",3)
    face(p,63,71,16,.84)
    p.dot(53,44,7,3,"#e1fce1")


def tentacle_imp(p):
    p.path((34,84),[(19,89,5,74,14,64),(20,53,30,62,27,69),
                    (20,67,21,78,39,74)],"#e58da8")
    p.path((76,75),[(88,101,111,86,109,73),(107,69,101,72,101,67),
                    (106,56,124,65,122,78),(119,103,98,110,73,92)],"#e58da8")
    p.path((31,57),[(29,44,42,26,53,29),(56,13,73,17,79,30),
                    (98,30,104,48,96,59),(88,65,92,87,79,92),
                    (61,103,35,94,31,57)],"#f0b1cb")
    p.feet([(49,99),(76,100)],"#e58da8",13)
    face(p,64,54,16)
    for x,y in ((98,89),(107,86),(113,79),(22,77)):
        p.dot(x,y,2.5,2.5,"#ffd7df")


def tiny_zombie(p):
    limb(p,[(34,72),(18,67),(12,52)],MINT,9)
    limb(p,[(89,70),(106,60),(113,63)],MINT,10)
    p.oval((34,55,94,104),"#bfa1cd")
    p.feet([(46,107),(83,105)],"#785f88",26)
    p.path((33,58),[(27,43,30,22,42,19),(46,14,58,20,59,23),
                    (63,19,82,13,93,23),(104,35,100,59,91,64),
                    (77,74,49,74,33,58)],MINT)
    p.line([(44,30),(55,31)],"#608d83",2.4)
    p.line([(47,27),(47,35)],"#608d83",2); p.line([(52,28),(52,35)],"#608d83",2)
    p.eye(48,44,.85); p.eye(79,44,1.1); p.smile(65,55)


def vampire_bat(p):
    for side in (-1,1):
        x = 64+side*14
        p.path((x,64),[(x+side*11,48,x+side*28,37,x+side*41,31),
                        (x+side*41,45,x+side*41,62,x+side*36,75),
                        (x+side*27,69,x+side*18,73,x+side*16,92),
                        (x+side*8,80,x+side*3,87,x,88)],"#83678e")
        p.line([(x,70),(x+side*18,54),(x+side*37,37)],"#b98fb5",2)
    triangle(p,(44,49),(38,23),(57,38),PLUM)
    triangle(p,(71,38),(90,23),(85,52),PLUM)
    p.oval((40,42,88,95),"#bba1c6")
    p.eye(54,61,.86); p.eye(75,61,.86)
    triangle(p,(55,71),(61,72),(59,78),CREAM)
    triangle(p,(67,72),(74,71),(70,78),CREAM)
    p.smile(65,78)


def moonling(p):
    p.path((98,22),[(52,4,15,34,17,70),(21,107,57,122,94,102),
                    (105,97,108,86,111,78),(91,89,72,77,67,59),
                    (61,42,79,26,98,22)],HONEY)
    p.sleepy(42,59); p.sleepy(58,64); p.smile(51,74); p.dot(36,75,5,3,BLUSH)
    triangle(p,(98,39),(104,52),(92,51),PAPER); p.dot(92,65,3,3,PEACH)


def lantern_lurk(p):
    p.path((51,38),[(41,8,86,8,78,38)],None,INK,6)
    p.oval((20,32,110,101),"#dd9064")
    p.oval((28,35,99,98),"#f5b769")
    p.oval((41,34,86,99),HONEY,"#de986b",2.2)
    face(p,63,57,12,.78,False)
    p.path((34,95),[(47,103,82,104,95,94),(103,99,95,110,81,109),
                     (55,113,35,111,34,95)],"#a76d67")


def bubble_beast(p):
    p.oval((14,49,53,85),BLUE); p.oval((80,66,118,108),LILAC)
    p.oval((28,24,100,99),"#9edce1")
    p.path((40,51),[(39,44,44,38,52,38)],None,PAPER,4)
    p.dot(78,78,8,6,"#c0f0e6")
    face(p,65,56,15,.95)
    p.oval((96,20,113,37),"#c2f0ed",INK,2)


def teacup_troll(p):
    p.oval((84,66,117,99),"#acc7ed")
    p.oval((91,73,109,92),None,INK,2)
    triangle(p,(39,50),(41,20),(56,45),PINK)
    triangle(p,(73,45),(85,20),(91,57),PINK)
    p.oval((31,35,97,84),PINK)
    face(p,64,51,12,.82,False)
    p.path((18,70),[(37,64,82,67,98,69),(97,88,94,108,75,111),
                    (49,121,23,102,18,70)],"#abc5eb")
    p.line([(29,80),(88,80)],PAPER,3)
    p.dot(61,93,5.5,4.5,PAPER)


def kite_spook(p):
    p.path((66,7),[(79,24,108,43,111,51),(99,61,71,93,64,97),
                   (54,90,37,72,24,54),(41,38,57,19,66,7)],"#afc5f0")
    p.line([(66,12),(66,91)],"#7d95c1",2.4); p.line([(29,54),(105,52)],"#7d95c1",2.4)
    p.path((65,93),[(87,110,48,111,37,118)],None,INK,3)
    triangle(p,(51,107),(39,100),(40,114),PINK)
    face(p,66,46,13,.82,False)


def jelly_juggler(p):
    p.oval((15,18,32,35),PEACH); p.oval((54,7,73,26),HONEY); p.oval((97,19,115,36),LILAC)
    limb(p,[(42,84),(22,74),(14,56)],"#efa1bd",9)
    limb(p,[(85,83),(101,75),(112,56)],"#efa1bd",9)
    p.path((33,82),[(36,55,45,44,64,43),(83,45,90,57,95,80),
                    (103,107,82,116,64,109),(51,114,24,108,33,82)],"#f4b3cf")
    p.dot(53,60,7,3,PAPER)
    face(p,64,76,14,.85)


def cloud_grump(p):
    p.path((18,76),[(5,66,16,48,30,49),(28,33,49,23,62,36),
                    (75,20,102,30,103,47),(122,44,125,66,114,79),
                    (102,99,34,100,18,76)],"#c4c7ec")
    for x,y in ((45,55),(79,55)):
        p.eye(x,y,.86)
        direction=-1 if x<64 else 1
        p.line([(x+direction*6,y-7),(x-direction*4,y-4)],INK,2.8)
    p.path((58,72),[(60,66,66,66,69,71)],None,INK,2.3)
    triangle(p,(74,86),(62,115),(84,93),HONEY)
    p.dot(29,94,2.8,4,BLUE); p.dot(103,94,2.8,4,BLUE)


def toast_mimic(p):
    p.path((26,91),[(24,71,26,64,19,58),(7,49,16,25,36,21),
                    (44,11,82,14,91,19),(113,21,118,46,106,57),
                    (102,69,102,87,101,102),(78,113,36,112,26,101)],"#d28a65")
    p.path((34,87),[(33,65,39,58,28,48),(23,40,32,32,43,31),
                    (58,25,80,25,92,33),(102,35,105,44,96,51),
                    (90,66,93,78,94,94),(84,104,46,101,34,97)],"#ffe0a6",None)
    p.dot(59,42,7,5,"#fff5bf")
    p.eye(47,59); p.eye(79,59)
    p.oval((42,68,84,90),"#795061")
    triangle(p,(50,69),(57,69),(53,76),PAPER)
    triangle(p,(69,69),(77,69),(73,76),PAPER)
    p.dot(64,84,9,3,PINK)


def sock_goblin(p):
    p.path((38,19),[(52,13,77,13,93,19),(96,38,91,57,92,70),
                    (89,90,64,110,41,110),(14,113,7,93,18,84),
                    (24,77,34,74,41,67),(44,57,33,37,38,19)],"#c296d5")
    p.path((37,20),[(51,13,78,13,94,20),(98,30,93,37,89,39),
                    (72,34,54,40,37,34)],HONEY)
    p.path((19,84),[(23,86,38,96,42,109),(24,114,10,105,12,94),(13,91,14,87,19,84)],PINK,INK,1.9)
    p.eye(54,57,.94); p.sleepy(75,56); p.smile(63,71)
    p.dot(44,66,4,2.6,BLUSH); p.dot(82,66,4,2.6,BLUSH)


def sprout_ogre(p):
    p.path((66,47),[(70,25,68,21,77,15)],None,INK,4.2)
    p.path((70,32),[(60,17,45,16,38,22),(39,34,56,42,70,32)],"#8aca90")
    p.path((71,30),[(73,15,93,10,100,14),(101,25,90,42,71,30)],MINT)
    p.path((19,75),[(10,62,18,46,39,44),(47,45,49,38,67,39),
                    (94,37,117,53,112,81),(109,105,92,113,62,111),
                    (36,111,17,103,19,75)],"#c6be91")
    p.oval((41,67,87,96),"#dfd9aa",None)
    p.eye(42,64); p.eye(85,63)
    p.smile(64,82); triangle(p,(63,82),(70,82),(66,77),PAPER)
    p.feet([(39,109),(87,109)],"#b7af83",23)


MONSTERS = {
    "blob-with-boots": blob_with_boots, "boogey-box": boogey_box, "cave-critter": cave_critter,
    "cyclops": cyclops, "eyeball-spider": eyeball_spider, "eyestalk-slug": eyestalk_slug,
    "fangball": fangball, "flame-imp": flame_imp, "ghost": ghost, "horned-gremlin": horned_gremlin,
    "little-yeti": little_yeti, "lollipop-ghoul": lollipop_ghoul, "mini-kraken": mini_kraken,
    "mummy": mummy, "puddle-phantom": puddle_phantom, "skeleton": skeleton, "slime": slime,
    "tentacle-imp": tentacle_imp, "tiny-zombie": tiny_zombie, "vampire-bat": vampire_bat,
    "moonling": moonling, "lantern-lurk": lantern_lurk, "bubble-beast": bubble_beast,
    "teacup-troll": teacup_troll, "kite-spook": kite_spook, "jelly-juggler": jelly_juggler,
    "cloud-grump": cloud_grump, "toast-mimic": toast_mimic, "sock-goblin": sock_goblin,
    "sprout-ogre": sprout_ogre,
}


def preview(path, items, images):
    sheet = Image.new("RGBA",(1120,1000),"#faf4e9")
    draw = ImageDraw.Draw(sheet)
    title = ImageFont.load_default(size=47)
    body = ImageFont.load_default(size=21)
    label = ImageFont.load_default(size=18)
    draw.text((32,24),"Chargecraft Little Monsters", font=title, fill=INK)
    draw.text((34,80),f"{len(items)} characters   ·   30-pixel previews on plum backgrounds",
              font=body,fill="#675567")
    for i,item in enumerate(items):
        x,y = 24+i%6*180,124+i//6*171
        draw.rounded_rectangle((x,y,x+170,y+160),radius=19,fill="#fffdf8")
        art = images[item["id"]]
        place(sheet,art,x+34,y+5,104)
        draw.rounded_rectangle((x+107,y+81,x+151,y+117),radius=10,fill="#3a2942")
        place(sheet,art,x+114,y+84,30)
        draw.text((x+85,y+137),item["name"],font=label,fill=INK,anchor="mm")
    sheet.convert("RGB").save(path,optimize=True)


def render(out, preview_path):
    pack = Path(__file__).resolve().parents[1] / "releases/v001/characters/little-monsters/pack.json"
    items = json.loads(pack.read_text(encoding="utf-8"))["items"]
    if set(MONSTERS) != {item["id"] for item in items}:
        raise ValueError("Monster renderers do not match the pack manifest")
    out.mkdir(parents=True,exist_ok=True)
    images = {}
    silhouettes = set()
    for item in items:
        slug = item["id"]
        art = Pet()
        MONSTERS[slug](art)
        bounds = art.im.getbbox()
        if not bounds or min(bounds[0],bounds[1],512-bounds[2],512-bounds[3]) < 2:
            raise ValueError(f"Missing or clipped artwork for {slug}")
        image = art.export()
        alpha = image.getchannel("A").resize((30,30),Image.Resampling.LANCZOS)
        mask = alpha.point(lambda value: 255 if value > 127 else 0).tobytes()
        if mask in silhouettes:
            raise ValueError(f"Duplicate silhouette for {slug}")
        silhouettes.add(mask)
        images[slug] = image
        image.save(out / f"{slug}.png", optimize=True)
    cover = Image.new("RGBA",(320,128))
    for i,slug in enumerate(("mini-kraken","cyclops","vampire-bat","teacup-troll")):
        place(cover,images[slug],2+79*i,19,80)
    cover.save(out / "cover.webp",lossless=True)
    if preview_path:
        preview(preview_path,items,images)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--preview",type=Path)
    args = parser.parse_args()
    render(args.output,args.preview)
