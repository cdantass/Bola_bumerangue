"""Prévia em PIXEL ART 640x360 (não faz parte do jogo). Uso: python gerar.py [arte] [quadros] [video]"""
import math, os, random, shutil, subprocess, sys
AQ=os.path.dirname(os.path.abspath(__file__)); RZ=os.path.dirname(os.path.dirname(AQ))
sys.path[:0]=[os.path.join(RZ,"referencias"),os.path.join(RZ,"tools")]
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import hd
from hd import rect,el,path,lin,txt,tom,grad,gy,WW,WH_,INK
W,H,S=640,360,2/3; CAM=os.path.join(AQ,"camadas"); hd.CAM=os.path.join(CAM,"bruto")
CRAQ=("neyrio","penaldo","vini","rolandi")

# ============================================================ murais (retrato em planos de cor, como stencil)
def retrato(q):
    c={"gaucho":"#9a6242","fenomeno":"#b9805a","neyrio":"#c98f66"}[q]; s1,s2,s3,l1=tom(c,.8),tom(c,.6),tom(c,.42),tom(c,1.25); K="#1a1420"; o=""
    larg={"gaucho":50,"fenomeno":55,"neyrio":50}[q]
    # ombros e pescoço
    o+=path("M-92 150 C-88 112 -60 100 -26 92 H26 C60 100 88 112 92 150Z","#ffd21f",f'stroke="{K}" stroke-width="4"')+path("M30 94 C62 102 88 112 92 150 H50Z","#d9a512")+path("M-28 91 Q0 122 28 91 L22 60 H-22Z",s1)+path("M-22 66 Q0 92 22 66 V84 Q0 100 -22 84Z",s2)+path("M-29 91 Q0 124 29 91","none",'stroke="#0b8a4a" stroke-width="7"')
    if q=="gaucho":   # cabelo comprido, ondas
        o+=path("M-44 -62 C-78 -40 -66 0 -76 34 C-84 62 -70 92 -58 104 C-44 100 -40 84 -42 60 L42 60 C40 84 44 100 58 104 C70 92 84 62 76 34 C66 0 78 -40 44 -62Z",K)
        for l in(-1,1):
            for k,x in enumerate((48,57,66)): o+=path(f"M{l*x} -40 q{l*9} 18 0 36 t0 36 t{-l*2} {34-k*5}","none",f'stroke="{("#5a3a30","#3c2723","#4c312a")[k]}" stroke-width="3.5"')
    for l in(-1,1): o+=el(l*(larg+3),4,9,17,s1 if l<0 else s2,f'stroke="{K}" stroke-width="3"')+path(f"M{l*(larg+4)} -5 q{l*4} 8 {-l*1} 16","none",f'stroke="{s3}" stroke-width="2.5"')
    q1={"gaucho":20,"fenomeno":28,"neyrio":21}[q]; ch=82 if q!="fenomeno" else 78
    F=f"M{-larg} -22 C{-larg-1} 14 {-larg+4} 44 {-q1-6} 66 Q{-q1+4} {ch} 0 {ch} Q{q1-4} {ch} {q1+6} 66 C{larg-4} 44 {larg+1} 14 {larg} -22 C{larg-2} -74 {larg-26} -88 0 -88 C{-larg+26} -88 {-larg+2} -74 {-larg} -22Z"
    o+=path(F,c,f'stroke="{K}" stroke-width="4"')+f'<clipPath id="k{q}"><path d="{F}"/></clipPath><g clip-path="url(#k{q})">'
    o+=path("M26 -90 C40 -50 30 -26 44 -8 C30 14 44 34 24 60 L10 90 H80 V-90Z",s1)+path("M44 -60 C48 -20 50 10 40 40 L26 80 H80 V-60Z",s2)       # lado na sombra
    o+=path("M-46 14 C-34 26 -34 44 -22 62 L-34 74 L-60 40Z",s1)+el(-22,-12,18,11,s1)+el(22,-12,18,11,s2 if q!="fenomeno" else s1)       # maçãs e órbitas
    o+=path("M-34 14 Q-24 6 -13 16 Q-20 26 -32 24Z",l1)+path("M-30 -62 Q-8 -76 14 -64 Q0 -48 -24 -46Z",l1)+path("M-4 -14 L2 -14 L4 16 L-4 18Z",l1)
    # nariz
    a=17 if q!="neyrio" else 14
    o+=path(f"M6 -14 L{a-2} 16 Q{a+2} 24 {a-4} 27 Q4 30 2 24Z",s1)+path(f"M{-a+1} 22 Q{-a-1} 13 {-a+6} 13 M{a-1} 22 Q{a+1} 13 {a-6} 13","none",f'stroke="{s3}" stroke-width="2.4"')+el(-6.5,25,4,2.4,K)+el(6.5,25,4,2.4,K)+path("M-3 21 Q0 17 4 21","none",f'stroke="{l1}" stroke-width="2.5"')
    # barba
    if q=="gaucho": o+=path("M-7 69 H7 L4 82 H-4Z",K)+path("M-27 33 Q-14 28 -3 31 M27 33 Q14 28 3 31","none",f'stroke="{s3}" stroke-width="2.4"')
    o+="</g>"
    # olhos sorrindo
    for l in(-1,1):
        x=l*22
        if q=="neyrio" and l==1: o+=path("M10 -9 Q22 -17 35 -9","none",f'stroke="{K}" stroke-width="4.5"')+path("M12 -3 Q23 -8 34 -3 M36 -12 l8 -4 M37 -7 l8 1","none",f'stroke="{s3}" stroke-width="2.2"')
        else:
            o+=path(f"M{x-12} -9 Q{x} -20 {x+12} -9 Q{x} -1 {x-12} -9Z","#f7f1e8")+el(x+1,-10,5,5.2,"#3a2012")+el(x+1,-10,2.4,2.6,"#000")+el(x+3,-12,1.5,1.5,"#fff")+path(f"M{x-13} -8 Q{x} -22 {x+13} -9","none",f'stroke="{K}" stroke-width="3.8"')+path(f"M{x-10} -1 Q{x} 3 {x+10} -2","none",f'stroke="{s3}" stroke-width="2"')
        o+=path(f"M{x-15*l*-1} -26 Q{x} -36 {x-13*l} -25 Q{x} -30 {x-15*l*-1} -26Z",K,f'stroke="{K}" stroke-width="2.5"')
    # bocas
    if q=="gaucho":
        o+=path("M-31 38 Q0 47 31 38 Q24 69 0 70 Q-24 69 -31 38Z","#5c1420",f'stroke="{s3}" stroke-width="4.5"')+path("M-27 41 Q0 49 27 41 L23 53 Q0 65 -23 53Z","#fffaf0")+"".join(path(f"M{x} 44 V{60-abs(x)*.3:.0f}","none",'stroke="#c8b9a8" stroke-width="1.8"') for x in(-17,-9,0,9,17))+path("M-37 30 Q-43 44 -35 56 M37 30 Q43 44 35 56","none",f'stroke="{s2}" stroke-width="3.5"')
    elif q=="fenomeno":
        o+=path("M-27 42 Q0 49 27 42 Q20 66 0 67 Q-20 66 -27 42Z","#5c1420",f'stroke="{s3}" stroke-width="4"')+path("M-22 45 Q-10 49 -3 48 V59 Q-14 58 -20 52Z M22 45 Q10 49 3 48 V59 Q14 58 20 52Z","#fffaf0")+path("M-36 32 Q-41 46 -33 56 M36 32 Q41 46 33 56","none",f'stroke="{s2}" stroke-width="3.5"')
    else: o+=path("M-23 45 Q4 50 28 37 Q25 60 4 63 Q-14 62 -23 45Z","#5c1420",f'stroke="{s3}" stroke-width="3.5"')+path("M-19 47 Q4 53 25 41 Q22 55 4 57 Q-11 57 -19 47Z","#fffaf0")+path("M31 30 Q38 38 32 48 M-27 40 Q-30 46 -26 51","none",f'stroke="{s2}" stroke-width="3.2"')
    # cabelo
    r=random.Random(3)
    if q=="gaucho": o+=path("M-51 -34 C-54 -84 -30 -98 0 -98 C30 -98 54 -84 51 -34 Q40 -62 0 -64 Q-40 -62 -51 -34Z",K)+path("M-52 -46 Q0 -78 52 -46 L51 -31 Q0 -62 -51 -31Z","#f4f0e6",f'stroke="{K}" stroke-width="2.5"')+path("M-30 -84 Q-10 -94 10 -90 M-36 -72 Q-20 -84 0 -84","none",'stroke="#5a3a30" stroke-width="3"')
    elif q=="fenomeno":   # 2002: máquina zero e só a meia-lua na frente
        o+=path("M-56 -26 C-57 -78 -30 -91 0 -91 C30 -91 57 -78 56 -26 Q50 -50 36 -56 L-36 -56 Q-50 -50 -56 -26Z",s3,'opacity=".38"')
        for _ in range(150):
            x=r.uniform(-50,50); y=r.uniform(-86,-50)
            if (x/53)**2+((y+38)/50)**2<1: o+=el(x,y,1.1,1.1,s3,'opacity=".7"')
        o+=path("M-33 -47 C-35 -66 -22 -80 0 -80 C22 -80 35 -66 33 -47 Q18 -41 0 -41 Q-18 -41 -33 -47Z",K,f'stroke="{K}" stroke-width="2.5" stroke-linejoin="round"')
        o+=path("M-22 -70 Q0 -80 20 -70","none",'stroke="#4b322c" stroke-width="3"')
    else:                 # moicano do começo da carreira
        o+=path("M-51 -20 C-54 -76 -30 -91 0 -91 C30 -91 54 -76 51 -20 L46 -44 Q34 -60 20 -62 L-20 -62 Q-34 -60 -46 -44Z",s3,'opacity=".62"')
        o+=path("M-25 -50 C-33 -72 -34 -90 -30 -112 L-20 -101 L-17 -127 L-7 -111 L1 -136 L9 -112 L20 -128 L21 -103 L32 -111 C35 -90 33 -72 25 -50 L17 -58 L9 -49 L1 -59 L-8 -49 L-16 -58Z",K,f'stroke="{K}" stroke-width="4" stroke-linejoin="round"')
        for x0,x1,y1 in((-21,-28,-105),(-12,-16,-119),(0,1,-129),(12,18,-120),(21,29,-105)):   # mechas: castanho embaixo, pontas queimadas de sol
            o+=path(f"M{x0-3} -64 Q{x0-5} -88 {x1} {y1} Q{x0+5} -88 {x0+3} -64Z","#5b3420")+path(f"M{(x0+x1)/2-3.5:.1f} {y1+20} L{x1} {y1} L{(x0+x1)/2+3.5:.1f} {y1+20}Z","#d9a04a")
        for l in(-1,1): o+=el(l*(larg+5),18,4.2,4.2,"#eafcff",f'stroke="{K}" stroke-width="1.8"')
    if q=="neyrio":   # mãos abertas com o polegar na têmpora
        for l in(-1,1):
            g=f'<g transform="scale({l} 1)">'; g+=path("M58 118 L112 104 L104 26 L84 28 L86 82 L40 96Z",c if l<0 else s1,f'stroke="{K}" stroke-width="4"')+path("M40 96 L92 78 L116 106 L62 132Z","#ffd21f" if l<0 else "#d9a512",f'stroke="{K}" stroke-width="4"')+path("M88 74 L116 104","none",'stroke="#0b8a4a" stroke-width="6"')
            g+=path("M83 34 h22 v16 h-21Z","#7dea6e" if l<0 else "#f5f5f5",f'stroke="{K}" stroke-width="3"')+path("M92 58 l8 6 M90 68 l10 4","none",f'stroke="{s3}" stroke-width="3"')
            for (x1,y1,x2,y2) in((86,4,76,-34),(93,0,91,-44),(101,2,107,-40),(107,8,121,-26),(84,18,60,8)): g+=lin([(x1,y1),(x2,y2)],K,15)
            g+=el(95,14,17,20,c,f'stroke="{K}" stroke-width="4"')
            for (x1,y1,x2,y2) in((86,4,76,-34),(93,0,91,-44),(101,2,107,-40),(107,8,121,-26),(84,18,60,8)): g+=lin([(x1,y1),(x2,y2)],c if l<0 else tom(c,.9),9.5)
            o+=g+path("M84 18 q8 10 20 6","none",f'stroke="{s2}" stroke-width="3"')+"</g>"
    return o
def muro():
    r=random.Random(8); o=rect(0,207,1476,179,"#d9cdb8")
    for y in range(207,386,15):        # blocos de concreto pintados
        o+=lin([(0,y),(1476,y)],"#b9ab94",1.6)+"".join(lin([(x,y),(x,y+15)],"#c3b59e",1.4) for x in range((y//15%2)*20,1476,40))
    o+=f'<clipPath id="mu"><rect x="0" y="208" width="1476" height="178"/></clipPath><g clip-path="url(#mu)">'
    o+=path("M-20 208 H420 C380 270 460 320 400 390 H-20Z","#1466b8")+path("M400 208 C360 270 440 330 385 390 H1105 C1060 330 1130 270 1085 208Z","#0c9a58")+path("M1070 208 C1125 270 1050 330 1095 390 H1480 V208Z","#7a35b0")
    o+=path("M430 390 C520 210 640 250 745 214 C850 250 980 210 1075 390Z","#ffcf24")+'<clipPath id="ban"><path d="M430 390 C520 210 640 250 745 214 C850 250 980 210 1075 390Z"/></clipPath><g clip-path="url(#ban)">'+"".join(path(f"M745 400 L{745+math.cos(a)*560:.0f} {400-math.sin(a)*330:.0f} L{745+math.cos(a+.09)*560:.0f} {400-math.sin(a+.09)*330:.0f}Z","#ffe680",'opacity=".55"') for a in [k*.196+.05 for k in range(16)])+"</g>"
    for x,y,c,q in((70,240,"#38b6ff",60),(330,345,"#ff5fa2",70),(1150,250,"#ff8b2b",66),(1400,340,"#ffd21f",74),(470,235,"#1466b8",40),(1030,240,"#1466b8",40)):   # nuvens de spray
        for _ in range(60): a=r.uniform(0,6.28); R=abs(r.gauss(0,.5))*q; o+=el(x+math.cos(a)*R*1.5,y+math.sin(a)*R,r.uniform(1.5,6),r.uniform(1.5,6),c,f'opacity="{r.uniform(.5,1):.1f}"')
    def letreiro(x,y,t,f,c1,c2): return txt(x+5,y+5,t,f,"#14101c",'stroke="#14101c" stroke-width="13" paint-order="stroke" stroke-linejoin="round"')+txt(x,y,t,f,c1,f'stroke="{c2}" stroke-width="9" paint-order="stroke" stroke-linejoin="round"')
    o+=letreiro(205,290,"FAVELA",70,"#ffe14a","#c02a1c")+letreiro(205,346,"É CULTURA",42,"#ffffff","#14101c")+letreiro(1285,288,"DA QUEBRADA",42,"#ffffff","#c21f6b")+letreiro(1285,344,"PRO MUNDO",46,"#8cf5ff","#123a7a")
    for x,q,n in((520,"gaucho","RONALDIM"),(745,"fenomeno","RONALDÃO"),(970,"neyrio","NEYMARRA")):
        o+=el(x,292,84,96,'#e8a800','opacity=".45"')+f'<g transform="translate({x} {299 if q=="neyrio" else 283}) scale({.66 if q=="neyrio" else .73})">'+retrato(q)+'</g>'
        o+=txt(x,383,n,20,"#fff",'stroke="#14101c" stroke-width="7" paint-order="stroke"')
    for _ in range(38): x=r.choice((r.uniform(10,400),r.uniform(1100,1470))); y=r.uniform(215,340); o+=lin([(x,y),(x,y+r.uniform(10,40))],r.choice(("#ffffff","#ffcf24","#38b6ff","#ff5fa2")),2,'opacity=".6"')
    return o+"</g>"+rect(0,200,1480,9,"#efe6d4",'stroke="#8d8272" stroke-width="1.5"')+rect(0,376,1480,10,"#000",'opacity=".28"')

# ============================================================ Rio: montanhas nascendo da cidade, não da água
def morro(i,d,c1,c2,r,x0,x1,y0,y1,n):
    o=f'<clipPath id="{i}"><path d="{d}"/></clipPath>'+path(d,c1)+f'<g clip-path="url(#{i})">'
    for _ in range(n): x,y=r.uniform(x0,x1),r.uniform(y0,y1); q=r.uniform(4,11); o+=el(x,y+2,q,q*.7,tom(c2,.78),'opacity=".8"')+el(x-1,y-1,q*.8,q*.5,tom(c2,r.uniform(1,1.25)))
    return o+"</g>"
def predios(r,x0,x1,base,hmin,hmax,cores):
    o="";x=x0
    while x<x1:
        w=r.randint(13,27); h=r.uniform(hmin,hmax); c=r.choice(cores); b=base(x) if callable(base) else base; o+=rect(x,b-h,w,h+40,c)+rect(x+w*.72,b-h,w*.28,h+40,tom(c,.82))+rect(x,b-h,w,2,tom(c,1.3))
        for yy in range(int(b-h)+6,int(b)+30,7): o+="".join(rect(xx,yy,2.6,3.2,"#5f7f9d") for xx in range(int(x)+3,int(x+w)-3,6))
        x+=w+r.randint(0,3)
    return o
def longe():
    r=random.Random(6); d=hd.CDEF+grad("mar","#5cc0de","#0f78b0"); claro=("#dfe6e6","#d3dfe4","#e6dccb","#cbd8dc"); o=""
    o+=rect(-20,273,1740,400,"url(#mar)")+rect(-20,272,1740,3,"#d6f3fa")
    for x,w,h in((760,150,26),(930,90,16),(1230,190,32),(1420,80,14)): o+=path(f"M{x} 275 q{w*.18} {-h*.9} {w*.36} {-h} t{w*.3} {h*.25} q{w*.2} {h*.1} {w*.34} {h*.75}Z","#5f9a94")+path(f"M{x+w*.5} {275-h*.7} q{w*.3} 0 {w*.5} {h*.7} h{-w*.4}Z","#4a817d")
    for _ in range(420): y=277+r.random()**1.6*330; q=1+(y-277)/60; x=r.uniform(-10,1690); o+=lin([(x,y),(x+r.uniform(4,9)*q,y)],r.choice(("#a5e2f2","#2b98c6","#d8f5fb")),1.6)
    for x,y in((690,290),(880,286),(1110,300),(1330,289),(1500,298)): o+=path(f"M{x-12} {y} h27 l-6 6 h-15Z","#fff")+path(f"M{x} {y-1} v-27 l14 24Z","#fff")+path(f"M{x-2} {y-3} v-20 l-9 20Z","#ffb13b")
    o+=path("M-20 210 C40 170 90 185 150 200 C260 170 380 190 440 235 C480 255 510 268 540 276 L470 420 H-20Z","#a3c9cf")
    o+=morro("cor","M-20 262 C90 240 170 190 236 122 Q262 100 288 122 C340 185 420 235 520 278 L470 420 H-20Z","#7fb0a4","#7fb0a4",r,-20,520,105,400,420)+path("M240 134 L254 114 L262 142 L250 172Z M272 116 L292 134 L298 166 L282 178Z","#93a39c",'opacity=".7"')+f'<g opacity=".93">{hd.cristo(262,112,.42)}</g>'
    o+=morro("m3","M-20 300 C60 256 150 262 240 290 C330 268 430 280 560 330 L470 430 H-20Z","#5f9c80","#5f9c80",r,-20,560,258,420,330)
    o+=predios(r,-20,470,lambda x:352+max(0,x-330)*.05,14,46,claro)+predios(r,-20,430,lambda x:420,24,60,("#e3cdb0","#d9dfe2","#efe7d8","#d8b094"))
    o+=path("M-20 640 V420 H430 C480 380 530 345 585 332 C560 380 500 440 480 640Z","#f1ddb0")+path("M585 332 C560 380 500 440 480 640","none",'stroke="#fff" stroke-width="4" opacity=".8"')
    return d,o

# ============================================================ Maracanã
def cidade():
    r=random.Random(9); d=hd.CDEF+grad("tet","#ffffff","#ccd3da")+grad("con","#efe9dc","#b9b09f"); claro=("#efe7d8","#dfe6ea","#e8d2b8","#d8a98a","#cfd8dc","#e6b98f"); o=path("M-20 470 C160 380 300 440 460 420 C900 380 1400 430 1800 400 C2100 380 2300 420 2540 400 V600 H-20Z","#8fbcb8")
    o+=morro("c2","M-20 600 C200 540 400 420 505 318 Q560 282 618 318 C730 420 900 540 1200 600Z","#4f9466","#4f9466",r,-20,1200,290,600,1500)+path("M500 330 L530 306 L545 360 L524 410Z M590 312 L626 336 L640 390 L606 372Z","#8d9186",'opacity=".75"')+hd.cristo(560,304,1.8)
    o+=morro("c3","M900 600 C1100 440 1250 400 1420 440 C1600 380 1760 410 1900 450 C2100 390 2300 420 2540 450 V640 H900Z","#6da58c","#6da58c",r,900,2540,400,600,700)
    P="M1164 500 C1178 422 1182 310 1238 282 C1282 272 1304 328 1316 386 C1324 428 1336 464 1352 500Z"
    o+=path(P,"#98a39b")+f'<clipPath id="pao"><path d="{P}"/></clipPath><g clip-path="url(#pao)">'+path("M1276 270 C1290 340 1286 420 1300 505 H1360 V270Z","#74837c",'opacity=".7"')+"".join(path(f"M{x} {y} q{q} 50 {q-5} 120","none",'stroke="#6f7d76" stroke-width="3" opacity=".6"') for x,y,q in((1212,310,-14),(1230,290,-8),(1250,288,6),(1266,310,10)))+"".join(el(r.uniform(1160,1355),500-abs(r.gauss(0,28)),8,6,tom("#5f9c78",r.uniform(.8,1.2))) for _ in range(170))+"</g>"+rect(1220,272,28,11,"#f4f4f0",'stroke="#59606a"')
    o+=predios(r,700,2520,512,14,52,("#dfe3e0","#d5dde0","#e2d6c6"))
    for f in range(6): o+=predios(r,-20,2520,560+f*52,24,90-f*4,claro)+"".join(el(r.uniform(0,2500),566+f*52+r.uniform(-4,14),9,7,tom("#4a9358",r.uniform(.8,1.2))) for _ in range(90))
    X,Y=1950,600
    o+=el(X,Y+50,480,150,"#9a9690")+el(X,Y+46,468,140,"#5fa05f")+el(X,Y+44,420,122,"#c9c3b6")
    for _ in range(150): a=r.uniform(0,6.28); o+=el(X+math.cos(a)*448,Y+46+math.sin(a)*133,11,9,tom("#3f8a50",r.uniform(.8,1.25)))
    # anel de colunas
    o+=path(f"M{X-352} {Y-22} L{X-344} {Y+44} A344 112 0 0 0 {X+344} {Y+44} L{X+352} {Y-22}Z","#4b5563")
    for k in range(-26,27):
        a=math.pi/2+k*math.pi/56; x1,y1=X+math.cos(a)*352,Y-22+math.sin(a)*106; x2,y2=X+math.cos(a)*344,Y+44+math.sin(a)*112; o+=path(f"M{x1-7:.0f} {y1:.0f} L{x1+7:.0f} {y1:.0f} L{x2+3:.0f} {y2:.0f} L{x2-3:.0f} {y2:.0f}Z","url(#con)")
    o+=path(f"M{X-348} {Y+12} A348 109 0 0 0 {X+348} {Y+12}","none",'stroke="#e6dfd0" stroke-width="8"')
    o+=path(f"M{X-40} {Y+150} L{X-150} {Y+215} H{X-60} L{X+30} {Y+153}Z","#ddd5c5",'stroke="#8d8272" stroke-width="2"')   # rampa
    # cobertura branca em membrana com cabos e vão central
    o+=el(X,Y-22,362,108,"#9aa3ad")+el(X,Y-28,362,106,"url(#tet)")
    for k in range(60):
        a=k*math.pi/30; o+=lin([(X+math.cos(a)*200,Y-26+math.sin(a)*52),(X+math.cos(a)*360,Y-28+math.sin(a)*105)],"#a9b3bd",2)
        b=a+math.pi/60; o+=lin([(X+math.cos(b)*215,Y-26+math.sin(b)*57),(X+math.cos(b)*345,Y-28+math.sin(b)*100)],"#ffffff",3)
    o+=el(X,Y-28,285,81,"none",'stroke="#b4bdc6" stroke-width="2"')+el(X,Y-24,204,54,"#5b6673")+el(X,Y-18,192,46,"#2456a8")
    for _ in range(500): a=r.uniform(0,6.28); q=r.uniform(.8,1); o+=el(X+math.cos(a)*190*q,Y-18+math.sin(a)*45*q,2.2,2,r.choice(("#ffd21f","#fff","#2f7fe0","#ffd21f")))
    o+=el(X,Y-14,148,33,"#3fae4c")+"".join(path(f"M{X+k} {Y-44+abs(k)*.08:.0f} h18 l3 {60-abs(k)*.16:.0f} h-22Z","#55c25c") for k in range(-110,110,40))+el(X,Y-14,30,7,"none",'stroke="#fff" stroke-width="2"')+lin([(X,Y-46),(X,Y+18)],"#fff",2)
    return d,o
FONTE=dict(cor=[(226,44,48),(250,250,250),(36,84,190),(24,60,150),(226,44,48),(250,206,50),(30,140,84),(250,250,250)],faixa=(226,44,48),vao=150,telao="SALVADOR",
    bandeiras=((165,(36,84,190),"AXÉ!"),(420,(198,44,48),"MEU REI"),(690,(30,84,190),"BORA!")),placas=[("DENDÊ MOTOS",(200,96,14)),("BOLA BUMERANGUE",(20,20,50)),("FITAS DA SORTE",(20,130,84)),("TV PELADA",(24,72,200)),("ACARAJÉ DA VILA",(196,40,44))])
def estadio(w=900,tema=None):
    """Desenhado direto em pixels: cobertura em membrana, dois anéis, faixa amarela e camarotes."""
    h=360; im=Image.new("RGBA",(w,h),(0,0,0,0)); p=im.load(); r=random.Random(4); d=ImageDraw.Draw(im)
    cur=lambda x,k:((x-w/2)/(w/2))**2*k
    T=tema or {}; vao=T.get("vao",0); AM=T.get("faixa",(248,205,36))
    COR=T.get("cor") or [(248,205,36),(232,180,20),(250,250,246),(40,98,200),(28,70,158),(40,150,84),(248,205,36),(206,52,46)]; PEL=[(122,74,51),(201,141,98),(231,180,142),(82,52,40)]
    def faixa(x,y0,y1,c):
        for y in range(max(0,round(y0)),min(h,round(y1))): p[x,y]=c+(255,)
    for x in range(w):
        t0=62-cur(x,34); t1=112-cur(x,22); rad=(x-w/2)
        aberto=abs(rad)<vao                                  # ferradura: o anel de cima não fecha
        for y in range(max(0,round(t0)),0 if aberto else round(t1)):          # membrana: painéis com luz
            v=(y-t0)/(t1-t0); u=(rad/(1-.16*v))/38; f=abs((u%1)-.5)*2; k=.8+.2*(1-f)-.1*v; c=(int(250*k),int(252*k),int(255*min(1,k*1.02)))
            if f>.93: c=(112,122,134)
            elif abs(v-.36)<.02 or abs(v-.7)<.02: c=(168,178,188)
            p[x,y]=c+(255,)
        if not aberto: faixa(x,t0-3,t0,(70,78,90))
        if x%9<5 and not aberto: faixa(x,t0-3,t0,(255,250,214))           # refletores na borda
        a0=t1+5; a1=166-cur(x,13)
        if aberto:                                           # lago e coqueiros aparecem pela abertura
            m=138-6*math.sin(x/17)-4*math.sin(x/7.3); faixa(x,m,a1,(46,128,74)); faixa(x,m+9+3*math.sin(x/5),a1,(34,104,62)); faixa(x,a1-8,a1,(70,168,196))
        else: faixa(x,t1,t1+5,(66,74,88)); faixa(x,a0,a1,(36,52,96))
        faixa(x,a1,a1+5,AM); faixa(x,a1+5,a1+16,(228,230,232))
        if (x%22)<18: faixa(x,a1+7,a1+14,(58,88,120) if (x//22)%3 else (24,38,58))
        if (x%22)==4: faixa(x,a1+7,a1+12,(150,190,216))
        b0=a1+16; b1=226-cur(x,4); faixa(x,b0,b1,(36,52,96)); faixa(x,b1,232,(52,58,70))
    def gente(f0,f1,passo):
        lin_=0
        y=0.0
        while True:
            algum=False
            for x in range((lin_%2)*2,w-3,4):
                a,b=f0(x),f1(x); yy=round(a+2+y)
                if yy+4>b or (yy<170 and abs(x-w/2)<vao+4): continue
                algum=True
                corr=(x-w/2)/(1+y/170); 
                if abs((corr/74)%1-.5)>.478: d.rectangle([x,yy,x+3,yy+4],fill=(188,192,198)); continue   # escadas
                esc=.72+.28*min(1,y/18); c=r.choice(COR); q=r.choice(PEL); m=lambda c:tuple(int(v*esc) for v in c)+(255,)
                if r.random()<.05: continue
                d.rectangle([x,yy+2,x+2,yy+4],fill=m(c)); d.rectangle([x+(r.random()<.5),yy,x+1+(r.random()<.4),yy+1],fill=m(q))
                if r.random()<.09: p[x,max(0,yy)]=m(q); p[min(w-1,x+3),max(0,yy-1)]=m(q)
            if not algum: break
            y+=passo; lin_+=1
    gente(lambda x:117-cur(x,22),lambda x:166-cur(x,13),4.3); gente(lambda x:182-cur(x,13),lambda x:227-cur(x,4),4.6)
    f=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf",9); d.fontmode="1"
    for x,c,t in[(b0+q,c,t) for b0,c,t in T.get("bandeiras",((165,(20,140,76),"VAI BRASIL"),(420,(248,205,36),"É NÓIS"),(690,(30,84,190),"MARACA"))) for q in range(0,w-b0-(35 if b0==165 else 40 if b0==420 else 50),760)]:   # bandeirões
        for k in range(66): yy=196+round(math.sin(k/7)*2); d.line([x+k,yy,x+k,yy+15],fill=c+(255,))
        d.text((x+33,204),t,font=f,fill=(255,255,255) if c[0]<200 else (20,60,40),anchor="mm")
    for x in range(120,w-100,592):                                # telões pendurados
        d.line([x+8,86,x+8,112],fill=(60,66,76)); d.line([x+60,86,x+60,112],fill=(60,66,76)); d.rectangle([x,110,x+68,142],fill=(22,26,36),outline=(90,98,110)); d.rectangle([x+3,113,x+65,139],fill=(16,60,120)); d.text((x+34,121),T.get("telao","BRASIL"),font=f,fill=(255,225,74),anchor="mm"); d.text((x+34,132),"1 x 0",font=f,fill=(255,255,255),anchor="mm")
    b=230; k=0; x=0
    for t,c in (T.get("placas") or [("GUARANÁ TUPÃ",(10,130,70)),("BOLA BUMERANGUE",(20,20,50)),("PADARIA DO ZÉ",(200,30,44)),("TV PELADA",(24,72,200)),("CHINELOS DO TONHO",(214,150,10))])*(w//495+1): d.rectangle([k,b,k+98,b+13],fill=c); d.text((k+49,b+7),t,font=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf",9),fill=(255,255,255),anchor="mm"); k+=99
    for y in range(b+14,h):                          # gramado com cortes em perspectiva e textura
        v=(y-b-14)/(h-b-14)
        for x in range(w):
            u=(x-w/2)/(1+v*1.25)/52; c=(72,166,62) if math.floor(u)%2 else (54,142,50); g=r.random()
            if g<.10: c=tuple(int(q*.9) for q in c)
            elif g>.93: c=tuple(min(255,int(q*1.12)) for q in c)
            p[x,y]=c+(255,)
    BR=(238,246,232); d.line([0,b+18,w,b+18],fill=BR); d.ellipse([w/2-120,b+32,w/2+120,b+82],outline=BR,width=2); d.line([w/2,b+18,w/2,h],fill=BR,width=2); d.ellipse([w/2-4,b+55,w/2+4,b+58],fill=BR)
    X=lambda y:78-(y-b-18)*.42                       # linha de fundo, à esquerda
    d.line([X(b+18),b+18,X(h),h],fill=BR,width=2); d.line([X(262),262,205,262],fill=BR,width=2); d.line([205,262,172,340],fill=BR,width=2); d.line([X(340),340,172,340],fill=BR,width=2)
    d.line([80,b+18,80,b-6],fill=(240,240,240),width=2); d.polygon([(81,b-6),(94,b-2),(81,b+3)],fill=(248,205,36))
    if w>1000:   # linha de fundo do outro lado; o gol do goleiro é um sprite (assets/rio/gol.png)
        lado=im.crop((0,170,112,h)); base=im.crop((w-112,170,w,h)); g=Image.new("RGBA",lado.size)
        lim=estadio_linhas(lado); g.alpha_composite(base); g.paste(lado.transpose(Image.FLIP_LEFT_RIGHT),(0,0),lim.transpose(Image.FLIP_LEFT_RIGHT)); im.paste(g,(w-112,170))
        d.line([w-205,262,w-78,262],fill=BR,width=2); d.line([w-205,262,w-172,340],fill=BR,width=2); d.line([w-172,340,w-44,340],fill=BR,width=2)
    fx,nx=X(272),X(322); RD=(214,222,226)
    for k in range(9): u=k/8; x0=fx+(nx-fx)*u; y0=272+50*u; d.line([x0,y0-58-10*u,x0-26,y0-34-8*u],fill=RD); d.line([x0-26,y0-34-8*u,x0-30,y0],fill=RD)
    for k in range(7): v=k/6; d.line([fx-28-2*v,238+34*v,nx-28-2*v,280+42*v],fill=RD); d.line([fx-26*v,214+24*v,nx-26*v,254+26*v],fill=RD)
    for x0,y0,a in((fx,272,58),(nx,322,68)): d.line([x0,y0,x0,y0-a],fill=(255,255,255),width=4); d.line([x0+2,y0,x0+2,y0-a],fill=(168,178,188))
    d.line([fx,214,nx,254],fill=(255,255,255),width=4)
    return im
def estadio_linhas(im):   # máscara do gol, da linha de fundo e do escanteio (tons claros sem cor e a bandeirinha)
    m=Image.new("L",im.size,0); p=im.load(); q=m.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,_=p[x,y]
            if (min(r,g,b)>205 or (r,g,b) in((168,178,188),(214,222,226))) and (y>74 or 60<=x<=72 and y>40 or x<76 and 40<y<59 and max(r,g,b)-min(r,g,b)<16): q[x,y]=255
    return m

# ============================================================ sprites
def pixelar(nome,w,h,n):
    im=Image.open(os.path.join(hd.CAM,nome+".png")); a=im.getchannel("A").resize((w,h),Image.BOX).point(lambda v:255 if v>120 else 0)
    rgb=im.convert("RGB").resize((w,h),Image.LANCZOS)
    for x in range(0,w,500): t=rgb.crop((x,0,min(w,x+500),h)); rgb.paste(t.quantize(n,dither=Image.Dither.NONE,kmeans=2).convert("RGB"),(x,0))
    rgb.putalpha(a); rgb.save(os.path.join(CAM,nome+".png"))
def arte():
    os.makedirs(CAM,exist_ok=True); hd.mural=lambda *a,**k:""; d,o=hd.mundo(); k=4/3; estadio().save(os.path.join(CAM,"estadio.png"))
    T=[("ceu",960,540,*hd.ceu(),40),("longe",1700,640,*longe(),150),("mundo",WW,WH_,d,o+muro(),230),("cidade",2520,900,*cidade(),180),("bond",250,220,hd.BDEF,f'<g transform="translate(125 142)">{hd.bondinho(1.95)}</g>',40),("bondp",70,65,hd.BDEF,f'<g transform="translate(35 40)">{hd.bondinho(.42)}</g>',20)]
    with hd.ThreadPoolExecutor(3) as ex: list(ex.map(lambda t:hd.raster(*t[:5],k),T))
    for t in T: pixelar(t[0],round(t[1]*S),round(t[2]*S),t[5])
_c={}
def L(n):
    if n not in _c: _c[n]=Image.open(os.path.join(CAM,n+".png")).convert("RGBA")
    return _c[n]
def E_():
    if "exp" not in _c:
        import exportar_assets as e; _c["exp"]=e; velha=e.sel["cara"]
        e.sel["cara"]=lambda w,face="normal":neymarra(e.sel,face) if w=="neyrio" else velha(w,face)
    return _c["exp"]
def neymarra(q,face):
    """Rosto novo: moicano castanho de pontas claras, lateral raspada e meio sorriso confiante."""
    A,sh,ink=q["A"],q["sh"],q["INK"]; im=Image.new("RGBA",(44,46),(0,0,0,0)); d=ImageDraw.Draw(im); c=(204,142,100); s=A(c); dk=A(sh(c,.74)); lt=A(sh(c,1.14)); h=A((44,28,24)); h2=A((96,60,38)); go=A((236,186,92)); br=A((255,255,255))
    d.ellipse([10,10,34,36],fill=s); d.polygon([(13,28),(34,27),(33,35),(28,40),(21,40),(15,35)],fill=s)
    d.chord([10,9,34,29],175,350,fill=A(sh(c,.66))); d.rectangle([12,18,14,25],fill=A(sh(c,.66))); d.polygon([(20,15),(35,14),(35,20),(18,20)],fill=s)      # lateral na máquina e testa
    d.polygon([(14,14),(9,8),(14,8),(13,2),(19,6),(21,0),(25,5),(30,0),(31,5),(37,3),(35,9),(38,11),(34,15),(27,13),(20,15)],fill=h)
    for a in((17,12,15,6),(22,11,22,4),(27,11,29,4),(32,11,35,6)): d.line(a,fill=h2)
    for a in((13,3,15,5),(21,1,22,3),(30,1,29,3),(36,4,34,5),(10,8,12,9)): d.line(a,fill=go)
    d.ellipse([7,20,13,28],fill=s,outline=dk); d.arc([9,22,12,26],60,300,fill=dk); d.point((9,29),fill=br); d.point((10,29),fill=A((170,225,250)))
    for x,w in((20,7),(29,6)):
        d.ellipse([x,19,x+w,25],fill=br,outline=ink); d.rectangle([x+w-3,21,x+w-2,23],fill=ink); d.line([x,20,x+w,20],fill=ink)
    d.line([19,17,26,16],fill=h,width=2); d.line([30,15,36,16],fill=h,width=2); d.point((23,16),fill=s)
    d.ellipse([32,23,38,29],fill=s); d.arc([32,23,38,29],290,130,fill=dk); d.point((36,24),fill=lt); d.point((34,28),fill=ink)
    d.polygon([(22,32),(29,32),(36,30),(34,34),(29,36),(24,35)],fill=br,outline=ink); d.line([20,31,21,33],fill=dk); d.point((37,29),fill=dk); d.line([25,39,29,39],fill=dk)
    if face=="dor":
        for x in(20,29): d.ellipse([x-1,18,x+7,26],fill=s); d.line([x,19,x+5,24],fill=ink,width=2); d.line([x+5,19,x,24],fill=ink,width=2)
        d.polygon([(20,30),(37,29),(36,36),(22,37)],fill=s); d.ellipse([25,30,33,38],fill=A((110,24,36)),outline=ink)
    if face=="esforco": d.polygon([(40,8),(43,14),(40,16),(38,13)],fill=A((150,220,255)))
    return q["outline"](im)
def spr(w,linha,col):
    k=(w,linha,col)
    if w=="neyrio" and k not in _c:
        e=E_(); a=e.animacoes_craque(w,[j[2] for j in e.sel["J"] if j[0]==w][0])
        for i,v in enumerate(a.values()): _c.update({(w,i,n):q for n,q in enumerate(v)})
    if k not in _c:
        if w not in _c: _c[w]=Image.open(os.path.join(RZ,"assets","personagens",w+".png"))
        _c[k]=_c[w].crop((col*128,linha*120,col*128+128,linha*120+120))
    return _c[k]
def desc(w,anim,col):   # mesmos quadros do jogo, sem chuteira nem meião
    k=("desc",w,anim)
    if k not in _c:
        e=E_(); L0=dict([j[2] for j in e.sel["J"] if j[0]==w][0],foot="descalco")
        _c[k]=[e.craque(L0,e.sel["run_pose"](i/10)) for i in range(10)] if anim=="corrida" else [e.assentar(e.craque(L0,p)) for p in e.PULO] if anim=="pulo" else [e.craque(L0,e.sel["idle_pose"](i/6)) for i in range(6)]
    return _c[k][col]
def fr(w,pose):
    """Corpo de frente em pixel, com a cabeça e a paleta originais do craque. pose: quadril, pescoço, pernas, braços."""
    e=E_(); sel=e.sel; Lk=[j[2] for j in sel["J"] if j[0]==w][0]; A=sel["A"]; sh=sel["sh"]; ink=sel["INK"]; im=Image.new("RGBA",(128,120),(0,0,0,0)); ox,oy=64,112
    P=lambda q:(ox+q[0],oy+q[1]); sk=Lk["skin"]
    def seg(d,a,b,g,c):
        d.line([P(a),P(b)],fill=A(c),width=g)
        for q in(a,b): x,y=P(q); d.ellipse([x-g/2+.5,y-g/2+.5,x+g/2-.5,y+g/2-.5],fill=A(c))
    def camada(fn):
        l=Image.new("RGBA",im.size,(0,0,0,0)); fn(ImageDraw.Draw(l)); im.alpha_composite(sel["outline"](l))
    mix=lambda a,b,t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); hp,nk=pose["hp"],pose["nk"]
    for (k,f,dx),lx in zip(pose["pe"],(-4,4)):
        def perna(d):
            q=(hp[0]+lx,hp[1]); seg(d,q,k,7,sk); seg(d,k,f,6,sk); seg(d,mix(k,f,.5),f,6,(240,240,240)); seg(d,q,mix(q,k,.75),9,Lk["short"]); seg(d,f,(f[0]+dx,f[1]+1),6,Lk["fcor"])
        camada(perna)
    def tronco(d):
        d.polygon([P((nk[0]-10,nk[1]+1)),P((nk[0]+10,nk[1]+1)),P((hp[0]+7,hp[1])),P((hp[0]-7,hp[1]))],fill=A(Lk["shirt"])); d.line([P((nk[0]+8,nk[1]+4)),P((hp[0]+6,hp[1]-2))],fill=A(sh(Lk["shirt"],.78)),width=2); d.rectangle([*P((hp[0]-7,hp[1]-2)),*P((hp[0]+7,hp[1]+3))],fill=A(Lk["short"]))
        sel["text"](d,P((nk[0],nk[1]+12)),Lk["num"],9,(20,110,60,255) if w!="penaldo" else (255,255,255,255),sw=0)
    camada(tronco)
    def bracos():
        for (c,m),lx,tipo in zip(pose["br"],(-9,9),pose.get("mao",("",""))):
            def br(d):
                s=(nk[0]+lx,nk[1]+4); seg(d,s,c,5,sk); seg(d,c,m,5,sk); seg(d,s,mix(s,c,.65),7,Lk["shirt"])
                if w=="neyrio": seg(d,mix(c,m,.55),mix(c,m,.7),5,(125,234,110) if lx<0 else (245,245,245))
                seg(d,m,m,7,sk)
                if tipo=="aberta":
                    for dx,dy in((-5,-8),(-1,-10),(3,-9),(7,-6)): d.line([P(m),P((m[0]+(dx if lx>0 else -dx),m[1]+dy))],fill=A(sk),width=2)
                    d.line([P(m),P((m[0]-(7 if lx>0 else -7),m[1]-1))],fill=A(sk),width=2)
                if tipo=="baixo":
                    for dx,dy in((-2,6),(2,7),(6,5)): d.line([P(m),P((m[0]+(dx if lx>0 else -dx),m[1]+dy))],fill=A(sk),width=2)
            camada(br)
    hd_=sel["cara"](w,"normal"); q=ImageDraw.Draw(hd_); s=A(sk); f=pose.get("rosto")
    if f=="pisca": q.rectangle([28,18,35,22],fill=s); q.rectangle([28,23,31,25],fill=s); q.line([29,22,31,21,33,21,35,22],fill=ink)
    if f=="zen":
        q.rectangle([20,20,27,25],fill=s); q.rectangle([29,20,34,25],fill=s); q.line([20,22,23,24,26,22],fill=ink); q.line([29,22,31,24,34,22],fill=ink); q.rectangle([19,31,35,37],fill=s); q.line([22,33,26,35,31,33],fill=A((150,50,50)))
    if f=="siu": q.polygon([(19,29),(36,27),(35,37),(27,39),(20,36)],fill=s); q.rectangle([37,31,43,41],fill=(0,0,0,0)); q.ellipse([22,28,34,41],fill=A((110,24,36)),outline=ink); q.rectangle([25,29,31,31],fill=A((255,255,255))); q.rectangle([26,37,30,39],fill=A((240,104,128)))
    if pose.get("costas"): hd_=sel["outline"](costas(hd_,A((36,24,22)),s))
    if pose.get("maos_atras"): bracos()
    im.alpha_composite(hd_,(int(ox+nk[0]-22),int(oy+nk[1]-39)))
    if not pose.get("maos_atras"): bracos()
    return im
def costas(h,c,s):
    o=Image.new("RGBA",h.size,(0,0,0,0)); d=ImageDraw.Draw(o); d.ellipse([11,10,33,38],fill=s); d.ellipse([9,4,35,33],fill=c); d.line([14,14,22,7],fill=(130,110,120,255)); return o
def festa(w,i,v=0):
    k=("festa",w,i)
    if k in _c: return _c[k]
    s=math.sin(i*math.pi/4); c=math.cos(i*math.pi/4); st=dict(hp=(0,-32),nk=(0,-53),pe=[((-5,-19),(-7,-5),-4),((5,-19),(7,-5),4)])
    if w=="neyrio": p=dict(st,br=[((-25,-54),(-25,-71+round(s))),((25,-54),(26,-71-round(s)))],mao=("aberta","aberta"),rosto="pisca" if i%8<6 else None)
    elif w=="penaldo":
        if i==0: p=dict(hp=(0,-24),nk=(0,-44),pe=[((-11,-17),(-8,-5),-4),((11,-17),(8,-5),4)],br=[((-19,-34),(-20,-22)),((19,-34),(20,-22))])
        elif i<4: y=(-20,-32,-20)[i-1]; p=dict(hp=(0,-32+y),nk=(0,-53+y),pe=[((-5,-20+y),(-9,-9+y),-4),((5,-20+y),(3,-7+y),4)],br=[((-21,-58+y),(-25,-74+y)),((21,-58+y),(27,-74+y))],costas=i==2,maos_atras=True)
        else: p=dict(hp=(0,-28),nk=(0,-50),pe=[((-13,-17),(-20,-5),-4),((13,-17),(20,-5),4)],br=[((-22,-38),(-29,-25)),((22,-38),(29,-25))],mao=("baixo","baixo"),rosto="siu")
    elif w=="vini":
        a,b=max(0,s),max(0,-s); p=dict(hp=(round(5*s),-31),nk=(round(-2*s),-52),pe=[((-7+5*s,-18-6*a),(-8,-5-9*a),-4),((7+5*s,-18-6*b),(8,-5-9*b),4)],br=[((-22,-46-7*s),(-22-6*c,-60-9*s)),((22,-46+7*s),(24-6*c,-60+9*s))])
    else: p=dict(hp=(0,-9),nk=(0,-31),pe=[((-20,-7),(-3,-4),4),((20,-7),(3,-4),-4)],br=[((-19,-20),(-22,-10)),((19,-20),(22,-10))],rosto="zen")
    _c[k]=fr(w,p); return _c[k]

# ============================================================ cena
def cola(img,s,x,y):
    x,y=round(x),round(y); a,b=max(0,-x),max(0,-y); c,d=min(s.width,img.width-x),min(s.height,img.height-y)
    if c>a and d>b: img.alpha_composite(s.crop((a,b,c,d)),(x+a,y+b))
def pe(img,s,x,y,flip=False,som=True):
    if som:
        q=Image.new("RGBA",(38,8),(0,0,0,0)); ImageDraw.Draw(q).ellipse([0,0,37,7],fill=(12,12,40,95)); cola(img,q,x-19,y-4)
    cola(img,s.transpose(Image.FLIP_LEFT_RIGHT) if flip else s,x-64,y-112)
def letra(img,x,y,s,t,cor=(255,224,50),sw=2,anc="mm"):
    k=("f",t)
    if k not in _c: _c[k]=ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf" if t<14 else r"C:\Windows\Fonts\ariblk.ttf",t)
    d=ImageDraw.Draw(img); d.fontmode="1"; d.text((x,y),s,font=_c[k],fill=cor,anchor=anc,stroke_width=sw,stroke_fill=(30,20,34))
suave=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
FPS=30; VEL=205; X0=110; XB=2745; T1=(XB-X0)/VEL; TS=T1+.45; TV=TS+1.5; TF=TV+4.8; TP=TF+1.5; TG=TP+.6; TR=TG+1.5; TD=TR+1.2; TC=2.8; FIM=TD+4*TC
G=lambda x:(gy(x/S)+58)*S
FOES=[(770,"quadra1"),(1330,"ladeira1"),(1610,"ladeira2"),(2210,"praia1"),(2520,"praia3")]; BAN=[(1960,"banhista1",12),(2330,"banhista2",-10),(2430,"banhista4",9)]
NOME=dict(neyrio="NEYMARRA JR",penaldo="CRISTIANO PENALDO",vini="VINICIUS VÉIO",rolandi="ROLANDI")
def hud(img,pts):
    d=ImageDraw.Draw(img); d.rectangle([7,7,104,23],fill=(16,22,48),outline=(255,255,255))
    for k in range(3): x=13+k*12; d.polygon([(x,13),(x+2,11),(x+4,13),(x+6,11),(x+8,13),(x+4,18)],fill=(240,50,80))
    letra(img,76,15,f"{pts:05d}",10,(255,255,255),0); d.rectangle([594,7,632,20],fill=(16,22,48)); d.polygon([(602,9),(608,13),(602,17),(596,13)],fill=(250,208,40)); letra(img,620,14,"TVP",9,(255,255,255),0)
def bond(img,x,y,w="neyrio"):
    b=L("bond").copy()
    if w: b.alpha_composite(E_().sel["cara"](w,"normal").crop((0,0,44,38)),(62,59)); f=ImageDraw.Draw(b); f.line([20,97,146,97],fill=(200,206,214),width=2)
    cola(img,b,x-83,y-88)
def bola(img,x,y,k):
    if "bola" not in _c: _c["bola"]=Image.open(os.path.join(RZ,"assets","bola.png"))
    k=int(k)%4; n=_c["bola"].height; cola(img,_c["bola"].crop((k*n,0,k*n+n,n)),x-n//2,y-n//2)
def quadro(t,w="neyrio"):
    img=L("ceu").copy(); pts=0; bal=math.sin(t*2)*1.5
    if t<TV:
        hx=min(XB,X0+VEL*t); cx=max(0,min(3000-W,hx-200)); up=suave((t-TS)/1.5); cy=G(hx)-306-up*110
        cola(img,L("longe"),-cx*.16,-cy*.10)
        dm=ImageDraw.Draw(img); rr=random.Random(7)          # brilho do mar
        for n in range(46):
            x,y=rr.uniform(400,1130)-cx*.16,rr.uniform(186,222)-cy*.10
            if math.sin(t*3+n*1.7)>.2: dm.line([x,y,x+rr.uniform(3,10),y],fill=(226,248,253))
        cola(img,L("mundo"),-cx,-cy); bx=None
        for x,n,v in BAN: X=x+v*(t-9); pe(img,spr(n,1,int(t*7)%8),X-cx,G(X)-cy-17,v<0)
        for fx,n in FOES:
            th=(fx-165-X0)/VEL; u=t-th-.22
            if u<0: pe(img,spr(n,0,int(t*7)%6),fx-cx,G(fx)-cy,True)
            elif u<1.1:
                pts+=500; X=fx+min(u,.5)*130; pu=math.sin(min(1,u/.5)*math.pi)*34
                if u<.7 or int(u*14)%2: pe(img,spr(n,5,min(3,int(u*9))),X-cx,G(X)-cy-pu,True,u>.5)
                if u<.5: letra(img,fx-cx+26,G(fx)-cy-104-u*14,"TOMA!",16)
            else: pts+=500
            if 0<=t-th<.62:
                v=(t-th)/.22; ini=X0+VEL*th+26
                if v<1: bx=ini+(fx-ini)*v; by=G(bx)-7-30*v
                else: v=(t-th-.22)/.4; bx=fx+(hx+24-fx)*v; by=G(bx)-37+30*v-math.sin(v*math.pi)*38
        if t<T1: pe(img,desc(w,"corrida",int((hx/78.5)%1*10)),hx-cx,G(hx)-cy)
        else:
            s=suave((t-T1)/.45)
            if s<1: pe(img,desc(w,"pulo",1),hx+s*34-cx,G(hx)-cy-math.sin(s*math.pi)*42-s*24,som=False)
        if t<T1:
            if bx is None: st=(hx/39.25)%1; bx=hx+23+11*math.sin(st*math.pi); by=G(bx)-6-abs(math.sin(st*math.pi))*4
            bola(img,bx-cx,by-cy,t*14)
        if t>TV-.4: nuvens(img,(t-TV+.4)/.8)
        bond(img,2785+up*20-cx,G(XB)-92-up*110-cy+bal,w if t>=TS else None)
    elif t<TD:
        pts=2500; u=min(1,(t-TV)/(TP-TV)); d=suave((t-TF)/(TP-TF)); voo=suave((t-TV)/(TF-TV))
        hx=214 if t<TR else 214+VEL*(t-TR); cx=max(0,hx-214); bx=470-150*voo-150*d; byy=200+bal*2
        if t>TG: byy-=suave((t-TG)/1.2)*330          # bondinho vai embora por cima
        if d<1: cola(img,L("cidade"),-95-suave(u)*875,-4-voo**2*60-d*500)
        if d>0: cola(img,L("estadio"),-cx,round((1-d)*372))
        if byy>-90: ImageDraw.Draw(img).line([(0,byy-104),(bx,byy-84),(640,byy-60)],fill=(44,51,64),width=2); bond(img,bx-cx,byy,w if t<TP else None)
        if t<TV+.4: nuvens(img,.5+(t-TV)/.8)
        if TP<=t<TG: v=(t-TP)/.6; pe(img,spr(w,3,1 if v<.6 else 2),170+44*v,215+97*v*v-math.sin(v*math.pi)*26,som=False)
        elif t>=TG:
            cor=t>=TR; pe(img,spr(w,1,int((hx/78.5)%1*10)) if cor else spr(w,0,int(t*7)%6),hx-cx,312)
            st=(hx/39.25)%1 if cor else 0; X=hx+23+11*math.sin(st*math.pi); q=min(1,(t-TG)/.5); bola(img,X-cx,306-(abs(math.sin(st*math.pi))*4 if cor else abs(math.cos(q*math.pi*1.5))*60*(1-q)),t*14 if cor or q<1 else 0)
            letra(img,320,96,"MARACANÃ",round(20+24*suave((t-TG)/.35)),sw=3)
    else:
        k=min(3,int((t-TD)/TC)); return comemora_cena(CRAQ[k],t-TD-k*TC)
    hud(img,pts); return img
def comemora_cena(w,v):
    img=L("ceu").copy(); cola(img,L("estadio"),52,0); i=int(v*9)%8
    if w=="penaldo": i=0 if v<.35 else 1 if v<.52 else 2 if v<.7 else 3 if v<.86 else 4
    if w=="vini": i=int(v*11)%8
    pe(img,festa(w,i),320,312-(1 if w=="rolandi" and i<4 else 0))
    r=random.Random(5); d=ImageDraw.Draw(img)
    for n in range(80): x=r.uniform(150,490)+math.sin(v*3+n)*6; y=(r.uniform(0,220)+v*r.uniform(50,90))%220+140; d.rectangle([x,y,x+1+(n%2),y+1+int(v*8+n)%3],fill=r.choice(((255,210,31),(47,174,90),(47,102,208),(255,91,154),(255,255,255))))
    z=suave(v/.25); f=1.25+.75*z; cw,ch=round(W/f),round(H/f); treme=round(math.sin(v*80)*3) if w=="penaldo" and .86<v<1.3 else 0; img=img.crop((320-cw//2,round(258-ch*.5*1.0)-round((1-z)*78)+treme,320-cw//2+cw,round(258-ch*.5)-round((1-z)*78)+ch+treme)).resize((W,H),Image.NEAREST)
    if w=="penaldo" and v>.86: letra(img,488,120+treme,"SIIIIU!",round(26+22*suave((v-.86)/.15)),sw=3)
    letra(img,320,340,NOME[w],20); hud(img,5000); return img
def nuvens(img,u):
    if "nuv" not in _c:
        n=Image.new("RGBA",(1700,360),(0,0,0,0)); d=ImageDraw.Draw(n); r=random.Random(3); d.rectangle([330,0,1370,360],fill=(222,238,248))
        for c,k in(((190,214,234),0),((222,238,248),1),((250,253,255),2)):
            for _ in range(150): x=r.uniform(260,1440); y=r.uniform(-20,380); a=r.uniform(26,60)-k*7; d.ellipse([x-a,y-a*.7-k*5,x+a,y+a*.7-k*5],fill=c)
        _c["nuv"]=n
    cola(img,_c["nuv"],640-u*2340,0)
def bruto(i): return quadro(i/FPS).convert("RGB").resize((1920,1080),Image.NEAREST).tobytes()
def video():
    from multiprocessing import Pool
    ff=shutil.which("ffmpeg") or r"D:\msys2\ucrt64\bin\ffmpeg.exe"; p=subprocess.Popen([ff,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-tune","animation","-pix_fmt","yuv420p","-crf","19","-movflags","+faststart",os.path.join(AQ,"brasil-pixel-novo.mp4")],stdin=subprocess.PIPE)
    with Pool(5) as po:
        for b in po.imap(bruto,range(int(FIM*FPS)),chunksize=6): p.stdin.write(b)
    p.stdin.close(); print("ffmpeg",p.wait(),round(FIM,1),"s")
def quadros():
    C=[("1-muro",2.15),("2-ladeira",5.3),("3-copacabana",10.3),("4-bondinho",TV+1.2),("5-chegando-no-maracana",TF+.45),("6-inicio-do-campo",TG+1.1)]
    for n,t in C: quadro(t).convert("RGB").resize((1920,1080),Image.NEAREST).save(os.path.join(AQ,n+".png"))
    for k,w in enumerate(CRAQ): comemora_cena(w,1.6).convert("RGB").resize((1920,1080),Image.NEAREST).save(os.path.join(AQ,f"{7+k}-{'neymarra' if w=='neyrio' else w}.png"))
if __name__=="__main__":
    for n in("arte","quadros","video"):
        if n in sys.argv: globals()[n]()
