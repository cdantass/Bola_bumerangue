import importlib.util, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
W,H,FPS=480,270,30
def achar_fonte():   # DejaVu do Linux ou a que vem com o matplotlib (Windows)
    c=['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
    m=importlib.util.find_spec("matplotlib")
    if m: c.append(os.path.join(os.path.dirname(m.origin),"mpl-data","fonts","ttf","DejaVuSans-Bold.ttf"))
    for f in c:
        if os.path.exists(f): return f
    sys.exit("Fonte DejaVu não encontrada: pip install matplotlib")
FB=achar_fonte()
F={s:ImageFont.truetype(FB,s) for s in (8,9,10,12,14,18,24,34)}
INK=(30,20,34,255)
def text(d,xy,s,size,fill,stroke=INK,anchor="mm",sw=1):
    d.fontmode="1"; d.text(xy,s,font=F[size],fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=stroke)
def sh(c,k): return tuple(max(0,min(255,int(v*k))) for v in c[:3])
def A(c): return tuple(c[:3])+(255,)

# ================= rostos =================
def outline(im):
    a=im.getchannel("A").point(lambda v:255 if v>0 else 0)
    big=a.filter(ImageFilter.MaxFilter(3))
    o=Image.new("RGBA",im.size,(0,0,0,0)); o.paste(INK,(0,0),big); o.alpha_composite(im); return o
def head(L,face):
    im=Image.new("RGBA",(32,34),(0,0,0,0)); d=ImageDraw.Draw(im); s=A(L["skin"]); h=A(L["hair"]); dk=A(sh(L["skin"],0.72)); st=L["style"]
    if st=="black": d.ellipse([3,0,27,21],fill=h)
    if st=="longo": d.polygon([(7,8),(19,5),(14,16),(13,29),(5,30),(4,16)],fill=h)
    d.ellipse([7,6,25,27],fill=s)                       # cabeça
    d.rectangle([11,23,23,27],fill=s)                   # queixo
    d.ellipse([5,14,11,21],fill=s); d.point((8,17),fill=dk); d.point((8,18),fill=dk)  # orelha
    if st in("curto","longo"): d.chord([7,4,25,20],180,350,fill=h); d.rectangle([7,10,10,15],fill=h)
    elif st=="black": d.chord([6,2,26,17],180,360,fill=h); d.rectangle([5,8,9,16],fill=h)
    elif st=="moicano": d.polygon([(10,8),(12,2),(15,5),(18,0),(20,5),(24,3),(22,9)],fill=h)
    elif st=="descolorido": d.chord([7,4,25,19],180,360,fill=A((250,228,140))); d.rectangle([7,10,10,13],fill=h)
    elif st=="coque": d.chord([7,4,25,20],180,350,fill=h); d.ellipse([6,1,14,9],fill=h)
    elif st=="bone":
        c=A(L.get("cap",(220,60,50))); d.chord([7,3,25,19],180,360,fill=c); d.rectangle([21,9,30,11],fill=c); d.rectangle([7,11,10,14],fill=h)
    elif st=="chapeu":
        d.rectangle([9,1,23,9],fill=A((244,238,220))); d.rectangle([9,7,23,9],fill=A((190,40,40))); d.rectangle([4,10,29,11],fill=A((230,222,200)))
    W_=A((255,255,255))
    if face=="dor":
        for ex in (15,22):
            d.line([ex-1,13,ex+2,17],fill=INK); d.line([ex+2,13,ex-1,17],fill=INK)
        d.ellipse([15,20,22,26],fill=A((90,20,34))); d.rectangle([17,24,20,25],fill=A((240,120,130)))
    else:
        if L.get("oculos"):
            d.rectangle([12,12,28,13],fill=INK); d.rectangle([13,13,18,17],fill=INK); d.rectangle([21,13,27,17],fill=INK)
            d.point((15,14),fill=A((120,230,255))); d.point((23,14),fill=A((255,150,220)))
        else:
            d.rectangle([14,12,18,17],fill=W_); d.rectangle([21,12,24,17],fill=W_)
            d.rectangle([17,14,18,16],fill=INK); d.rectangle([23,14,24,16],fill=INK)
            b=L.get("brow",0)
            d.line([13,10+b,18,10-b],fill=INK,width=2 if st!="longo" else 1); d.line([21,10-b,25,10+b],fill=INK,width=2 if st!="longo" else 1)
        m=L["boca"]
        if face=="esforco": m="dentes"
        if m=="sorriso":
            d.chord([13,16,24,25],0,180,fill=A((110,24,36))); d.rectangle([14,21,23,21],fill=W_); d.point((18,21),fill=A((110,24,36)))
        elif m=="lingua": d.line([14,22,23,21],fill=A((110,24,36)),width=2); d.rectangle([20,23,23,26],fill=A((240,100,120)))
        elif m=="bico": d.ellipse([20,20,25,24],fill=A(sh(L["skin"],0.6)))
        elif m=="dentes": d.rectangle([14,20,24,24],fill=W_,outline=INK); d.line([14,22,24,22],fill=INK)
        elif m=="bigode": d.polygon([(14,22),(19,19),(27,22),(23,23),(19,21),(16,23)],fill=h); d.line([18,24,22,24],fill=A((110,24,36)))
        else: d.line([15,23,19,23],fill=A((110,24,36))); d.line([19,23,23,21],fill=A((110,24,36)))
        if L.get("barba"): d.chord([10,18,25,29],20,160,fill=h)
    # narigão
    d.ellipse([22,15,29,21],fill=s); d.arc([22,15,29,21],300,130,fill=dk); d.point((26,16),fill=A(sh(L["skin"],1.18)))
    if face=="esforco": d.point((28,8),fill=A((150,220,255))); d.rectangle([29,9,30,11],fill=A((150,220,255)))
    return outline(im)

# ================= corpo =================
def V(a,l): r=math.radians(a); return (math.sin(r)*l, math.cos(r)*l)
def add(p,q): return (p[0]+q[0],p[1]+q[1])
def cr(keys,p):
    n=len(keys); x=(p%1)*n; i=int(x); t=x-i; out=[]
    for k in range(len(keys[0])):
        a,b,c,e=(keys[(i+j-1)%n][k] for j in range(4))
        out.append(0.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3))
    return out
LEG=[(34,8),(14,30),(-6,20),(-30,14),(-30,70),(-4,112),(30,95),(46,36)]
def run_pose(p): return dict(lean=11,legs=[cr(LEG,p),cr(LEG,p+0.5)],arms=[(-42*math.cos(2*math.pi*p),75),(42*math.cos(2*math.pi*p),75)],air=max(0,-math.cos(4*math.pi*p))*2)
def walk_pose(p):
    a=math.sin(2*math.pi*p); b=math.cos(2*math.pi*p)
    return dict(lean=3,legs=[(24*a,6+45*max(0,b)),(-24*a,6+45*max(0,-b))],arms=[(-24*a,20),(24*a,20)],air=0)
def idle_pose(p):
    b=math.sin(2*math.pi*p); return dict(lean=6+2*b,legs=[(16,14+4*b),(-16,10+4*b)],arms=[(30+8*b,55),(-24-8*b,45)],air=0)
def kick_pose(u):
    K=[((-34,75),(8,10),50,-40),((-55,95),(6,14),70,-55),((62,14),(-10,16),-55,45),((88,28),(-8,8),-70,60)]
    i=min(2,int(u*3)); t=min(1,u*3-i)
    f=lambda a,b:a+(b-a)*t
    a,b=K[i],K[i+1]
    return dict(lean=f(10,-6),legs=[(f(a[0][0],b[0][0]),f(a[0][1],b[0][1])),(f(a[1][0],b[1][0]),f(a[1][1],b[1][1]))],arms=[(f(a[2],b[2]),35),(f(a[3],b[3]),35)],air=0)
def fall_pose(u): return dict(lean=-24,legs=[(60,60),(30,30)],arms=[(-130,15),(120,20)],air=0)

CW,CH,FEET=96,100,92
def body(L,pose,face="normal"):
    im=Image.new("RGBA",(CW,CH),(0,0,0,0))
    skin=L["skin"]; hip=(46,60)
    T,S=15,15
    feet=[]
    for hipa,bend in pose["legs"]:
        k=add(hip,V(hipa,T)); f=add(k,V(hipa-bend,S)); feet.append((k,f))
    low=max(f[1] for k,f in feet); dy=(FEET-4-low)-pose["air"]; hip=(hip[0],hip[1]+dy); feet=[((k[0],k[1]+dy),(f[0],f[1]+dy)) for k,f in feet]
    chest=add(hip,V(180-pose["lean"],19))
    def seg(layer,a,b,w,col):
        d=ImageDraw.Draw(layer); d.line([a,b],fill=A(col),width=w)
        for p in (a,b): d.ellipse([p[0]-w/2+0.5,p[1]-w/2+0.5,p[0]+w/2-0.5,p[1]+w/2-0.5],fill=A(col))
    def mix(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    def leg(i,dim):
        l=Image.new("RGBA",(CW,CH),(0,0,0,0)); k,f=feet[i]; sk=sh(skin,dim)
        seg(l,hip,k,7,sk); seg(l,k,f,6,sk)
        seg(l,hip,mix(hip,k,L.get("shortlen",0.7)),9,sh(L["short"],dim))
        if L.get("calca"): seg(l,hip,k,8,sh(L["short"],dim)); seg(l,k,mix(k,f,0.85),7,sh(L["short"],dim))
        ang=pose["legs"][i][0]-pose["legs"][i][1]; toe=add(f,(7,1 if ang>-40 else 4))
        foot=L["foot"]
        if foot=="descalco":
            seg(l,f,toe,4,sk); d=ImageDraw.Draw(l); d.point((int(toe[0])+2,int(toe[1])),fill=A(sh(skin,1.2*dim)))
        elif foot=="chinelo":
            seg(l,f,toe,4,sk); d=ImageDraw.Draw(l); d.line([f[0]-2,f[1]+3,toe[0]+1,toe[1]+3],fill=A(sh(L.get("fcor",(40,120,220)),dim)),width=2); d.line([f[0]+2,f[1]-2,f[0]+4,f[1]+2],fill=A(sh(L.get("fcor",(40,120,220)),dim)))
        else:
            seg(l,mix(k,f,0.6),f,6,sh(L.get("meia",(240,240,240)),dim)); seg(l,f,toe,6,sh(L["fcor"],dim))
        im.alpha_composite(outline(l))
    def arm(i,dim):
        l=Image.new("RGBA",(CW,CH),(0,0,0,0)); a,el=pose["arms"][i]
        sho=add(chest,(1,3)); e=add(sho,V(a,11)); ha=add(e,V(a+el,10))
        seg(l,sho,e,5,sh(skin,dim)); seg(l,e,ha,4,sh(skin,dim))
        d=ImageDraw.Draw(l); d.ellipse([ha[0]-3,ha[1]-3,ha[0]+2,ha[1]+2],fill=A(sh(skin,dim)))
        if L["top"] in("camisa","florida","listrada"): seg(l,sho,mix(sho,e,0.6),6,sh(L["shirt"],dim))
        im.alpha_composite(outline(l))
    arm(1,0.72); leg(1,0.72); leg(0,1.0)
    l=Image.new("RGBA",(CW,CH),(0,0,0,0)); d=ImageDraw.Draw(l)
    top=L["top"]; base=skin if top in("nu","bikini","regata") else L["shirt"]
    tor=[(chest[0]-9,chest[1]+1),(chest[0]+8,chest[1]+1),(hip[0]+6,hip[1]+1),(hip[0]-6,hip[1]+1)]
    d.polygon(tor,fill=A(base)); d.ellipse([chest[0]-9,chest[1]-3,chest[0]+8,chest[1]+7],fill=A(base))
    cx,cy=chest
    if top=="nu":
        d.arc([cx-4,cy+2,cx+7,cy+10],20,160,fill=A(sh(skin,0.7))); d.point((int((cx+hip[0])/2)+1,int((cy+hip[1])/2)+4),fill=A(sh(skin,0.6)))
    if top=="regata": d.polygon([(cx-5,cy-1),(cx+5,cy-1),(cx+7,cy+6),(hip[0]+6,hip[1]),(hip[0]-6,hip[1]),(cx-7,cy+6)],fill=A(L["shirt"]))
    if top=="bikini": d.polygon([(cx-8,cy+3),(cx+8,cy+3),(cx+6,cy+9),(cx-6,cy+9)],fill=A(L["shirt"]))
    if top=="listrada":
        for y in range(int(cy)+2,int(hip[1]),4):
            d.line([cx-6,y,cx+6,y],fill=A((245,245,240)))
    if top=="florida":
        for ox,oy in ((-4,3),(3,6),(-1,11),(4,13),(-5,15)): d.rectangle([cx+ox,cy+oy,cx+ox+1,cy+oy+1],fill=A((255,240,120)))
    if top in("camisa","regata"):
        d.line([cx+6,cy+4,hip[0]+4,hip[1]-2],fill=A(sh(L["shirt"],0.78)),width=2)
    if L.get("num"): text(d,(cx-1,cy+10),L["num"],9,(20,110,60,255),sw=0)
    d.polygon([(hip[0]-7,hip[1]-3),(hip[0]+7,hip[1]-3),(hip[0]+7,hip[1]+4),(hip[0]-7,hip[1]+4)],fill=A(L["short"]))
    im.alpha_composite(outline(l))
    hd=head(L,face); ht=add(chest,V(180-pose["lean"],3))
    im.alpha_composite(hd,(int(ht[0])-15,int(ht[1])-25))
    arm(0,1.0)
    if L.get("camera"):
        d=ImageDraw.Draw(im); d.rectangle([cx+1,cy+9,cx+9,cy+15],fill=INK); d.rectangle([cx+4,cy+10,cx+6,cy+13],fill=(150,200,240,255))
    return im

S1,S2,S3,S4=(232,172,128),(190,128,90),(140,90,62),(98,62,48)
def look(**k):
    d=dict(skin=S2,hair=(34,24,26),style="curto",boca="sorriso",top="camisa",shirt=(230,60,60),short=(40,60,120),foot="descalco"); d.update(k); return d
HERO=look(skin=S2,style="descolorido",boca="sorriso",shirt=(250,208,40),short=(34,82,190),num="10",foot="tenis",fcor=(30,200,170),brow=1)
FOES=[ # (x, visual)
 (430, look(skin=S3,style="black",boca="lingua",top="nu",short=(220,50,60))),
 (760, look(skin=S1,style="moicano",boca="dentes",top="regata",shirt=(240,240,236),short=(40,140,90),brow=2)),
 (1150,look(skin=S4,style="bone",cap=(40,110,220),boca="bico",shirt=(250,130,30),short=(40,40,50))),
 (1750,look(skin=S2,style="descolorido",boca="sorriso",top="nu",short=(30,160,190),oculos=True)),
 (2620,look(skin=S1,style="chapeu",boca="bigode",top="florida",shirt=(30,140,130),short=(196,170,120),foot="tenis",fcor=(230,230,230),camera=True)),
 (3250,look(skin=S3,style="chapeu",boca="smirk",top="listrada",shirt=(200,40,50),short=(236,232,220),calca=True,foot="tenis",fcor=(244,244,240),meia=(236,232,220))),
 (3900,look(skin=S1,style="curto",hair=(190,140,70),boca="dentes",top="nu",short=(250,90,40),shortlen=0.45,brow=2)),
 (4300,look(skin=S3,style="coque",boca="bico",top="regata",shirt=(130,70,190),short=(240,200,50),foot="chinelo",fcor=(40,120,220),oculos=True)),
 (4700,look(skin=S4,style="black",boca="lingua",top="nu",short=(20,120,70),shortlen=0.35)),
]
BEACH=[(3800,look(skin=S2,style="longo",boca="sorriso",top="bikini",shirt=(240,70,130),short=(240,70,130),shortlen=0.3),1),
 (4120,look(skin=S1,style="bone",cap=(250,210,40),boca="bigode",top="regata",shirt=(60,170,220),short=(230,90,60),foot="chinelo",fcor=(230,60,60)),-1),
 (4520,look(skin=S4,style="longo",boca="smirk",top="bikini",shirt=(250,190,30),short=(40,150,140),shortlen=0.35,foot="chinelo",fcor=(250,250,250)),1),
 (4900,look(skin=S1,style="curto",boca="sorriso",top="nu",short=(40,80,200),shortlen=0.3,oculos=True),-1)]

# ================= cenário =================
END=4950; TW=END+W; DROP=200; BASE=236
def gy(x):
    u=min(1,max(0,(x-1330)/1000)); u=u*u*(3-2*u)*0.35+u*0.65; return BASE+DROP*u
WH=H+DROP
def speck(im,box,cols,n,seed):
    d=ImageDraw.Draw(im); r=random.Random(seed)
    for _ in range(n):
        x=r.randrange(box[0],box[2]); y=r.randrange(box[1],box[3])
        if im.getpixel((x,y))[3]: d.point((x,y),fill=A(r.choice(cols)))
PAINT=[(236,116,100),(80,190,200),(246,196,70),(150,200,110),(226,130,190),(120,150,230),(240,232,214)]
def house(d,x,y,w,h,c,r):
    brick=r.random()<0.3; c=(186,92,66) if brick else c
    d.rectangle([x,y,x+w,y+h],fill=A(c),outline=INK)
    if brick:
        for j in range(y+3,y+h,4):
            d.line([x+1,j,x+w-1,j],fill=A(sh(c,0.75)))
            for i in range(x+2+((j//4)%2)*4,x+w,8): d.line([i,j-3,i,j-1],fill=A(sh(c,0.75)))
    d.rectangle([x+w-6,y+1,x+w-1,y+h-1],fill=A(sh(c,0.82)))
    d.rectangle([x-2,y-3,x+w+2,y],fill=(196,188,178,255),outline=INK)
    for wx in range(x+6,x+w-18,24):
        for wy in range(y+8,y+h-16,30):
            d.rectangle([wx,wy,wx+14,wy+14],fill=(58,82,120,255),outline=(244,240,232,255)); d.line([wx+7,wy,wx+7,wy+14],fill=(244,240,232,255)); d.line([wx+2,wy+10,wx+5,wy+3],fill=(160,200,240,255))
    if r.random()<0.6:
        tx=x+r.randint(3,max(4,w-20)); d.rectangle([tx,y-14,tx+16,y-4],fill=(40,110,200,255),outline=INK); d.rectangle([tx-1,y-16,tx+17,y-13],fill=(70,140,220,255),outline=INK)
    if r.random()<0.4:
        d.line([x+4,y+4,x+w-4,y+7],fill=INK)
        for i in range(x+8,x+w-10,11): d.rectangle([i,y+5,i+6,y+13],fill=A(r.choice(PAINT)))

def mural_face(d,x,y):   # retrato original: mulher de turbante
    d.ellipse([x-34,y-42,x+34,y+30],fill=(250,190,40,255))
    d.polygon([(x-30,y+50),(x-16,y+22),(x+16,y+22),(x+34,y+50)],fill=(226,60,90,255))
    d.rectangle([x-7,y+10,x+7,y+26],fill=(108,66,48,255))
    d.ellipse([x-18,y-18,x+18,y+22],fill=(128,80,56,255),outline=INK)
    d.ellipse([x-22,y-42,x+22,y-6],fill=(30,170,160,255),outline=INK); d.polygon([(x-4,y-40),(x+14,y-52),(x+18,y-36)],fill=(30,170,160,255),outline=INK)
    for k in range(-16,17,8): d.line([x+k,y-36,x+k//2,y-14],fill=(240,240,230,255),width=2)
    for s in (-8,8): d.arc([x+s-5,y-6,x+s+5,y+2],200,340,fill=INK); d.ellipse([x+s-2,y-2,x+s+2,y+2],fill=INK)
    d.line([x,y,x-2,y+8],fill=(90,50,36,255)); d.chord([x-8,y+7,x+8,y+18],10,170,fill=(170,50,60,255))
    for s in (-20,20): d.ellipse([x+s-4,y+6,x+s+4,y+14],outline=(255,220,60,255),width=2)

def mural_craque(d,x,quem):   # caricaturas grafitadas na quadra, com nome parodiado
    W_=(255,255,255,255); GOLD=(255,222,50,255); BOCA=(120,26,40,255)
    fundo,pele,nome={"gaucho":((240,80,130),(146,94,64),"RONALDIM"),"fenomeno":((40,190,140),(178,122,84),"RONALDÃO"),
                     "neyrio":((130,80,210),(204,142,100),"NEYRIO")}[quem]
    dk=A(sh(pele,0.72)); s=A(pele)
    for k in range(16):    # raios de spray
        a=k*math.pi/8; b=a+0.2; d.polygon([(x,126),(x+math.cos(a)*39,126+math.sin(a)*38),(x+math.cos(b)*39,126+math.sin(b)*38)],fill=A(sh(fundo,1.25)))
    d.ellipse([x-33,93,x+33,159],fill=A(fundo),outline=INK)
    d.polygon([(x-27,168),(x-19,152),(x+19,152),(x+27,168)],fill=(250,208,40,255),outline=INK); d.line([x-8,152,x,158,x+8,152],fill=(20,130,70,255),width=2)
    def olho(ex,ey,q,px=0,py=0): d.ellipse([ex-q,ey-q,ex+q,ey+q],fill=W_,outline=INK); d.rectangle([ex-1+px,ey-1+py,ex+1+px,ey+1+py],fill=INK)
    if quem=="gaucho":
        cab=(34,24,26,255)
        for k in range(9):   # cachos compridos
            yy=104+k*6
            for lado in (-1,1): xx=x+lado*(20+(k%2)*3); d.ellipse([xx-6,yy-5,xx+6,yy+5],fill=cab); d.arc([xx-4,yy-3,xx+3,yy+3],180,320,fill=(92,70,70,255))
        d.ellipse([x-18,94,x+18,146],fill=s,outline=INK); d.chord([x-19,91,x+19,122],180,360,fill=cab); d.rectangle([x-18,105,x+18,109],fill=W_,outline=INK)
        olho(x-8,116,4,1); olho(x+8,116,4,-1); d.line([x-13,111,x-4,111],fill=INK); d.line([x+4,111,x+13,111],fill=INK)
        d.ellipse([x-6,118,x+6,127],fill=s,outline=dk)
        d.chord([x-15,118,x+15,146],5,175,fill=BOCA,outline=INK)          # sorrisão dentuço
        for k in (-9,-3,3): d.rectangle([x+k,132,x+k+6,140 if k==-3 else 139],fill=W_,outline=(150,150,170,255))
        d.rectangle([x+24,146,x+32,154],fill=s,outline=INK); d.line([x+25,146,x+21,139],fill=s,width=3); d.line([x+32,148,x+37,141],fill=s,width=3)   # hang loose
    elif quem=="fenomeno":
        d.ellipse([x-26,114,x-17,128],fill=s,outline=INK); d.ellipse([x+17,114,x+26,128],fill=s,outline=INK)
        d.ellipse([x-20,95,x+20,150],fill=s,outline=INK)
        for yy in range(98,108,2):
            for xx in range(x-13+(yy//2)%2,x+14,3): d.point((xx,yy),fill=dk)
        d.chord([x-12,94,x+12,116],180,360,fill=(44,30,28,255)); d.rectangle([x-8,103,x+8,106],fill=(44,30,28,255))   # o corte lendário
        olho(x-8,118,5,2,1); olho(x+8,118,5,-2,1); d.line([x-14,110,x-4,112],fill=INK,width=2); d.line([x+4,112,x+14,110],fill=INK,width=2)
        d.ellipse([x-6,121,x+6,130],fill=s,outline=dk)
        d.chord([x-13,123,x+13,146],5,175,fill=BOCA,outline=INK); d.rectangle([x-8,135,x-2,142],fill=W_,outline=(150,150,170,255)); d.rectangle([x+2,135,x+8,142],fill=W_,outline=(150,150,170,255))   # janelinha
    else:
        d.ellipse([x-25,114,x-16,126],fill=s,outline=INK); d.ellipse([x+16,114,x+25,126],fill=s,outline=INK)
        d.ellipse([x-18,97,x+18,148],fill=s,outline=INK)
        d.polygon([(x-15,107),(x-19,96),(x-10,99),(x-9,88),(x-2,96),(x+3,86),(x+7,96),(x+16,90),(x+15,107)],fill=(255,226,110,255),outline=INK)
        for k in (-8,8): d.line([x+k-5,113,x+k+5,117],fill=INK,width=2); d.line([x+k+5,113,x+k-5,117],fill=INK,width=2)   # olho espremido
        d.ellipse([x-5,117,x+5,126],fill=s,outline=dk)
        d.ellipse([x-11,127,x+11,144],fill=BOCA,outline=INK); d.rectangle([x-7,128,x+7,131],fill=W_); d.ellipse([x-6,136,x+6,143],fill=(240,104,128,255))
        for lado in (-1,1):   # chororô de desenho animado
            for k in range(4): xx=x+lado*(16+k*5); yy=119+k*k*2; d.ellipse([xx-2,yy-2,xx+2,yy+3],fill=(130,225,255,255),outline=(30,110,180,255))
        d.rectangle([x+17,91,x+37,103],fill=W_,outline=INK); d.polygon([(x+20,103),(x+26,103),(x+18,109)],fill=W_); text(d,(x+27,97),"AI!",8,(220,40,50,255),sw=0)
    text(d,(x,170),nome,10,GOLD,sw=1)

def world():
    im=Image.new("RGBA",(TW,WH),(0,0,0,0)); d=ImageDraw.Draw(im); r=random.Random(3)
    # ---------- quadra: casas empilhadas, grade, paredão, piso
    CE=1000
    for row,(yy,sc) in enumerate(((18,1),(44,2))):
        x=-20
        while x<CE:
            w=r.randint(46,84); house(d,x,yy+r.randint(-10,14),w,110,r.choice(PAINT),r); x+=w+r.randint(-6,3)
    for x in range(0,CE,9): d.line([x,66,x,84],fill=INK)
    d.line([0,66,CE,66],fill=INK,width=2)
    d.rectangle([0,83,CE,196],fill=(22,108,208,255)); d.rectangle([0,81,CE,86],fill=(150,200,246,255),outline=INK)
    d.rectangle([0,178,CE,196],fill=(14,72,150,255))
    # grafites
    for cx,c in ((40,(250,120,40)),(300,(240,60,140)),(640,(60,210,120)),(930,(250,200,30))):
        for k in range(14):
            px=cx+r.randint(-60,60); py=r.randint(100,168); q=r.randint(5,16)
            d.polygon([(px,py-q),(px+q,py),(px,py+q//2),(px-q,py+2)],fill=A(sh(c,r.uniform(0.75,1.15))))
    mural_face(d,185,136)
    text(d,(356,116),"FAVELA",34,(255,224,50,255),sw=3); text(d,(356,152),"É CULTURA",24,(255,255,255,255),sw=2)
    for x in (470,520,560):   # pipas
        y=r.randint(104,130)-84; c=r.choice(PAINT)
        d.polygon([(x,y-13),(x+11,y),(x,y+16),(x-11,y)],fill=A(c),outline=INK); d.line([x,y-13,x,y+16],fill=INK); d.line([x,y+16,x+8,y+30,x-2,y+44],fill=(240,240,240,255))
    for cx,quem in ((478,'gaucho'),(560,'fenomeno'),(642,'neyrio')): mural_craque(d,cx,quem)
    # caixas de som + passinho
    for k in range(2):
        x=700+k*34; d.rectangle([x,128,x+30,190],fill=(34,30,44,255),outline=INK)
        for cy,q in ((145,8),(172,12)): d.ellipse([x+15-q,cy-q,x+15+q,cy+q],fill=(90,90,110,255),outline=INK); d.ellipse([x+12,cy-3,x+18,cy+3],fill=INK)
    text(d,(828,134),"DA QUEBRADA",18,(255,120,180,255),sw=2); text(d,(828,160),"PRO MUNDO",18,(120,240,255,255),sw=2)
    d.ellipse([928,104,988,164],fill=(250,250,246,255),outline=INK,width=2)
    d.polygon([(958,124),(969,132),(965,145),(951,145),(947,132)],fill=INK)
    for p in ((958,124),(969,132),(965,145),(951,145),(947,132)): d.line([p,(958+(p[0]-958)*3,136+(p[1]-136)*3)],fill=INK)
    text(d,(958,176),"RAIZ",14,(255,224,50,255),sw=2)
    d.rectangle([78,96,108,116],fill=(240,240,240,255),outline=INK); d.rectangle([88,104,98,112],outline=(230,60,40,255)); d.arc([85,108,101,122],0,180,fill=(250,120,20,255),width=2)
    d.rectangle([0,196,CE,WH],fill=(30,92,214,255))
    for y in range(198,H,4):
        for x in range((y//4)%2*4,CE,8): d.point((x,y),fill=(70,132,240,255)); d.point((x+1,y+1),fill=(20,70,176,255))
    for yy in (204,262): d.line([0,yy,CE,yy],fill=(236,60,50,255),width=3)
    for x in (120,520,900): d.line([x,204,x-34,262],fill=(236,60,50,255),width=3)
    d.line([0,232,CE,224],fill=(40,170,100,255),width=5); d.ellipse([470,212,590,252],outline=(255,214,50,255),width=2)
    text(d,(300,250),"2",18,(255,255,255,255),sw=0)
    # ---------- viela + ladeira (rua de pedra, sem escada)
    for tier in (3,2,1,0):                     # casinhas empilhadas na encosta
        x=CE-(tier%2)*20
        while x<2330-tier*8:
            w=r.randint(38,62); h=r.randint(36,52)
            y=int(gy(x+w/2))-34-h-tier*40+r.randint(-7,7)
            x2=min(x+w,2332)
            if x2-x>24: house(d,x,y,x2-x,int(gy(x2))-y-30 if tier==0 else h+14,r.choice(PAINT),r)
            x+=w+r.randint(-3,7 if tier>1 else 1)
    d.rectangle([CE,62,CE+8,int(gy(CE))-30],fill=(196,188,178,255),outline=INK)
    poly=[(x,int(gy(x))-34) for x in range(CE,2341,4)]+[(2340,WH),(CE,WH)]
    d.polygon(poly,fill=(172,166,160,255),outline=INK)
    road=[(x,int(gy(x))-20) for x in range(CE,2341,4)]+[(2340,WH),(CE,WH)]
    d.polygon(road,fill=(108,104,116,255))
    for x in range(CE+6,2330,13):
        for j in range(0,80,8):
            y=int(gy(x))-15+j+((x//13)%2)*3
            if y<WH-4: d.rectangle([x,y,x+9,y+4],fill=A(sh((140,134,142),r.uniform(0.82,1.1))))
    for x in (1120,1520,1950):
        y=int(gy(x))-30; d.rectangle([x,y-130,x+4,y],fill=(78,66,60,255),outline=INK)
        for k in range(3): d.line([x+2,y-126+k*6,x+300,y-126+k*6+int(gy(x+300)-gy(x))],fill=INK)
    text(d,(1100,int(gy(1100))-60),"BECO DA ALEGRIA",10,(255,240,200,255))
    # ---------- Escadaria Selarón (ao fundo, a rua passa na frente)
    sx=2330; g=int(gy(2600))
    d.rectangle([sx,g-260,sx+600,g-20],fill=(176,44,40,255))
    tiles=[(232,60,44),(250,196,40),(36,140,86),(40,100,200),(244,240,232),(240,120,40),(70,180,200)]
    for wx0,wx1 in ((sx,sx+150),(sx+450,sx+600)):
        for yy in range(g-258,g-24,9):
            for xx in range(wx0+2,wx1-6,9):
                d.rectangle([xx,yy,xx+7,yy+7],fill=A(r.choice(tiles) if r.random()<0.35 else (190,48,42)))
    n=20
    for i in range(n):
        u=i/n; y1=g-24-i*12; half=150-u*70; cx=sx+300
        d.rectangle([cx-half,y1-12,cx+half,y1],fill=(204,52,44,255))
        for xx in range(int(cx-half)+1,int(cx+half)-6,8):
            c=(36,140,86) if abs(xx-cx)<12 else (250,196,40) if abs(xx-cx)<22 else (40,100,200) if abs(xx-cx)<28 else r.choice(tiles) if r.random()<0.25 else (204,52,44)
            d.rectangle([xx,y1-9,xx+6,y1-2],fill=A(c))
        d.rectangle([cx-half,y1-13,cx+half,y1-11],fill=(236,226,206,255))
    d.line([sx+150,g-24,sx+220,g-264],fill=INK,width=2); d.line([sx+450,g-24,sx+380,g-264],fill=INK,width=2)
    d.rectangle([sx+22,g-112,sx+142,g-80],fill=(244,240,228,255),outline=(40,100,200,255),width=3)
    text(d,(sx+82,g-102),"ESCADARIA",10,(30,60,140,255),sw=0); text(d,(sx+82,g-90),"SELARÓN",12,(176,44,40,255),sw=0)
    d.rectangle([2330,g-22,2940,WH],fill=(108,104,116,255)); d.rectangle([2330,g-28,2940,g-20],fill=(200,192,180,255),outline=INK)
    for x in range(2340,2930,13):
        for j in range(0,50,8): d.rectangle([x,g-14+j+((x//13)%2)*3,x+9,g-10+j+((x//13)%2)*3],fill=A(sh((140,134,142),r.uniform(0.85,1.1))))
    # ---------- sobrados que vão diminuindo até o mar aparecer
    r2=random.Random(11); x=2944
    for w,h,c in ((74,150,PAINT[2]),(62,122,PAINT[4]),(66,98,PAINT[1]),(50,72,PAINT[0])):
        house(d,x,g-28-h,w,h,c,r2)
        d.rectangle([x+w//2-7,g-52,x+w//2+7,g-28],fill=(92,58,44,255),outline=INK); d.point((x+w//2+4,g-40),fill=(250,210,80,255))
        x+=w+3
    # chão: pedra -> calçadão -> areia
    for x in range(2940,TW):
        top=g-28; m=min(1,max(0,(x-3100)/420))
        d.line([x,g-22,x,WH],fill=(108,104,116,255))
        for y in range(g-22,WH):
            if r.random()<m*m*1.4 or x>3560:
                wave=(y-g+int(round(math.sin(x/17+(y-g)//16*0.6)*6)))%16
                im.putpixel((x,y),(48,44,56,255) if wave<7 else (236,232,220,255))
        d.line([x,g-28,x,g-23],fill=(206,198,184,255))
    def palm(x,hh):
        base=g-24; pts=[(x+int(math.sin(i/8*1.6)*12),base-hh*i//8) for i in range(9)]
        d.line(pts,fill=INK,width=8); d.line(pts,fill=(150,110,70,255),width=6)
        for p in pts[1:-1]: d.line([p[0]-3,p[1],p[0]+3,p[1]],fill=(96,70,48,255))
        tx,ty=pts[-1]
        for a in (-170,-140,-105,-75,-40,-8,25,160):
            q=math.radians(a); leaf=[(tx+math.cos(q)*40*u,ty+math.sin(q)*40*u+24*u*u) for u in (0,.35,.7,1)]
            d.polygon(leaf+[(p[0],p[1]+7) for p in leaf[::-1][1:]],fill=(46,150,70,255),outline=(20,80,50,255))
        d.ellipse([tx-4,ty,tx+2,ty+7],fill=(130,90,40,255)); d.ellipse([tx+1,ty-1,tx+7,ty+6],fill=(130,90,40,255))
    for x,hh in ((3220,90),(3380,120),(3560,150),(3850,135),(4100,155),(4420,140),(4700,160),(5000,140),(5260,150)): palm(x,hh)
    def kiosk(x,label):
        y=g-28; d.rectangle([x,y-52,x+74,y],fill=(244,240,232,255),outline=INK); d.rectangle([x+6,y-40,x+68,y-18],fill=(60,44,50,255))
        for k in range(8): d.ellipse([x+9+k*7,y-28,x+15+k*7,y-20],fill=A(r.choice([(90,180,80),(250,180,40),(230,70,60)])))
        d.polygon([(x-10,y-52),(x+84,y-52),(x+70,y-68),(x+4,y-68)],fill=(30,140,170,255),outline=INK); text(d,(x+37,y-60),label,8,(255,255,255,255),sw=0)
    kiosk(3720,"ÁGUA DE COCO"); kiosk(4560,"MATE GELADO")
    text(d,(3640,g-175),"COPACABANA",24,(255,255,255,255),stroke=(20,80,130,255),sw=2)
    return im

def sky():
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im)
    bands=[(52,132,220),(72,150,228),(96,170,234),(124,190,240),(156,208,244),(190,224,246),(216,236,246)]
    for i,c in enumerate(bands): d.rectangle([0,i*30,W,H if i==6 else i*30+29],fill=A(c))
    for i in range(1,7):
        for x in range(0,W,2): d.point((x+(i%2),i*30-1),fill=A(bands[i])); 
    d.ellipse([392,22,420,50],fill=(255,244,190,255))
    for cx,cy in ((60,40),(230,24),(330,66)):
        for ox,oy,q in ((0,0,12),(14,-5,15),(30,0,11),(14,4,12)): d.ellipse([cx+ox-q,cy+oy-q//2,cx+ox+q,cy+oy+q//2],fill=(248,252,255,255))
    return im
def far():
    w=W+int(END*0.1)+20; im=Image.new("RGBA",(w,H+80),(0,0,0,0)); d=ImageDraw.Draw(im)
    def peak(cx,top,half,c,p=1.8):
        d.polygon([(cx+(i/30*2-1)*half,230-(230-top)*(1-abs(i/30*2-1)**p)) for i in range(31)],fill=A(c))
    for cx,top,hf in ((70,104,110),(200,140,100),(380,124,90),(860,150,120)): peak(cx,top,hf,(96,140,170))
    peak(300,96,80,(80,122,156),1.3)
    d.line([300,96,300,82],fill=(230,236,240,255),width=2); d.line([293,86,307,86],fill=(230,236,240,255),width=2)   # Cristo
    peak(712,112,46,(76,112,148),3); peak(660,164,70,(88,128,160))                                  # Pão de Açúcar
    d.rectangle([0,196,w,H+80],fill=(36,140,196,255))
    r=random.Random(8)
    for _ in range(900):
        x=r.randrange(w); y=r.randrange(198,H+78); d.line([x,y,x+r.randint(2,9),y],fill=(110,196,232,255))
    return im
def mid():
    w=W+int(END*0.4)+40; hh=H+int(DROP*0.4)+60; im=Image.new("RGBA",(w,hh),(0,0,0,0)); d=ImageDraw.Draw(im); r=random.Random(21)
    x=-20
    while x<1150:
        bw=r.randint(22,40); base=int(150+60*min(1,max(0,(x-500)/500))+r.randint(-26,26)+max(0,x-900)*0.3)
        if base<hh: 
            c=tuple(int(a*0.65+b*0.35) for a,b in zip(r.choice(PAINT),(150,190,230)))
            d.rectangle([x,base,x+bw,hh],fill=A(c),outline=(90,110,150,255))
            for wx in range(x+5,x+bw-6,11): d.rectangle([wx,base+7,wx+4,base+12],fill=(80,104,150,255))
        x+=bw-r.randint(0,6)
    # areia distante e banhistas
    sx=1250; yb=int(150+DROP*0.4)+30
    for x in range(sx,w):
        top=yb+int(3*math.sin(x/23))+max(0,(1400-x)//4)
        d.line([x,top,x,hh],fill=(240,214,160,255)); d.line([x,top-3,x,top-1],fill=(250,252,255,255))
    for x in range(1400,w,58):
        c=r.choice(PAINT+[(230,50,50),(250,190,30)]); y=yb+r.randint(14,24)
        d.line([x,y,x+2,y+20],fill=(120,100,90,255),width=2); d.pieslice([x-15,y-9,x+15,y+13],180,360,fill=A(c)); d.pieslice([x-5,y-9,x+5,y+13],180,360,fill=(255,255,250,255))
        px=x+r.randint(18,44); d.rectangle([px,y+4,px+3,y+10],fill=A(r.choice([S1,S2,S3]))); d.rectangle([px,y+10,px+3,y+13],fill=A(r.choice(PAINT))); d.rectangle([px,y+1,px+3,y+4],fill=A(S2))
    return im

SKY,FAR,MID,WORLD=sky(),far(),mid(),world()
ball0=Image.new("RGBA",(12,12),(0,0,0,0)); bd=ImageDraw.Draw(ball0); bd.ellipse([1,1,10,10],fill=(250,250,246,255),outline=INK); bd.rectangle([5,4,6,6],fill=INK); bd.point((3,7),fill=INK); bd.point((8,8),fill=INK); bd.point((8,3),fill=INK)
def put(img,spr,sx,feet,flip=False,shadow=True):
    if sx<-60 or sx>W+60: return
    if flip: spr=spr.transpose(Image.FLIP_LEFT_RIGHT)
    if shadow:
        s=Image.new("RGBA",(40,8),(0,0,0,0)); ImageDraw.Draw(s).ellipse([4,0,36,7],fill=(10,10,40,90)); img.alpha_composite(s,(int(sx)-20,int(feet)-4))
    img.alpha_composite(spr,(int(sx)-(CW-46 if flip else 46),int(feet)-FEET))
SPEED=132.0; CYC=0.6; X0=130; XE=5150; KT=0.45
# instantes de chute: a cada adversário, o herói para e chuta
ev=[]; t=0; x=X0
for fx,L in FOES:
    stop=fx-120; t+=(stop-x)/SPEED; ev.append((t,stop,fx,L)); t+=KT+0.35; x=stop
RUN=t+(XE-x)/SPEED
def hero_state(t):
    x=X0; last=0
    for t0,stop,fx,L in ev:
        if t<t0: return x+SPEED*(t-last),None
        if t<t0+KT+0.35: return stop,(t-t0)
        x=stop; last=t0+KT+0.35
    return x+SPEED*(t-last),None
NAMES=[(0,"A QUADRA"),(1000,"DESCENDO O MORRO"),(2330,"ESCADARIA SELARÓN"),(3560,"COPACABANA")]
def frame(t):
    hx,k=hero_state(t); cam=max(0,min(END,hx-150)); camy=gy(cam+150)-BASE
    img=SKY.copy()
    for layer,f in ((FAR,0.1),(MID,0.4),(WORLD,1.0)):
        ox,oy=int(cam*f),int(camy*f); img.alpha_composite(layer.crop((ox,oy,ox+W,oy+H)))
    Y=lambda wx: gy(wx)-camy+10 if wx<2330 else gy(2600)-camy+10
    for i,(bx,L,dr) in enumerate(BEACH):
        wx=bx+dr*(t-20)*14; put(img,body(L,walk_pose(int((t/1.1+i*.2)*8)/8)),wx-cam,Y(wx)-22,dr<0)
    ball=None
    for i,(t0,stop,fx,L) in enumerate(ev):
        hit=t0+KT*0.75+0.16
        if t<hit:
            wx=fx+max(0,min(60,(t0-t)*25)); moving=t<t0 and (t0-t)<2.4
            put(img,body(L,walk_pose(int(t*1.6*8)/8) if moving else idle_pose(int((t*1.3+i*.3)*6)/6)),wx-cam,Y(wx),True)
        elif t<hit+0.9:
            u=t-hit; spr=body(L,fall_pose(u),"dor").rotate(min(1,u/0.35)*80,center=(46,66),resample=Image.NEAREST)
            off=min(u,0.45)*130; jump=math.sin(min(1,u/0.45)*math.pi)*30; drop=min(1,u/0.45)*16
            if u<0.6 or int(u*14)%2: put(img,spr,fx+off-cam,Y(fx+off)-jump+drop,True,False)
            if u<0.4:
                d=ImageDraw.Draw(img)
                for n in range(5):
                    a=n*1.256+u*7; px=fx-cam+off+math.cos(a)*(10+u*50); py=Y(fx)-52+math.sin(a)*(8+u*36)
                    d.line([px-3,py,px+3,py],fill=(255,240,90,255)); d.line([px,py-3,px,py+3],fill=(255,240,90,255))
                text(d,(fx-cam+30,Y(fx)-108),["TOMA!","OLHA O GOL!","EITA!"][i%3],14,(255,224,50,255),sw=2)
    hy=Y(hx)
    if k is None:
        p=int((t/CYC)%1*10)/10; put(img,body(HERO,run_pose(p)),hx-cam,hy)
        st=(t/CYC*2)%1; bwx=hx+22+11*math.sin(st*math.pi); ball=(bwx,Y(bwx)-6-abs(math.sin(st*math.pi))*5)
    else:
        u=min(1,int(k/KT*6)/5); put(img,body(HERO,kick_pose(u) if k<KT+0.1 else idle_pose(k),"esforco" if k<KT else "normal"),hx-cam,hy)
        t0k=KT*0.7; fx=hx+120
        if k<t0k: ball=(hx+24,hy-6)
        elif k<t0k+0.19: v=(k-t0k)/0.19; ball=(hx+24+(fx-hx-28)*v,hy-6-32*v)
        else:
            v=min(1,(k-t0k-0.19)/(KT+0.35-t0k-0.19)); ball=(fx-4+(hx+26-fx+4)*v,hy-38+32*v-math.sin(v*math.pi)*34)
    d=ImageDraw.Draw(img)
    if k is not None and k>KT*0.7:
        for n in range(1,4): d.ellipse([ball[0]-cam-3+n*(7 if k<KT*0.7+0.19 else -6)*-1,ball[1]-camy*0-3,ball[0]-cam+3-n*(7 if k<KT*0.7+0.19 else -6),ball[1]+3],fill=(255,255,255,255) if n<2 else (200,230,255,255))
    spin=ball0.rotate(-int(t*16)%4*90)
    img.alpha_composite(spin,(int(ball[0]-cam)-6,int(ball[1])-6))
    # HUD
    d.rectangle([6,6,92,22],fill=(16,22,48,255),outline=(255,255,255,255))
    for h in range(3): 
        x=12+h*11; d.polygon([(x,12),(x+2,10),(x+4,12),(x+6,10),(x+8,12),(x+4,17)],fill=(240,50,80,255))
    text(d,(70,14),"%05d"%(sum(1 for e in ev if t>e[0]+KT)*500),9,(255,255,255,255),sw=0)
    d.rectangle([436,6,473,18],fill=(16,22,48,255)); d.polygon([(444,8),(450,12),(444,16),(438,12)],fill=(250,208,40,255)); text(d,(462,12),"TVP",8,(255,255,255,255),sw=0)
    cur=[n for n in NAMES if hx>=n[0]-60][-1]
    tin=t
    # hora em que o trecho começou
    lo,hi=0.0,t
    for _ in range(14):
        m=(lo+hi)/2
        if hero_state(m)[0]>=cur[0]-60: hi=m
        else: lo=m
    s=t-hi
    if s<1.8:
        off=int(max(0,0.2-s)*900); d.rectangle([-off,32,150-off,48],fill=(0,130,70,255)); d.rectangle([-off,47,150-off,49],fill=(250,208,40,255)); text(d,(8-off,40),cur[1],10,(255,255,255,255),anchor="lm",sw=0)
    return img.convert("RGB")

MARA=Image.open('maracana-dia.jpg').convert("RGB").resize((W,H),Image.BOX).quantize(40,dither=Image.Dither.NONE).convert("RGB")
def big(im,s=3): return im.resize((W*s,H*s),Image.NEAREST)
if sys.argv[1]=="stills":
    ts=[ev[0][0]-0.6, ev[1][0]+0.75, ev[3][0]+0.1, ev[4][0]+0.2, ev[5][0]+0.2, ev[7][0]+0.2]
    sheet=Image.new("RGB",(W*2*2,H*2*3))
    for i,tt in enumerate(ts): sheet.paste(big(frame(tt),2),((i%2)*W*2,(i//2)*H*2))
    sheet.save("stills.png"); print(RUN,[round(a,2) for a in ts])
else:
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W*3}x{H*3}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-tune","animation","-pix_fmt","yuv420p","-crf","20","-movflags","+faststart",sys.argv[2] if len(sys.argv)>2 else "brasil-pixel.mp4"],stdin=subprocess.PIPE)
    for i in range(int(RUN*FPS)): last=frame(i/FPS); p.stdin.write(big(last).tobytes())
    for i in range(int(3*FPS)):
        t=i/FPS
        if t<0.4: im=Image.blend(last,Image.new("RGB",(W,H),(255,255,255)),t/0.4)
        else:
            m=MARA.copy(); d=ImageDraw.Draw(m); text(d,(W//2,96),"MARACANÃ",34,(255,224,50),stroke=(16,40,90),sw=3)
            im=Image.blend(Image.new("RGB",(W,H),(255,255,255)),m,min(1,(t-0.4)/0.5))
        p.stdin.write(big(im).tobytes())
    p.stdin.close(); p.wait(); print("ok",RUN)
