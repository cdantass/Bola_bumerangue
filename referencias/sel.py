import math, subprocess, sys
from PIL import Image, ImageDraw
src=open('px.py',encoding='utf-8').read().split('# ================= cenário')[0]
exec(src)
CYC=0.6; WH_=(255,255,255,255); MOUTH=(110,24,36,255); PINK=(240,104,128,255)
def cara(who,face="normal"):
    im=Image.new("RGBA",(44,46),(0,0,0,0)); d=ImageDraw.Draw(im)
    skin={"neyrio":(204,142,100),"penaldo":(212,146,98),"vini":(122,76,54),"rolandi":(246,200,170)}[who]
    s=A(skin); dk=A(sh(skin,0.72)); lt=A(sh(skin,1.14))
    def eyes(x1,x2,y,w,h,px=2):
        for x,ww in ((x1,w),(x2,w-1)):
            d.ellipse([x,y,x+ww,y+h],fill=WH_,outline=INK); d.rectangle([x+ww-px-1,y+h//2-1,x+ww-2,y+h//2+1],fill=INK); d.point((x+ww-px-1,y+h//2-1),fill=WH_)
    def ear(x,y,w=7,h=9): d.ellipse([x,y,x+w,y+h],fill=s,outline=dk); d.arc([x+2,y+2,x+w-2,y+h-2],60,300,fill=dk)
    def nose(x,y,w,h): d.ellipse([x,y,x+w,y+h],fill=s); d.arc([x,y,x+w,y+h],290,130,fill=dk); d.point((x+w-3,y+2),fill=lt); d.point((x+3,y+h-1),fill=INK)
    if who=="neyrio":
        hair=A((46,30,24)); gold=A((255,226,110)); gd=A((218,170,60))
        d.ellipse([10,11,33,37],fill=s); d.polygon([(14,32),(31,32),(27,40),(19,40)],fill=s)
        d.chord([9,8,34,27],170,355,fill=hair)
        d.polygon([(11,14),(12,7),(17,9),(18,2),(23,6),(29,0),(30,5),(38,4),(34,11),(36,15),(28,12),(18,13)],fill=gold)   # topete descolorido
        for l in ((18,5,22,11),(28,3,27,10),(34,7,30,11)): d.line(l,fill=gd)
        d.rectangle([10,14,34,16],fill=WH_)                                   # faixa
        ear(6,21); d.point((9,29),fill=A((200,240,255))); d.rectangle([8,30,10,31],fill=A((200,240,255)))
        eyes(19,29,18,8,8)
        d.line([18,18,26,17],fill=hair,width=2); d.line([30,16,36,19],fill=hair,width=2)
        nose(31,23,8,7)
        d.chord([19,26,35,38],0,180,fill=MOUTH); d.rectangle([21,32,33,33],fill=WH_)
        if face!="dor": d.ellipse([26,33,34,42],fill=PINK,outline=A((170,50,80))); d.line([30,34,30,39],fill=A((190,60,90)))
        for p in ((21,39),(23,40),(20,37),(19,31),(18,29),(25,30),(29,30)): d.point(p,fill=hair)
    elif who=="penaldo":
        hair=A((36,24,22)); shine=A((130,110,120))
        d.ellipse([11,10,33,34],fill=s); d.polygon([(12,24),(35,25),(36,37),(29,42),(19,40)],fill=s)   # queixo quadrado
        d.line([25,39,29,41],fill=dk)
        d.chord([9,5,35,26],165,350,fill=hair)
        d.polygon([(12,13),(17,4),(28,1),(38,4),(39,10),(34,9),(36,14),(30,12),(18,13)],fill=hair)   # topete de gel
        d.line([18,7,27,3],fill=shine,width=2); d.line([31,4,36,7],fill=shine)
        d.rectangle([10,15,13,24],fill=hair); ear(7,21)
        eyes(19,29,19,7,6)
        d.line([18,19,26,17],fill=hair,width=2); d.line([29,14,37,15],fill=hair,width=2)          # sobrancelha levantada
        nose(32,23,7,7)
        d.polygon([(19,30),(36,28),(34,36),(27,38),(21,35)],fill=WH_,outline=INK)                  # sorrisão de propaganda
        d.line([21,33,35,32],fill=A((170,180,200)))
        for x in (24,28,32): d.line([x,30,x,36],fill=A((170,180,200)))
        if face=="normal":
            d.line([39,29,39,37],fill=WH_); d.line([35,33,43,33],fill=WH_); d.rectangle([38,32,40,34],fill=A((255,250,160)))
    elif who=="vini":
        hair=A((28,20,22))
        d.ellipse([10,9,34,36],fill=s); d.polygon([(14,30),(33,30),(29,39),(19,39)],fill=s)
        d.chord([9,5,35,27],170,352,fill=hair)
        for x,y in ((13,9),(18,6),(23,5),(28,6),(32,9),(11,13),(16,8),(26,8),(34,13)): d.ellipse([x-3,y-3,x+3,y+3],fill=hair); d.point((x,y-1),fill=A((100,80,90)))
        d.line([22,12,27,8],fill=s)                                                                   # risco no cabelo
        d.rectangle([10,16,13,23],fill=hair); ear(5,19,8,11)
        eyes(18,29,16,9,9,3)
        d.line([17,13,26,14],fill=hair,width=2); d.line([30,13,37,12],fill=hair,width=2)
        nose(31,23,9,8)
        d.chord([15,22,39,40],5,172,fill=MOUTH); d.rectangle([17,31,37,34],fill=WH_); d.line([27,31,27,34],fill=A((180,180,200))); d.line([22,31,22,34],fill=A((180,180,200))); d.line([32,31,32,34],fill=A((180,180,200)))
        d.chord([21,34,33,39],0,180,fill=PINK)
        for p in ((19,37),(22,39),(26,40),(30,39)): d.point(p,fill=hair)
    else:  # rolandi
        hair=A((250,216,110)); hd_=A((206,160,60))
        d.polygon([(12,11),(5,18),(3,32),(8,36),(12,28),(17,30),(14,16)],fill=hair)                  # cabelão
        d.ellipse([0,6,13,19],fill=hair); d.arc([2,8,11,17],30,260,fill=hd_); d.line([10,12,13,16],fill=INK,width=2)   # coque
        d.ellipse([11,9,33,34],fill=s); d.polygon([(12,25),(36,25),(37,37),(30,43),(17,40)],fill=s)    # mandíbula
        d.chord([10,5,35,24],170,352,fill=hair)
        d.line([15,10,24,7],fill=hd_); d.line([20,13,31,9],fill=hd_); d.line([8,22,7,32],fill=hd_)
        ear(9,20)
        eyes(20,29,19,6,5,1)
        d.line([19,18,26,19],fill=hd_,width=2); d.line([29,19,35,17],fill=hd_,width=2)
        d.ellipse([18,27,22,30],fill=A((244,150,140)))
        nose(31,22,8,9)
        d.rectangle([21,33,34,37],fill=WH_,outline=INK); d.line([21,35,34,35],fill=INK)
        for x in (25,29): d.line([x,33,x,37],fill=INK)
        d.line([28,41,30,42],fill=dk)
    if face=="dor":
        for x in (20,30):
            d.ellipse([x-2,17,x+8,27],fill=s)
            d.line([x,19,x+6,25],fill=INK,width=2); d.line([x+6,19,x,25],fill=INK,width=2)
        d.ellipse([24,30,33,39],fill=MOUTH,outline=INK); d.rectangle([26,36,31,38],fill=PINK)
    if face=="esforco": d.polygon([(40,8),(43,14),(40,16),(38,13)],fill=A((150,220,255)))
    return outline(im)

_h=head
def head(L,face):
    if "who" in L: return cara(L["who"],face).crop((0,0,44,46))
    return _h(L,face)
def corpo(L,pose,face="normal"):   # corpo() normal + cabeça grande dos jogadores escolhíveis
    big=Image.new("RGBA",(CW+24,CH+20),(0,0,0,0))
    global _h
    blank=Image.new("RGBA",(32,34),(0,0,0,0))
    g=globals(); old=g["head"]; g["head"]=lambda L_,f:blank
    b=body(L,pose,face); g["head"]=old
    hip=60; low=[]
    for hipa,bend in pose["legs"]: low.append(V(hipa,15)[1]+V(hipa-bend,15)[1])
    hy=60+(FEET-4-(60+max(low)))-pose["air"]; chest=add((46,hy),V(180-pose["lean"],19)); ht=add(chest,V(180-pose["lean"],3))
    big.alpha_composite(b,(12,20))
    # braço da frente fica por cima do queixo
    a,el=pose["arms"][0]; sho=add(chest,(1,3)); e=add(sho,V(a,11)); ha=add(e,V(a+el,10))
    big.alpha_composite(cara(L["who"],face),(int(ht[0])+12-21,int(ht[1])+20-36))
    m=Image.new("L",b.size,0); ImageDraw.Draw(m).line([sho,e,ha],fill=255,width=9,joint="curve"); ImageDraw.Draw(m).ellipse([ha[0]-5,ha[1]-5,ha[0]+5,ha[1]+5],fill=255)
    front=Image.new("RGBA",b.size,(0,0,0,0)); front.paste(b,(0,0),m); big.alpha_composite(front,(12,20))
    return big

J=[("neyrio","NEYRIO",look(skin=(204,142,100),shirt=(250,208,40),short=(34,82,190),num="10",foot="tenis",fcor=(30,200,170)),(4,3,5)),
   ("penaldo","CRISTIANO PENALDO",look(skin=(212,146,98),shirt=(196,32,48),short=(20,110,70),num="7",foot="tenis",fcor=(240,240,240)),(3,5,2)),
   ("vini","VINICIUS VÉIO",look(skin=(122,76,54),shirt=(238,238,244),short=(238,238,244),num="7",foot="tenis",fcor=(230,60,150)),(5,3,3)),
   ("rolandi","ROLANDI",look(skin=(246,200,170),shirt=(110,190,236),short=(240,240,244),num="9",foot="tenis",fcor=(40,40,60)),(3,4,5))]
for w,_,L,_s in J: L["who"]=w

def tela(t,sel):
    im=Image.new("RGBA",(W,H),(18,40,110,255)); d=ImageDraw.Draw(im)
    for x in range(-H,W,24): d.polygon([(x+int(t*20)%24,0),(x+12+int(t*20)%24,0),(x+12+H+int(t*20)%24,H),(x+H+int(t*20)%24,H)],fill=(22,50,132,255))
    text(d,(W//2,18),"ESCOLHA O CRAQUE",18,(255,224,50,255),sw=2)
    for i,(w,name,L,st) in enumerate(J):
        x=8+i*118; on=i==sel
        d.rectangle([x,34,x+110,262],fill=(40,150,110,255) if on else (30,34,70,255),outline=(255,224,50,255) if on else (130,140,180,255),width=3 if on else 1)
        face="normal"
        big=cara(w,face).resize((88,92),Image.NEAREST); im.alpha_composite(big,(x+11,33+(int(t*4)%2 if on else 0)))
        d.rectangle([x+4,124,x+106,137],fill=INK)
        d.fontmode="1"; d.text((x+55,131),name,font=ImageFont.truetype(FB.replace("Sans-Bold","SansMono-Bold"),9 if len(name)>12 else 11),fill=(255,255,255,255),anchor="mm")
        if on: spr=corpo(L,run_pose(int((t/CYC)%1*10)/10))
        else: spr=corpo(L,idle_pose(int((t*1.2+i*.25)%1*6)/6))
        d.ellipse([x+35,232,x+77,239],fill=(8,10,40,255))
        im.alpha_composite(spr,(x+55-58,236-FEET-20))
        if on:
            sb=abs(math.sin(t/CYC*2*math.pi))*6; im.alpha_composite(ball_,(x+74,int(226-sb)))
        for k,(lab,v) in enumerate(zip(("CHUTE","DRIBLE","FORÇA"),st)):
            y=241+k*7
            text(d,(x+8,y),lab,8,(255,255,255,255),anchor="lm",sw=0) if False else None
            for n in range(5): d.rectangle([x+44+n*12,y-2,x+53+n*12,y+2],fill=(255,224,50,255) if n<v else (70,74,110,255))
            d.fontmode="1"; d.text((x+8,y),lab,font=ImageFont.truetype(FB,7),fill=(255,255,255,255),anchor="lm")
    return im.convert("RGB")
ball_=Image.new("RGBA",(12,12),(0,0,0,0)); bd=ImageDraw.Draw(ball_); bd.ellipse([1,1,10,10],fill=(250,250,246,255),outline=INK); bd.rectangle([5,4,6,6],fill=INK)
up=lambda im,s=3: im.resize((im.width*s,im.height*s),Image.NEAREST)
up(tela(0.2,0)).save("escolha-jogador.png")
# folha de expressões
sheet=Image.new("RGBA",(4*52,3*54),(30,34,70,255))
for i,(w,_,_l,_s) in enumerate(J):
    for k,f in enumerate(("normal","esforco","dor")): sheet.alpha_composite(cara(w,f),(i*52+4,k*54+4))
up(sheet,5).save("caras.png")
if sys.argv[1:]==["video"]:
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1440x810","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-tune","animation","-pix_fmt","yuv420p","-crf","20","escolha-jogador.mp4"],stdin=subprocess.PIPE)
    for i in range(300): p.stdin.write(up(tela(i/30,min(3,i//75))).tobytes())
    p.stdin.close(); p.wait()
