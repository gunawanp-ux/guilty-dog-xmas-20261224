#!/usr/bin/env python3
"""Caught Red-Pawed: a guilty dog beside a ruined Christmas dinner.
Pure stdlib pixel painting (zlib/struct PNG writer). Writes entry.png
into MAKEFUN_OUTPUT_DIR when set (the repo may be read-only there),
otherwise preview.png beside this file (1024x1024)."""
import math, os, struct, zlib, random
W = H = 1024
random.seed(1224)
rows = [bytearray(W * 3) for _ in range(H)]

def px(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        r = rows[y]; i = x * 3
        if a >= 255:
            r[i], r[i+1], r[i+2] = c
        else:
            r[i]   = (c[0]*a + r[i]*(255-a)) // 255
            r[i+1] = (c[1]*a + r[i+1]*(255-a)) // 255
            r[i+2] = (c[2]*a + r[i+2]*(255-a)) // 255

def rect(x, y, w, h, c, a=255):
    for yy in range(max(0,y), min(H,y+h)):
        for xx in range(max(0,x), min(W,x+w)): px(xx, yy, c, a)

def ellipse(cx, cy, rx, ry, c, a=255):
    for yy in range(max(0,int(cy-ry)), min(H,int(cy+ry)+1)):
        t = (yy-cy)/ry
        if abs(t) > 1: continue
        dx = rx*math.sqrt(1-t*t)
        for xx in range(max(0,int(cx-dx)), min(W,int(cx+dx)+1)): px(xx, yy, c, a)

def circle(cx, cy, r, c, a=255): ellipse(cx, cy, r, r, c, a)

def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for yy in range(max(0,int(min(ys))), min(H,int(max(ys))+1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            for xx in range(max(0,int(xs[i])), min(W,int(xs[i+1])+1)): px(xx, yy, c, a)

def line(x1, y1, x2, y2, w, c, a=255):
    steps = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(steps+1):
        t = i/steps
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, c, a)

def curve(pts, w, c, a=255):
    for i in range(len(pts)-1): line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],w,c,a)

def rrect(x, y, w, h, r, c, a=255):
    rect(x+r, y, w-2*r, h, c, a); rect(x, y+r, w, h-2*r, c, a)
    for cx, cy in ((x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)): circle(cx,cy,r,c,a)

def star(cx, cy, r, c, a=255):
    pts=[]
    for i in range(10):
        ang=-math.pi/2+i*math.pi/5; rad=r if i%2==0 else r*0.45
        pts.append((cx+rad*math.cos(ang), cy+rad*math.sin(ang)))
    poly(pts,c,a)

def heart(cx, cy, s, c, a=255):
    circle(cx-s*0.45, cy-s*0.25, s*0.5, c, a); circle(cx+s*0.45, cy-s*0.25, s*0.5, c, a)
    poly([(cx-s*0.92,cy-s*0.05),(cx+s*0.92,cy-s*0.05),(cx,cy+s*1.05)], c, a)

def grad(y0, y1, c0, c1):
    for yy in range(y0, y1):
        t=(yy-y0)/max(1,y1-y0)
        c=tuple(int(c0[i]+(c1[i]-c0[i])*t) for i in range(3))
        rect(0,yy,W,1,c)

# ---------- room ----------
grad(0, 700, (92,38,44), (140,64,54))          # warm burgundy wall
grad(700, 1024, (96,58,36), (62,36,22))        # wooden floor
for i in range(9):                              # floor boards
    line(0, 730+i*36, W, 712+i*36, 3, (52,30,18), 120)
for x in range(-200, 1200, 170): line(x,1024,x+260,700,3,(52,30,18),90)
# wallpaper dots
for yy in range(40, 680, 72):
    for xx in range(36+((yy//72)%2)*36, W, 72): circle(xx,yy,4,(255,205,150),45)
# rug
ellipse(512, 930, 470, 105, (122,32,38)); ellipse(512,930,430,88,(150,44,44))
ellipse(512,930,360,66,(122,32,38))
for x in range(180,860,64): star(x,930,13,(240,190,110),150)

# window with snowy night, right
rrect(742,66,232,300,18,(70,40,26)); rrect(758,82,200,268,12,(24,38,74))
grad_win=[(30,48,92),(18,28,60)]
for yy in range(82,350):
    t=(yy-82)/268; c=tuple(int(grad_win[0][i]+(grad_win[1][i]-grad_win[0][i])*t) for i in range(3))
    rect(758,yy,200,1,c)
circle(898,140,34,(245,240,205)); circle(884,130,30,(30,48,92))
for _ in range(90): circle(random.randint(765,950),random.randint(90,335),random.choice([2,2,3]),(255,255,255),200)
ellipse(858,348,105,26,(235,242,250)); ellipse(800,338,60,20,(245,248,255))
rect(852,82,10,268,(70,40,26)); rect(758,208,200,10,(70,40,26))
# curtains
poly([(742,60),(800,60),(782,380),(742,380)],(158,36,44))
poly([(974,60),(916,60),(934,380),(974,380)],(158,36,44))
for x in (758,776): line(x,70,x-8,370,5,(110,22,32),160)
for x in (958,940): line(x,70,x+8,370,5,(110,22,32),160)
rect(730,48,256,16,(120,78,40)); circle(730,56,13,(190,140,70)); circle(986,56,13,(190,140,70))

# garland + stockings across top
pts=[(x, 26+38*math.sin(x/W*math.pi*3)) for x in range(0,W+1,32)]
curve(pts,13,(34,96,52)); curve([(x,y-5) for x,y in pts],6,(52,128,66))
for i,x in enumerate(range(40,W,64)):
    y=26+38*math.sin(x/W*math.pi*3)
    col=[(240,70,70),(250,200,80),(90,200,240),(240,140,200)][i%4]
    circle(x,y+16,9,col); circle(x-3,y+12,3,(255,255,255),220)
for x,col in ((250,(200,48,54)),(340,(44,130,80))):
    rrect(x,86,44,86,14,col); ellipse(x+38,168,26,18,col); rect(x,86,44,20,(250,244,230))
    star(x+22,128,11,(250,220,130))

# ---------- Christmas tree, left ----------
rect(128,640,44,70,(92,56,32))
for cy,rx,ry in ((560,185,150),(440,150,140),(325,112,125),(225,74,105)):
    ellipse(150,cy+12,rx,ry,(20,74,42))
    ellipse(150,cy,rx,ry,(30,104,56))
    ellipse(118,cy-28,rx*0.62,ry*0.6,(44,132,70),170)
for _ in range(46):
    yy=random.randint(170,660); spread=60+(yy-160)*0.24
    xx=150+random.randint(-int(spread),int(spread))
    col=random.choice([(240,70,70),(250,205,90),(100,205,245),(245,160,210),(255,240,200)])
    circle(xx,yy,9,col); circle(xx-3,yy-3,3,(255,255,255),230)
for yy in range(210,650,58):  # tinsel swags
    curve([(150-(yy-140)*0.22,yy),(150,yy+34),(150+(yy-140)*0.22,yy)],5,(245,205,105),200)
star(150,118,42,(255,214,92)); star(150,118,26,(255,236,160))
# presents under tree
for x,y,w,h,col,rib in ((36,700,110,76,(190,44,54),(250,215,120)),(150,716,96,62,(44,110,150),(245,245,245)),
                        (78,776,84,56,(44,140,84),(240,90,90))):
    ellipse(x+w//2,y+h+8,w//2,12,(0,0,0),70)
    rrect(x,y,w,h,8,col); rect(x+w//2-7,y,14,h,rib); rect(x,y+h//2-7,w,14,rib)
    ellipse(x+w//2-16,y-4,17,10,rib); ellipse(x+w//2+16,y-4,17,10,rib)

# ---------- dining table (the crime scene) ----------
ellipse(520,888,470,58,(0,0,0),80)
poly([(90,700),(950,700),(1010,872),(30,872)],(246,238,222))       # tablecloth
poly([(90,700),(950,700),(966,748),(74,748)],(255,250,238))
for x in range(120,940,82): line(x,752,x-16,866,5,(214,198,172),150)  # cloth folds
rect(30,852,980,20,(214,52,58))
for x in range(60,1000,64): star(x,862,8,(255,225,150))
# scattered feast: plates, gravy, peas, cranberry splats
def plate(cx,cy,rx,ry):
    ellipse(cx,cy+5,rx,ry,(0,0,0),55); ellipse(cx,cy,rx,ry,(238,242,246))
    ellipse(cx,cy,rx*0.76,ry*0.72,(214,224,234)); ellipse(cx,cy,rx*0.6,ry*0.54,(246,248,250))
plate(215,760,92,34); plate(845,768,96,36); plate(520,828,120,42)
for cx,cy,r in ((330,806,46),(690,812,54),(455,758,34),(610,742,28),(250,836,36),(790,842,42)):
    ellipse(cx,cy,r,r*0.42,(146,86,40),215); ellipse(cx-r//3,cy-4,r//2,r//5,(176,112,58),200)
for _ in range(70):  # peas everywhere
    circle(random.randint(90,950),random.randint(718,858),6,(84,168,72))
    circle(random.randint(90,950),random.randint(718,858),2,(170,225,150))
for _ in range(26):  # cranberry splatter
    circle(random.randint(110,930),random.randint(720,850),random.randint(4,11),(178,28,44),220)
# overturned turkey on its platter, centre-left
ellipse(360,742,150,42,(226,232,240)); ellipse(360,736,132,36,(248,250,252))
ellipse(352,700,118,66,(168,96,46)); ellipse(330,682,86,46,(196,122,62))
ellipse(300,668,44,24,(222,154,86),210)
for dx in (-78,78):  # drumsticks up in surrender
    line(352+dx,676,352+dx*1.5,612,34,(178,104,52))
    circle(352+dx*1.5,606,17,(250,244,228)); circle(352+dx*1.5-14,592,12,(250,244,228))
    circle(352+dx*1.5+14,592,12,(250,244,228))
for x in range(282,430,30): ellipse(x,724,15,9,(84,150,66))  # herbs
# toppled gravy boat + spilled wine glass + fallen candle
poly([(640,742),(742,742),(716,786),(664,786)],(240,244,248))
ellipse(690,742,52,15,(128,72,34)); line(742,752,776,736,12,(240,244,248))
ellipse(792,788,58,17,(128,72,34),220)
poly([(168,806),(226,780),(238,806),(196,832)],(205,225,240),170)
ellipse(196,842,52,13,(150,26,44),225)
rrect(878,716,20,64,7,(250,240,214)); ellipse(888,706,10,17,(255,176,66))
ellipse(888,700,5,10,(255,236,170)); circle(888,706,34,(255,190,90),46)
# broken plate shards + a lone sprout with a bite
for pts in ([(452,846),(512,830),(496,862)],[(528,852),(580,838),(566,868)],[(486,822),(526,814),(514,838)]):
    poly(pts,(236,242,248)); poly([(p[0],p[1]+4) for p in pts],(190,204,218),120)
circle(612,842,19,(92,164,76)); circle(626,830,13,(246,238,222))
curve([(600,830),(612,842),(606,856)],4,(58,120,52))

# ---------- THE DOG: sitting centre, fake innocence ----------
ellipse(565,872,190,34,(0,0,0),90)
# tail thumping guiltily
curve([(690,830),(790,846),(838,806)],34,(150,96,56))
curve([(690,830),(790,846),(838,806)],20,(176,120,72))
circle(842,802,24,(246,232,210))
# body
ellipse(565,724,158,168,(140,88,50))
ellipse(565,712,148,158,(172,114,66))
ellipse(540,682,104,118,(196,140,88),180)
ellipse(565,782,96,104,(246,230,204))          # cream chest
ellipse(565,796,72,82,(252,242,224))
# hind paws splayed, stained red
for cx in (428,702):
    ellipse(cx,856,72,30,(140,88,50)); ellipse(cx,850,64,26,(188,132,80))
    for dx in (-34,0,34):
        ellipse(cx+dx,842,17,13,(246,230,204)); circle(cx+dx,838,8,(190,32,48),235)
# front legs: one planted, one hiding a drumstick behind his back
line(500,742,486,842,52,(160,104,60)); ellipse(484,852,42,20,(246,230,204))
for dx in (-22,0,22): circle(484+dx,846,8,(190,32,48),240)
line(636,738,724,700,50,(160,104,60))           # arm sneaking sideways
ellipse(736,694,40,26,(246,230,204))
line(748,690,806,646,30,(178,104,52))           # hidden drumstick
circle(816,640,16,(250,244,228)); circle(830,628,11,(250,244,228)); circle(804,626,11,(250,244,228))
circle(724,688,9,(190,32,48),240); circle(748,700,8,(190,32,48),240)
# red paw-print trail leading straight to him
for i,(x,y) in enumerate(((300,912),(372,936),(452,916),(520,944))):
    ellipse(x,y,17,13,(190,32,48),215)
    for dx in (-18,-6,6,18): circle(x+dx,y-16,6,(190,32,48),215)
# head
ellipse(565,486,168,150,(140,88,50))
ellipse(565,474,158,142,(182,124,72))
ellipse(520,430,104,88,(204,148,94),170)
# floppy guilty ears, pinned down
ellipse(414,512,52,118,(104,62,34)); ellipse(420,500,38,100,(128,80,44))
ellipse(716,512,52,118,(104,62,34)); ellipse(710,500,38,100,(128,80,44))
# muzzle, cranberry-smeared
ellipse(565,556,96,66,(246,230,204)); ellipse(565,546,82,54,(252,242,224))
ellipse(505,578,30,17,(196,40,56),200); ellipse(628,584,24,14,(196,40,56),190)
circle(492,556,9,(196,40,56),220); circle(646,560,8,(196,40,56),220)
ellipse(565,520,34,24,(44,30,30)); ellipse(553,511,12,8,(255,255,255),200)  # nose
curve([(565,542),(565,562)],6,(90,58,44))
curve([(565,562),(528,580),(500,574)],6,(90,58,44))   # wobbly innocent smile
curve([(565,562),(602,580),(630,574)],6,(90,58,44))
ellipse(565,596,26,15,(238,128,148))                  # tiny tongue tip
# HUGE sideways guilty eyes
for cx in (492,638):
    ellipse(cx,452,47,54,(255,252,246))
    ellipse(cx,452,47,54,(0,0,0),0)
    circle(cx+27,462,25,(66,40,24)); circle(cx+27,462,15,(24,16,14))
    circle(cx+19,450,8,(255,255,255)); circle(cx+37,474,4,(255,255,255),220)
    curve([(cx-46,424),(cx,404),(cx+46,424)],9,(104,62,34))  # raised brows
# sweat drop of pure innocence
poly([(742,398),(762,442),(722,442)],(150,215,245)); circle(742,442,20,(150,215,245))
circle(735,436,6,(255,255,255),230)
# tilted Santa hat + crooked halo
poly([(452,382),(640,330),(700,392),(520,430)],(202,40,50))
ellipse(566,402,118,34,(250,246,238))
curve([(640,330),(724,300),(758,352)],34,(202,40,50)); circle(762,362,30,(250,246,238))
ellipse(565,300,86,20,(0,0,0),0)
for ang in range(0,360,4):  # halo ring, tilted
    t=math.radians(ang); x=565+88*math.cos(t); y=292+20*math.sin(t)-14*math.cos(t)
    circle(x,y,7,(255,214,92),235)
# bow tie, because he dressed for dinner
poly([(565,640),(492,610),(492,672)],(178,32,48)); poly([(565,640),(638,610),(638,672)],(178,32,48))
circle(565,640,17,(140,22,38))
# crumbs on chest
for _ in range(22): circle(random.randint(500,630),random.randint(700,850),random.randint(3,6),(196,140,80))

# extra evidence in the foreground: tipped cranberry bowl, carrots, paw prints on cloth
poly([(118,838),(210,838),(188,874),(140,874)],(64,120,170))
ellipse(164,838,47,13,(178,28,44))
for x,y in ((228,862),(262,848),(244,876)): circle(x,y,11,(196,36,54))
for x,y,ang in ((300,848,-0.4),(742,852,0.5),(806,826,-0.2)):
    line(x,y,x+58*math.cos(ang),y+58*math.sin(ang),17,(238,126,44))
    for d in (-0.5,0,0.5): line(x,y,x+26*math.cos(ang+2.6+d),y+26*math.sin(ang+2.6+d),6,(84,168,72))
for x,y in ((392,838),(668,724),(884,724)):
    ellipse(x,y,15,11,(190,32,48),200)
    for dx in (-15,-5,5,15): circle(x+dx,y-14,5,(190,32,48),200)
# a Christmas pudding rolling away, holly on top
circle(946,806,38,(96,54,34)); ellipse(946,782,38,17,(250,244,230))
circle(934,766,9,(196,36,54)); circle(956,764,9,(196,36,54))
ellipse(920,762,15,8,(52,140,72)); ellipse(972,762,15,8,(52,140,72))
curve([(880,820),(902,806),(922,820)],5,(150,96,56),180)

# vignette + warm glow
for yy in range(H):
    for xx in (0,1,2,3,W-4,W-3,W-2,W-1): px(xx,yy,(40,16,16),70)
circle(512,430,470,(255,196,110),16)

def save(path):
    raw=b"".join(b"\x00"+bytes(r) for r in rows)
    def chunk(tag,data):
        c=struct.pack(">I",len(data))+tag+data
        return c+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    png=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))
    png+=chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
    with open(path,"wb") as f: f.write(png)
    os.chmod(path, 0o644)
    print(path,len(png))

output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
if output_dir:
    # Grader runs us from a read-only repo; only the output dir is writable.
    os.makedirs(output_dir, exist_ok=True)
    save(os.path.join(output_dir, "entry.png"))
else:
    try:
        save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "preview.png"))
    except OSError:
        save(os.path.join(os.getcwd(), "preview.png"))
