"""Protótipo HD (arte lisa) da fase Brasil: SVG desenhado aqui, rasterizado pelo Edge.
Uso: python hd.py arte   -> previas/hd/*.png     python hd.py video -> previas/hd/brasil-hd.mp4
Tela de projeto 960x540 (o dobro da lógica do jogo); saída em 1280x720."""
import math, os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
K=4/3; RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=os.path.join(RAIZ,"previas","hd"); CAM=os.path.join(OUT,"camadas")
NAV=[p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",r"C:\Program Files\Google\Chrome\Application\chrome.exe",shutil.which("chromium") or "") if p and os.path.exists(p)]
INK="#2a1a22"
def tom(c,k):
    c=c.lstrip("#"); v=[int(c[i:i+2],16) for i in (0,2,4)]
    return "#%02x%02x%02x"%tuple(int(max(0,min(255,x*k if k<=1 else x+(255-x)*(k-1)))) for x in v)
def grad(i,a,b,ang=0):
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{1 if ang else 0}" y2="{0 if ang else 1}"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
def rect(x,y,w,h,f,ex=""): return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{f}" {ex}/>'
def el(x,y,a,b,f,ex=""): return f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a:.1f}" ry="{b:.1f}" fill="{f}" {ex}/>'
def path(d,f="none",ex=""): return f'<path d="{d}" fill="{f}" {ex}/>'
def lin(p,c,w,ex=""): return path("M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in p),"none",f'stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {ex}')
def txt(x,y,s,t,f,ex=""): return f'<text x="{x}" y="{y}" font-size="{t}" fill="{f}" text-anchor="middle" font-family="Arial Black,Arial" font-weight="900" {ex}>{s}</text>'

# ===================================================== personagens
G={"neyrio":dict(pele="#c98d62",cab="#2b1c18",cam="#ffd21f",gola="#0b8a4a",cal="#2152c4",n="10",chu="#27d3b0"),
   "penaldo":dict(pele="#d49a6c",cab="#231814",cam="#c91f35",gola="#0f7a48",cal="#0f7a48",n="7",chu="#f4f4f4"),
   "vini":dict(pele="#7a4a33",cab="#17100f",cam="#ffd21f",gola="#0b8a4a",cal="#2152c4",n="7",chu="#ff4fa3"),
   "rolandi":dict(pele="#f3c6a5",cab="#f0cd6b",cam="#78c4ee",gola="#ffffff",cal="#ffffff",n="9",chu="#30303c"),
   "gaucho":dict(pele="#94603f",cab="#1c1312",cam="#ffd21f",gola="#0b8a4a",cal="#2152c4",n="10",chu="#ffffff"),
   "fenomeno":dict(pele="#b67c55",cab="#241916",cam="#ffd21f",gola="#0b8a4a",cal="#2152c4",n="9",chu="#ffffff"),
   "rua1":dict(pele="#8b5a3c",cab="#1c1312",cam="",gola="",cal="#d8343f",n="",chu=""),
   "rua2":dict(pele="#dba67c",cab="#3a251b",cam="#f07a2a",gola="#f07a2a",cal="#2c3344",n="",chu="")}
def defs():
    o=""
    for k,g in G.items():
        p=g["pele"]
        o+=f'<radialGradient id="p_{k}" cx=".42" cy=".35" r=".75"><stop offset="0" stop-color="{tom(p,1.22)}"/><stop offset=".55" stop-color="{p}"/><stop offset="1" stop-color="{tom(p,.68)}"/></radialGradient>'
        o+=f'<radialGradient id="h_{k}" cx=".45" cy=".2" r=".9"><stop offset="0" stop-color="{tom(g["cab"],1.28)}"/><stop offset="1" stop-color="{tom(g["cab"],.75)}"/></radialGradient>'
        if g["cam"]: o+=grad("c_"+k,tom(g["cam"],1.15),tom(g["cam"],.78))
    return o
def cabeca(w,olho="aberto",boca="sorriso"):
    """Rosto quase de frente; centro (0,0), ~58 de largura por 72 de altura."""
    g=G[w]; p=g["pele"]; P=f"url(#p_{w})"; H=f"url(#h_{w})"; esc=tom(p,.62); st=f'stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"'; o=""
    larg={"penaldo":1,"rolandi":1.06,"fenomeno":1.08}.get(w,1); q={"penaldo":14,"rolandi":17,"fenomeno":15,"gaucho":12}.get(w,12)
    if w=="gaucho":      # cabelo comprido cacheado atrás
        o+=path("M-26 -26 C-44 -10 -42 30 -38 52 C-30 60 -18 56 -16 44 L16 44 C18 56 30 60 38 52 C42 30 44 -10 26 -26 C10 -44 -10 -44 -26 -26Z",H,st)
        r=random.Random(4)
        for lado in (-1,1):
            for i in range(26):
                x=lado*r.uniform(25,38); y=-18+i*2.7; o+=path(f"M{x-5:.1f} {y:.1f} q4 -5 7 0 t5 3","none",f'stroke="{tom(g["cab"],1.3)}" stroke-width="1.1" opacity=".8"')
    if w=="rolandi":     # rabo de cavalo/coque
        o+=el(-20,-34,11,10,H,st)+path("M-28 -18 C-38 0 -36 20 -31 32 C-26 24 -24 10 -24 -4Z",H,st)
    for l in (-1,1): o+=el(l*29*larg,3,6,10,P,st)+path(f"M{l*30*larg} -3 q{l*3} 5 {-l*1} 10","none",f'stroke="{esc}" stroke-width="1.4"')
    L=28*larg
    o+=path(f"M{-L} -12 C{-L-1} 10 {-L+3} 22 {-q} 36 Q0 43 {q} 36 C{L-3} 22 {L+1} 10 {L} -12 C{L-2} -36 {-L+2} -36 {-L} -12Z",P,st)
    o+=el(-15,14,7,5,"#d8604f",'opacity=".18"')+el(15,14,7,5,"#d8604f",'opacity=".18"')+path(f"M{L-1} -6 C{L-1} 12 {L-5} 24 {q} 35 C{L-10} 20 {L-6} 6 {L-7} -8Z",esc,'opacity=".28"')
    # barba
    if w in("neyrio",): o+=path("M-27 4 C-25 22 -20 32 -11 37 Q0 42 11 37 C20 32 25 22 27 4 C22 16 18 15 10 13 Q0 10 -10 13 C-18 15 -22 16 -27 4Z",g["cab"],'opacity=".82"')
    if w=="gaucho": o+=path("M-6 34 Q0 40 6 34 L4 39 Q0 42 -4 39Z",g["cab"],'opacity=".7"')
    if w=="vini": o+=path("M-24 14 C-20 30 -12 38 0 39 C12 38 20 30 24 14 C20 27 12 33 0 34 C-12 33 -20 27 -24 14Z",g["cab"],'opacity=".5"')
    # olhos
    for l in (-1,1):
        x=l*11.5; f=olho if olho!="pisca" else ("fechado" if l==1 else "aberto")
        if f=="aberto":
            o+=path(f"M{x-7} -4 Q{x} -12 {x+7} -4 Q{x} 1.5 {x-7} -4Z","#fff",f'stroke="{INK}" stroke-width="1.3"')
            ir={"penaldo":"#5b3a20","rolandi":"#4c8fc4"}.get(w,"#3a2214"); o+=el(x+1,-5,3.4,3.6,ir)+el(x+1,-5,1.7,1.8,"#0c0808")+el(x+2.2,-6.4,1,1,"#fff")+path(f"M{x-7} -5 Q{x} -12.5 {x+7} -5","none",f'stroke="{INK}" stroke-width="2"')
        else: o+=path(f"M{x-7} -4 Q{x} {1 if olho=='zen' else -9} {x+7} -4","none",f'stroke="{INK}" stroke-width="2.2" stroke-linecap="round"')+(path(f"M{x+8} -8 l4 -2 M{x+8} -4 l4 1","none",f'stroke="{esc}" stroke-width="1.2"') if olho=="pisca" else "")
        o+=path(f"M{x-8*l*-1*-1} {-14 if boca!='grito' else -12} Q{x} -19 {x+9*l} -14","none",f'stroke="{tom(g["cab"],.8)}" stroke-width="{3.4 if w!="rolandi" else 2.6}" stroke-linecap="round"')
    # nariz
    a={"gaucho":7.5,"vini":7.5,"fenomeno":7.5}.get(w,6)
    o+=path(f"M-3 -4 Q-4 4 {-a} 8 Q{-a} 12 -3 11 Q0 13.5 3 11 Q{a} 12 {a} 8 Q4 4 3 -4","none",f'stroke="{esc}" stroke-width="1.6" stroke-linecap="round"')+el(0,6.5,2.6,3.4,"#fff",'opacity=".22"')
    # boca
    B="#7a1822"
    dentes=lambda y,wd,h: path(f"M{-wd} {y} Q0 {y+2.5} {wd} {y} L{wd-2} {y+h*.7:.1f} Q0 {y+h+2:.1f} {-wd+2} {y+h*.7:.1f}Z","#fffdf6",'stroke="#cfc6bd" stroke-width=".6"')+"".join(path(f"M{k*wd/3.4:.1f} {y+1.5} v{h*.75:.1f}","none",'stroke="#d5ccc4" stroke-width=".7"') for k in(-2,-1,0,1,2))
    if boca=="lingua": o+=path("M-13 17 Q0 21 13 17 Q11 29 0 30 Q-11 29 -13 17Z",B,st)+dentes(18,11,4.5)+path("M-7 25 Q0 22 7 25 L6.5 37 Q0 45 -6.5 37Z","#ee6d84",'stroke="#a8384f" stroke-width="1.3"')+path("M0 27 V37","none",'stroke="#c44a64" stroke-width="1.4"')
    elif boca=="grito": o+=path("M-13 17 Q0 13 13 17 Q15 36 0 37 Q-15 36 -13 17Z",B,st)+dentes(16.5,11,6)+el(0,32,7,3.4,"#e0607a")
    elif boca=="zen": o+=path("M-9 22 Q0 27 9 22","none",f'stroke="{B}" stroke-width="2.4" stroke-linecap="round"')
    elif boca=="gaucho": o+=path("M-17 15 Q0 20 17 15 Q14 33 0 34 Q-14 33 -17 15Z",B,st)+dentes(16.5,15,9)+el(0,31,6,2,"#d95a72")
    elif boca=="janela": o+=path("M-14 16 Q0 21 14 16 Q11 31 0 32 Q-11 31 -14 16Z",B,st)+dentes(17.5,12,6)+rect(-1.3,18.6,2.6,7,B)
    else: o+=path("M-14 17 Q0 21 14 17 Q11 30 0 31 Q-11 30 -14 17Z",B,st)+dentes(18,12,8)
    # cabelo
    r=random.Random(7)
    if w in("neyrio","rua1","rua2"):
        o+=path(f"M{-L-.5} -8 C-32 -30 -20 -42 0 -42 C20 -42 32 -30 {L+.5} -8 L{L-3} -20 Q20 -27 0 -26 Q-20 -27 {-L+3} -20Z",H,st)
        for i in range(46):
            a=r.uniform(math.pi*1.12,math.pi*1.88); R=r.uniform(.8,1); x,y=math.cos(a)*27*R,-6+math.sin(a)*34*R
            if y<-25: o+=path(f"M{x-3:.1f} {y:.1f} q1.5 -4 4 -1 q1 3 -2 3","none",f'stroke="{tom(g["cab"],1.3)}" stroke-width="1" opacity=".85"')
    elif w=="penaldo":
        o+=path("M-28.5 -6 C-34 -30 -22 -44 -2 -45 C16 -48 32 -36 28.5 -6 L25 -20 C20 -28 10 -26 2 -29 C-8 -24 -20 -26 -25 -19Z",H,st)
        for x in (-16,-8,0,8,16): o+=path(f"M{x} -29 Q{x+1} -40 {x+9} -43","none",f'stroke="{tom(g["cab"],1.4)}" stroke-width="1.3" opacity=".8"')
    elif w=="vini":
        o+=path("M-28.5 -8 C-33 -34 -20 -45 0 -45 C20 -45 33 -34 28.5 -8 L25 -22 Q0 -29 -25 -22Z",H,st)
        for i in range(60):
            x=r.uniform(-24,24); y=-27-r.uniform(0,16)*(1-(x/27)**2); o+=el(x,y,1.7,1.7,tom(g["cab"],1.25),'opacity=".8"')
    elif w=="rolandi":
        o+=path("M-30 -4 C-35 -32 -20 -44 0 -44 C20 -44 35 -32 30 -6 C26 -20 16 -28 4 -28 C-12 -28 -24 -20 -30 -4Z",H,st)
        for x in range(-22,24,6): o+=path(f"M{x*.9} -28 Q{x*.4-6} -40 {x*.3-10} -42","none",f'stroke="{tom(g["cab"],.72)}" stroke-width="1.1" opacity=".7"')
    elif w=="gaucho":
        o+=path("M-29 -14 C-31 -38 -16 -45 0 -45 C16 -45 31 -38 29 -14 Q0 -24 -29 -14Z",H,st)+path("M-29 -24 Q0 -34 29 -24 L29 -16 Q0 -26 -29 -16Z","#f7f7f7",st)
    elif w=="fenomeno":
        o+=path("M-29 -14 C-31 -38 -16 -42 0 -42 C16 -42 31 -38 29 -14 Q24 -27 0 -27 Q-24 -27 -29 -14Z",g["cab"],'opacity=".28"')+path("M-15 -38 Q0 -45 15 -38 Q15 -25 0 -20 Q-15 -25 -15 -38Z",H,st)
    return o
def mao(w,x,y,tipo,ang=0,l=1):
    P=G[w]["pele"]; c=f'stroke="{INK}" stroke-width="1.4"'
    if tipo=="aberta":
        o=""
        for a,t in ((-34,12),(-12,15),(8,15.5),(27,13.5)): 
            q=math.radians(a); o+=lin([(math.sin(q)*4,-math.cos(q)*5),(math.sin(q)*t*1.25,-math.cos(q)*t*1.25)],INK,6.6)
        o+=lin([(0,2),(13,5)],INK,7)+el(0,0,8,8.5,P,c)
        for a,t in ((-34,12),(-12,15),(8,15.5),(27,13.5)):
            q=math.radians(a); o+=lin([(math.sin(q)*4,-math.cos(q)*5),(math.sin(q)*t*1.25,-math.cos(q)*t*1.25)],tom(P,1.06),4.2)
        o+=lin([(0,2),(13,5)],tom(P,1.06),4.6)
        return f'<g transform="translate({x:.1f} {y:.1f}) scale({l} 1) rotate({ang})">{o}</g>'
    return el(x,y,7,7,P,c)+(el(x,y,2.6,2.6,"none",f'stroke="{INK}" stroke-width="1.2"') if tipo=="mudra" else "")
def meio(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def braco(w,s,e,h,tipo="punho",ang=0,l=1,frente=True):
    g=G[w]; P=g["pele"] if frente else tom(g["pele"],.8); o=lin([s,e,h],INK,15.5)+lin([s,e,h],P,12.5)+lin([meio(s,e,.5),e,meio(e,h,.8)],tom(P,1.25),3,'opacity=".45" transform="translate(-2 -2)"')
    if w=="neyrio": o+=lin([meio(e,h,.25),meio(e,h,.6)],"#5b463f",7,'stroke-dasharray="1 4" opacity=".55"')+lin([meio(e,h,.74),meio(e,h,.92)],"#7dea6e" if l>0 else "#f5f5f5",13,'stroke-linecap="butt"')
    if g["cam"]:
        c=g["cam"] if frente else tom(g["cam"],.8); m=meio(s,e,.68); o+=lin([s,m],INK,21)+lin([s,m],c,18)+lin([meio(s,e,.7),meio(s,e,.8)],g["gola"],17,'style="stroke-linecap:butt"')
    return o+mao(w,h[0],h[1],tipo,ang,l)
def perna(w,h,k,f,dirp=1,frente=True):
    g=G[w]; q=1 if frente else .78; P=tom(g["pele"],q) if q<1 else g["pele"]; o=lin([h,k,f],INK,17.5)+lin([h,k,f],P,14.5)
    if g["chu"]: o+=lin([meio(k,f,.35),f],INK,16.5)+lin([meio(k,f,.35),f],tom("#ffffff",q),13.5)
    c=tom(g["cal"],q); o+=lin([h,meio(h,k,.72)],INK,25)+lin([h,meio(h,k,.72)],c,22)
    t=(f[0]+dirp*9,f[1]+3); o+=lin([f,t],INK,14)+lin([f,t],tom(g["chu"],q) if g["chu"] else P,11)
    return o
def figura(w,ps):
    """Pose por pontos; pé no y=0."""
    g=G[w]; hip,nk=ps["hip"],ps["nk"]; o=""
    fr=lambda i:ps.get("frente",(True,True))[i]
    ps_b=[lambda i=i: braco(w,(nk[0]+ps.get("omb",(-19,19))[i],nk[1]+7),*ps["br"][i],frente=fr(i)) for i in (0,1)]
    atras=ps.get("atras",())
    for i in atras: o+=ps_b[i]()
    pern=[perna(w,(hip[0]+ps.get("qua",(-8,8))[i],hip[1]),*ps["pe"][i],frente=fr(i)) for i in (0,1)]
    o+=pern[0]+pern[1]
    a=ps.get("lt",21); b=a*.72; f=f"url(#c_{w})" if g["cam"] else f"url(#p_{w})"
    o+=path(f"M{hip[0]-b-2:.1f} {hip[1]+3:.1f} L{nk[0]-a:.1f} {nk[1]+6:.1f} Q{nk[0]-a+2:.1f} {nk[1]:.1f} {nk[0]-8:.1f} {nk[1]-1:.1f} L{nk[0]+8:.1f} {nk[1]-1:.1f} Q{nk[0]+a-2:.1f} {nk[1]:.1f} {nk[0]+a:.1f} {nk[1]+6:.1f} L{hip[0]+b+2:.1f} {hip[1]+3:.1f}Z",f,f'stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"')
    if g["cam"]:
        c=meio(nk,hip,.55); o+=path(f"M{nk[0]-9} {nk[1]-1} Q{nk[0]} {nk[1]+10} {nk[0]+9} {nk[1]-1}",f"url(#p_{w})",f'stroke="{g["gola"]}" stroke-width="3"')
        if g["n"]: o+=txt(round(c[0],1),round(c[1]+9,1),g["n"],17,g["gola"] if w!="penaldo" else "#fff")
    else: o+=path(f"M{nk[0]-13} {nk[1]+15} q7 5 13 0 q6 5 13 0 M{nk[0]} {nk[1]+17} V{hip[1]-6}","none",f'stroke="{tom(g["pele"],.6)}" stroke-width="1.6" opacity=".7"')
    o+=lin([(hip[0]-b+3,hip[1]+1),(hip[0]+b-3,hip[1]+1)],g["cal"],9)
    o+=rect(nk[0]-7,nk[1]-10,14,12,tom(g["pele"],.8))
    cab=f'<g transform="translate({nk[0]+ps.get("cx",0):.1f} {nk[1]-39:.1f}) rotate({ps.get("cr",0)})">{cabeca(w,ps.get("olho","aberto"),ps.get("boca","sorriso"))}</g>'
    if ps.get("maos_frente",True): o+=cab
    for i in (0,1):
        if i not in atras: o+=ps_b[i]()
    if not ps.get("maos_frente",True): o+=cab
    return o
LEG=[(34,8),(14,30),(-6,20),(-30,14),(-30,70),(-4,112),(30,95),(46,36)]
def cr(p):
    n=len(LEG); x=(p%1)*n; i=int(x); t=x-i; q=[LEG[(i+j-1)%n] for j in range(4)]
    return [.5*(2*q[1][k]+(q[2][k]-q[0][k])*t+(2*q[0][k]-5*q[1][k]+4*q[2][k]-q[3][k])*t*t+(3*q[1][k]-q[0][k]-3*q[2][k]+q[3][k])*t**3) for k in (0,1)]
def V(a,l): r=math.radians(a); return (math.sin(r)*l,math.cos(r)*l)
def soma(a,b): return (a[0]+b[0],a[1]+b[1])
def lado(legs,arms,lean=9,air=0,**k):   # corpo de perfil: quadril -> pontos
    pts=[]
    for a,b in legs: kn=V(a,26); pts.append((kn,soma(kn,V(a-b,27))))
    base=max(f[1] for _,f in pts); hip=(0,-base-8-air); nk=soma(hip,V(180-lean,40)); br=[]
    for a,e in arms: s=(nk[0],nk[1]+7); el_=soma(s,V(a,19)); br.append((el_,soma(el_,V(a+e,18))))
    return dict(hip=hip,nk=nk,pe=[(soma(hip,x),soma(hip,y)) for x,y in pts][::-1],br=br[::-1],qua=(0,0),omb=(0,0),lt=16,atras=(0,),frente=(False,True),cx=5,**k)
def corrida(p): return lado([cr(p),cr(p+.5)],[(-42*math.cos(2*math.pi*p),75),(42*math.cos(2*math.pi*p),75)],11,max(0,-math.cos(4*math.pi*p))*4)
PARADO=lado([(14,14),(-14,10)],[(30,55),(-24,45)],5)
def frente(**k):
    d=dict(hip=(0,-60),nk=(0,-101),pe=[((-11,-34),(-13,-8),-1),((11,-34),(13,-8),1)],br=[((-33,-76),(-30,-56)),((33,-76),(30,-56))]); d.update(k); return d
def comemora(w,i,n=8):
    u=i/n; s=math.sin(2*math.pi*u); c=math.cos(2*math.pi*u)
    if w=="neyrio":   # polegares nas têmporas, dedos abertos, língua de fora e piscadinha
        t=9*s; return frente(cr=4*s,olho="pisca" if i%8<6 else "aberto",boca="lingua",br=[((-53,-100+c),(-46,-143+c),"aberta",-14+t,1),((53,-100+c),(46,-143+c),"aberta",-14-t,-1)],omb=(-20,20))
    if w=="penaldo":  # SIIIU: agacha, salta girando, crava de pernas abertas
        if i==0: return frente(hip=(0,-46),nk=(0,-85),pe=[((-20,-32),(-12,-8),-1),((20,-32),(12,-8),1)],br=[((-34,-66),(-36,-44)),((34,-66),(36,-44))],boca="sorriso")
        if i in(1,2,3): 
            y=(-34,-58,-34)[i-1]; d=frente(hip=(0,-60+y),nk=(0,-101+y),pe=[((-9,-36+y),(-16,-14+y),-1),((9,-36+y),(4,-12+y),1)],br=[((-30,-118+y),(-34,-140+y)),((30,-118+y),(34,-140+y))],boca="sorriso"); 
            if i==2: d.update(costas=True)
            return d
        return frente(hip=(0,-54),nk=(0,-96),pe=[((-21,-32),(-34,-8),-1),((21,-32),(34,-8),1)],br=[((-38,-72),(-48,-48),"aberta",200,1),((38,-72),(48,-48),"aberta",200,-1)],boca="grito",cr=-3)
    if w=="vini":     # dancinha
        return frente(hip=(9*s,-58),nk=(-4*s,-99),cr=7*s,pe=[((-13+9*s,-33-10*max(0,s)),(-14,-8-14*max(0,s)),-1),((13+9*s,-33-10*max(0,-s)),(14,-8-14*max(0,-s)),1)],
                      br=[((-37,-86-12*s),(-26-10*c,-106-14*s)),((37,-86+12*s),(26-10*c,-106+14*s))])
    # rolandi: sentado em posição de lótus, meditando
    b=1.2*s; return dict(hip=(0,-16),nk=(0,-58+b),cr=0,olho="zen",boca="zen",qua=(-10,10),pe=[((-40,-12),(-2,-7),1),((40,-12),(2,-7),-1)],br=[((-36,-36+b),(-40,-20),"mudra"),((36,-36+b),(40,-20),"mudra")])

# ===================================================== cenário
PAINT=["#e8705c","#46b3c4","#f2bd43","#86bf6a","#d9789f","#6f8fe0","#efe3cf","#c4623f"]
WW,WH_=4500,960
def gy(x):
    u=min(1,max(0,(x-1500)/1100)); return 400+250*(u*u*(3-2*u))
def cristo(x,y,e,cor="#dfe3df"):
    """Cristo Redentor; pés do pedestal em (x,y), escala e (1 = ~150 de altura)."""
    s=f'stroke="#7f8a8d" stroke-width="1.1" stroke-linejoin="round"'; o=path("M-15 0 L-12 -24 H12 L15 0Z","url(#ped)",s)+path("M-14 -24 H14 V-28 H-14Z","#b9c0bf",s)
    o+=path("M-10 -28 C-13 -55 -13 -80 -12 -98 L-60 -104 L-62 -112 L-12 -117 Q-8 -122 -5 -122 L5 -122 Q8 -122 12 -117 L62 -112 L60 -104 L12 -98 C13 -80 13 -55 10 -28Z","url(#cri)",s)
    o+=path("M-12 -98 C-26 -92 -36 -92 -50 -103 L-12 -108Z M12 -98 C26 -92 36 -92 50 -103 L12 -108Z","#c3cbca",s)
    for a in(-7,-3,2,6): o+=path(f"M{a} -30 C{a*1.3} -60 {a*.4} -85 {a*.7} -108","none",'stroke="#8f9a9c" stroke-width="1" opacity=".75"')
    o+=path("M-9 -100 Q2 -84 11 -72","none",'stroke="#8f9a9c" stroke-width="1.4" opacity=".8"')
    o+=lin([(-60,-108),(-66,-107)],"#d5dbd8",5)+lin([(60,-108),(66,-107)],"#d5dbd8",5)
    o+=path("M-7.5 -122 C-9.5 -134 -7 -143 0 -143 C7 -143 9.5 -134 7.5 -122 Q0 -117 -7.5 -122Z","#b4bcbb",s)+path("M-4.5 -127 C-6 -136 -4 -139 0 -139 C4 -139 6 -136 4.5 -127 Q0 -119 -4.5 -127Z","#eef0ec")+path("M-3 -132 h2 M1 -132 h2 M-1.6 -126.500 h3.200","none",'stroke="#7f8a8d" stroke-width=".9"')
    return f'<g transform="translate({x} {y}) scale({e})">{o}</g>'
CDEF=grad("ped","#c9c4ba","#8d8a86")+'<linearGradient id="cri" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fbfbf5"/><stop offset=".55" stop-color="#dfe4e1"/><stop offset="1" stop-color="#aab4b6"/></linearGradient>'
def bondinho(e=1,gente=""):
    o=lin([(0,-62),(0,-34)],"#454c58",5)+rect(-16,-68,32,9,"#3a404c",'rx="4"')
    o+=path("M-46 -34 H46 Q56 -34 56 -22 L52 18 Q50 28 38 28 H-38 Q-50 28 -52 18 L-56 -22 Q-56 -34 -46 -34Z","url(#bon)",f'stroke="{INK}" stroke-width="2"')
    o+=path("M-49 -26 H49 L46 4 H-46Z","#bfe6f7",f'stroke="{INK}" stroke-width="1.5"')+gente+path("M-49 -26 H-20 L-32 4 H-46Z","#fff",'opacity=".4"')
    for x in(-17,17): o+=rect(x-1.5,-26,3,30,"#e8ebee")
    return f'<g transform="scale({e})">{o+rect(-50,9,100,6,"#f7c21e")}</g>'
BDEF=grad("bon","#fbfcfd","#b8c1cb")
def nuvem(x,y,e): return f'<g transform="translate({x} {y}) scale({e})" filter="url(#bl)" opacity=".92"><ellipse cx="0" cy="0" rx="52" ry="15" fill="#fff"/><ellipse cx="-16" cy="-11" rx="23" ry="17" fill="#fff"/><ellipse cx="17" cy="-15" rx="27" ry="21" fill="#fff"/></g>'
def ceu(): return grad("ce","#2f8fdc","#d8f0fb"),rect(0,0,960,540,"url(#ce)")+'<circle cx="845" cy="80" r="95" fill="#fff6c9" opacity=".35" filter="url(#bl2)"/><circle cx="845" cy="80" r="30" fill="#fff8dc"/>'+nuvem(130,95,1.1)+nuvem(430,60,.75)+nuvem(690,130,.9)
def mata(r,pts,cor):
    o=""
    for _ in range(pts[0]): 
        x=r.uniform(pts[1],pts[2]); y=pts[3](x)+r.uniform(2,120)**1; o+=el(x,y,r.uniform(5,12),r.uniform(4,8),tom(cor,r.choice((.82,.92,1.08,1.14))),'opacity=".55"')
    return o
def longe():
    r=random.Random(2); d=grad("m1","#4f8f78","#8fbfae")+grad("m2","#7fa9b8","#b5d3da")+grad("mar","#2f9fce","#0f6fa6")+grad("pa","#8b8f86","#5d8a63")+CDEF+BDEF
    o=path("M-40 330 C60 250 130 215 210 250 C300 170 380 260 470 280 C700 230 800 270 900 240 C1050 210 1250 260 1680 235 V560 H-40Z","url(#m2)",'opacity=".85"')
    o+=path("M330 340 C440 300 480 205 540 166 Q560 156 582 166 C640 205 690 300 800 340Z","url(#m1)")
    o+=f'<clipPath id="cc"><path d="M330 340 C440 300 480 205 540 166 Q560 156 582 166 C640 205 690 300 800 340Z"/></clipPath><g clip-path="url(#cc)">'+mata(r,(420,340,790,lambda x:165+abs(x-560)*.75),"#4f8f6e")+"</g>"
    o+=cristo(561,166,1.02)
    o+=rect(-40,318,1740,260,"url(#mar)")
    for _ in range(260): x=r.uniform(0,1640); y=r.uniform(322,540); o+=lin([(x,y),(x+r.uniform(6,26),y)],"#c9f0fb",1.2,'opacity=".5"')
    o+=path("M845 330 C870 262 915 250 958 262 C1000 275 1010 310 1030 330Z","url(#pa)",'stroke="#4f6f5c" stroke-width="1"')   # Morro da Urca
    o+=path("M1035 332 C1045 230 1065 140 1112 132 C1160 128 1185 230 1205 332Z","url(#pa)",'stroke="#4f6f5c" stroke-width="1"')     # Pão de Açúcar
    for a in((1080,170,1066,300),(1105,150,1100,310),(1135,155,1150,300),(1160,200,1176,310)): o+=path(f"M{a[0]} {a[1]} Q{a[0]-6} {(a[1]+a[3])/2} {a[2]} {a[3]}","none",'stroke="#6b7069" stroke-width="2" opacity=".5"')
    o+=path("M835 334 Q940 318 1030 332 Q1120 316 1215 334Z","#3f8a57")
    o+=path("M925 252 Q1015 215 1108 128","none",'stroke="#2c3340" stroke-width="1.7"')+path("M700 335 Q810 305 925 252","none",'stroke="#2c3340" stroke-width="1.7"')
    o+=rect(1098,121,24,12,"#eef0f2",f'stroke="{INK}"')+rect(914,244,24,12,"#eef0f2",f'stroke="{INK}"')
    return d,o
def casa(x,y,w,h,c,r):
    o=rect(x,y,w,h,c,f'stroke="{tom(c,.5)}" stroke-width="1.4"')+rect(x+w*.78,y,w*.22,h,"#000",'opacity=".13"')+rect(x-3,y-6,w+6,7,"#cfc6ba",'stroke="#7d736a" stroke-width="1"')+rect(x,y+1,w,6,"#000",'opacity=".14"')
    if r.random()<.35:
        for yy in range(int(y)+10,int(y+h),7): o+=lin([(x+2,yy),(x+w-2,yy)],tom(c,.72),.8,'opacity=".6"')
    for wx in range(int(x)+10,int(x+w)-22,34):
        for wy in range(int(y)+16,int(y+h)-20,42):
            o+=rect(wx-2,wy-2,24,26,"#f5efe4")+rect(wx,wy,20,22,"url(#vid)")+lin([(wx+10,wy),(wx+10,wy+22)],"#f5efe4",1.6)
            if r.random()<.3: o+=rect(wx-4,wy+24,28,3,"#8a6a50")+"".join(el(wx+k*7,wy+22,4,4,r.choice(("#3f9a4d","#e8506a","#4aa85a"))) for k in range(4))
    if r.random()<.5: tx=x+r.uniform(4,max(5,w-32)); o+=path(f"M{tx:.1f} {y-24:.1f} h26 l-3 18 h-20Z","#2f7fd0",'stroke="#1b4f8a" stroke-width="1.2"')+el(tx+13,y-24,14,3.4,"#5aa3e8",'stroke="#1b4f8a" stroke-width="1"')
    return o
def mural(x,w,nome,cor,ps=None,boca="gaucho",olho="aberto",e=1.24):
    o=f'<g transform="translate({x} 292)">'+el(0,-4,82,80,cor,'opacity=".95"')+el(0,-4,68,66,tom(cor,1.35),'opacity=".55" filter="url(#bl)"')
    r=random.Random(x)
    for _ in range(26): a=r.uniform(0,6.28); R=r.uniform(76,98); o+=el(math.cos(a)*R,-4+math.sin(a)*R*.86,r.uniform(1,5),r.uniform(1,5),cor,'opacity=".85"')
    o+=f'<g transform="scale({e})">'
    q=ps or frente(boca=boca,olho=olho,br=[((-30,-70),(-26,-50)),((30,-70),(26,-50))])
    o+=f'<svg x="-80" y="-68" width="160" height="122" viewBox="-80 -190 160 122" overflow="hidden">{figura(w,q)}</svg></g>'
    return o+txt(0,82,nome,21,"#ffe14a",f'stroke="{INK}" stroke-width="5" paint-order="stroke"')+"</g>"
def palmeira(x,y,h):
    o=path(f"M{x-6} {y} Q{x+16} {y-h/2} {x+24} {y-h} L{x+32} {y-h} Q{x+27} {y-h/2} {x+8} {y}Z","url(#tro)",'stroke="#5a3f28" stroke-width="1.2"'); tx,ty=x+28,y-h
    for a in(-175,-150,-122,-95,-65,-35,-8,14):
        q=math.radians(a); L=82; ex,ey=tx+math.cos(q)*L,ty+math.sin(q)*L*.75+34; mx,my=tx+math.cos(q)*L*.55,ty+math.sin(q)*L*.95-6
        o+=path(f"M{tx} {ty} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f} Q{mx:.0f} {my+20:.0f} {tx} {ty+5}Z",tom("#3aa052",.8+(a%7)*.07),'stroke="#1f6a38" stroke-width="1"')
    return o+el(tx-5,ty+6,5,6,"#8a5a2c")+el(tx+5,ty+7,5,6,"#7a4e26")
def mundo(WW=WW,est=4010,palmas=((2760,220),(3090,250),(3420,230),(3760,255)),quiosques=((2900,"ÁGUA DE COCO"),(3540,"MATE GELADO")),extra=""):
    r=random.Random(5); d=grad("vid","#3f6a94","#9fd0ea")+grad("par","#2b8fe0","#1660b4")+grad("pis","#2f7fe0","#1c55b4")+grad("tro","#a9784a","#7a5230",1)+grad("rua","#8d8893","#625e6b")+grad("are","#fbe6b4","#e9c98a")+defs(); o=""
    x=-20
    while x<1480: w=r.randint(70,112); y=r.randint(128,172); o+=casa(x,y,w,120,r.choice(PAINT),r); x+=w+2
    o+=rect(0,205,1480,182,"url(#par)")+rect(0,200,1480,8,"#cfe8fb",'stroke="#5f94c4"')+rect(0,352,1480,35,"#0f4488",'opacity=".6"')
    for k in range(0,1480,110): o+=lin([(k,208),(k,386)],"#0e4a8e",1.2,'opacity=".45"')
    for x0,c in((60,"#ff7a2f"),(330,"#ff4fa0"),(1130,"#ffd23a"),(1320,"#4be08a")):
        for _ in range(9): a=x0+r.uniform(-90,90); b=r.uniform(235,340); o+=path(f"M{a:.0f} {b:.0f} q{r.uniform(20,60):.0f} {r.uniform(-50,-10):.0f} {r.uniform(40,90):.0f} {r.uniform(-10,20):.0f} q-30 30 -80 10Z",c,f'opacity="{r.uniform(.35,.8):.2f}"')
    o+=txt(230,280,"FAVELA",62,"#ffe14a",f'stroke="{INK}" stroke-width="10" paint-order="stroke"')+txt(230,328,"É CULTURA",38,"#fff",f'stroke="{INK}" stroke-width="8" paint-order="stroke"')
    o+=mural(505,"gaucho","RONALDIM","#ff5b9a")+mural(705,"fenomeno","RONALDÃO","#2fc795",boca="janela")+mural(915,"neyrio","NEYRIO","#8f5be8",ps=comemora("neyrio",1))
    o+=txt(1200,282,"DA QUEBRADA",36,"#ff8fd0",f'stroke="{INK}" stroke-width="7" paint-order="stroke"')+txt(1200,326,"PRO MUNDO",36,"#8cf0ff",f'stroke="{INK}" stroke-width="7" paint-order="stroke"')
    o+=rect(0,386,1482,WH_,"url(#pis)")+lin([(0,402),(1480,402)],"#f0463c",5)+lin([(0,526),(1480,526)],"#f0463c",5)+el(760,462,130,38,"none",'stroke="#ffe14a" stroke-width="4"')+"".join(lin([(k,402),(k-64,526)],"#f0463c",5) for k in(240,820,1400))
    # ladeira
    for fila,(alt,hh) in enumerate(((118,130),(36,110))):
        x=1484-fila*20
        while x<2640: w=r.randint(66,98); y=min(gy(x),gy(x+w))-alt-r.randint(0,26)-(28 if fila else 0); o+=casa(max(x,1484),y,w,gy(x+w)-y,r.choice(PAINT),r); x+=w+1
    P=[(k,gy(k)) for k in range(1480,2701,10)]
    o+=path("M"+" L".join(f"{a} {b-14:.1f}" for a,b in P)+f" L2700 {WH_} L1480 {WH_}Z","#d0c8bb",'stroke="#7d736a"')+path("M"+" L".join(f"{a} {b:.1f}" for a,b in P)+f" L2700 {WH_} L1480 {WH_}Z","url(#rua)")
    for k in range(1486,2690,26):
        for j in range(0,150,17): o+=rect(k+(j//17%2)*12,gy(k)+6+j,21,12,tom("#8f8a96",r.uniform(.85,1.12)),'rx="4" opacity=".7"')
    for k in(1620,2060,2480):
        o+=rect(k,gy(k)-215,7,212,"#6a5648",f'stroke="{INK}" stroke-width="1"')
        if k<2400: o+="".join(path(f"M{k+3} {gy(k)-208+j*9:.0f} Q{k+220} {(gy(k)+gy(k+430))/2-170+j*9:.0f} {k+430} {gy(k+430)-208+j*9:.0f}","none",f'stroke="{INK}" stroke-width="1.3"') for j in range(3))
    # Copacabana
    g=gy(3000); o+=path(f"M2690 {g-100} Q3300 {g-112} {WW} {g-100} V{g} H2690Z","url(#are)")+path(f"M2690 {g-101} Q3300 {g-113} {WW} {g-101}","none",'stroke="#fff" stroke-width="5" opacity=".9"')
    for k in range(2780,WW,112):
        c=r.choice(("#f0463c","#ffc52e","#2fa6d8","#ff6fa8","#3fb868")); y=g-52+r.randint(-14,14); o+=el(k+6,y+30,26,4,"#b98f55",'opacity=".5"')+lin([(k,y),(k+5,y+30)],"#8a6a50",2.4)+path(f"M{k-31} {y+3} Q{k} {y-34} {k+31} {y+3} Q{k+15} {y-4} {k} {y+3} Q{k-15} {y-4} {k-31} {y+3}Z",c,f'stroke="{tom(c,.6)}"')+path(f"M{k-10} {y} Q{k} {y-36} {k+10} {y} Z","#fff",'opacity=".85"')
    o+=rect(2690,g-8,WW,10,"#d9cfbd",'stroke="#8d8272" stroke-width="1"')+f'<clipPath id="cal"><rect x="2690" y="{g+2}" width="{WW}" height="400"/></clipPath><g clip-path="url(#cal)">'+rect(2690,g,WW,400,"#f1ebdd")
    for j in range(9):
        y=g+16+j*30; D=f"M2680 {y}"
        for k in range(2680,WW+80,80): D+=f" q20 -17 40 0 t40 0"
        o+=path(D,"none",'stroke="#2b2731" stroke-width="14"')
    o+="</g>"+rect(2690,g+2,WW,10,"#000",'opacity=".12"')
    o+=extra
    for k,h in palmas: o+=palmeira(k,g-2,h)
    def quiosque(x,s): return rect(x,g-92,140,88,"#fbf6ec",'stroke="#8d8272" stroke-width="1.5"')+rect(x+10,g-74,120,40,"#4a3540")+"".join(el(x+22+k*16,g-40,8,8,r.choice(("#5cb85a","#f5b52e","#e8503f")),'stroke="#33222a" stroke-width=".8"') for k in range(7))+path(f"M{x-16} {g-90} H{x+156} L{x+134} {g-122} H{x+6}Z","#1f93b4",'stroke="#125a70" stroke-width="1.5"')+txt(x+70,g-100,s,14,"#fff")
    o+="".join(quiosque(*q) for q in quiosques)
    o+=path(f"M1474 386 h12 v{WH_-386} h-12Z","#d0c8bb",'stroke="#7d736a"')+path(f"M2682 {g-8} h14 v400 h-14Z","#d9cfbd",'stroke="#8d8272"')
    # estação do bondinho
    o+=f'<g transform="translate({est-4010} 0)">'+rect(4010,g-32,330,34,"#c9ced6",'stroke="#6f7784" stroke-width="1.5"')+"".join(rect(a,g-250,12,220,"#dfe4ea",'stroke="#6f7784"') for a in(4030,4300))+path(f"M3990 {g-248} L4170 {g-290} L4350 {g-248}Z","#f7c21e",f'stroke="{INK}" stroke-width="2"')+rect(4060,g-246,230,28,"#0f7a48",'rx="4"')+txt(4175,g-226,"BONDINHO → MARACANÃ",15,"#fff")+"</g>"
    return d,o
def cidade():   # sobrevoo: Cristo perto, cidade embaixo e o estádio chegando
    r=random.Random(9); d=grad("m1","#3f8a63","#7fb795")+grad("vid","#3f6a94","#9fd0ea")+grad("tet","#ffffff","#c5cdd6")+CDEF; o=path("M-20 560 C260 520 420 380 520 305 Q560 285 600 305 C720 390 860 520 1150 560 V900 H-20Z","url(#m1)")
    o+='<clipPath id="c2"><path d="M-20 560 C260 520 420 380 520 305 Q560 285 600 305 C720 390 860 520 1150 560 V900 H-20Z"/></clipPath><g clip-path="url(#c2)">'+"".join(el(r.uniform(0,1150),r.uniform(300,620),r.uniform(9,20),r.uniform(7,13),tom("#3f8a55",r.choice((.8,.92,1.08,1.16))),'opacity=".7"') for _ in range(700))+"</g>"+cristo(560,306,1.9)
    for fila in range(4):
        x=-20+fila*13
        while x<2500: w=r.randint(34,66); h=r.randint(30,105); y=560+fila*62-h; o+=casa(x,y,w,h+90,tom(r.choice(PAINT),1.12+.1*(3-fila)),r); x+=w+r.randint(0,8)
    X,Y=1950,560   # Maracanã por fora
    o+=el(X,Y+66,390,110,"#5c7a54")+path(f"M{X-350} {Y-20} L{X-330} {Y+60} Q{X} {Y+170} {X+330} {Y+60} L{X+350} {Y-20}Z","#e8e2d4",'stroke="#8d8272" stroke-width="2"')
    for k in range(-15,16): a=k/16; o+=lin([(X+350*a,Y+66*math.sqrt(1-a*a)-14),(X+331*a,Y+60+54*(1-a*a))],"#a89f8e",5)
    o+=el(X,Y-20,352,96,"url(#tet)",'stroke="#8993a0" stroke-width="2"')+el(X,Y-14,205,50,"#2f66c4",'stroke="#8993a0" stroke-width="2"')+el(X,Y-8,150,33,"#3fae4c")+el(X,Y-8,32,8,"none",'stroke="#fff" stroke-width="2"')+lin([(X,Y-41),(X,Y+25)],"#fff",2)
    for k in range(48): a=k*math.pi/24; o+=lin([(X+math.cos(a)*207,Y-14+math.sin(a)*51),(X+math.cos(a)*350,Y-20+math.sin(a)*95)],"#a9b3bf",1.3)
    return d,o
def fachada():  # anel de concreto que passa pela câmera e revela o campo
    d=grad("fa","#f3eee2","#bfb6a4")+grad("te","#ffffff","#b9c4d0"); o=rect(0,0,960,760,"url(#fa)")+path("M0 0 H960 V120 Q480 190 0 120Z","url(#te)",'stroke="#8993a0" stroke-width="3"')+"".join(lin([(k,0),(480+(k-480)*.92,146-((k-480)/480)**2*26)],"#a3afbd",2.4) for k in range(0,961,60))
    for k in range(30,960,120): o+=path(f"M{k} 220 h70 v300 q-35 26 -70 0Z","#5d7fb8",'stroke="#8d8272" stroke-width="3"')+"".join(el(k+12+(j%4)*15,470+(j//4)*17,8,10,("#ffd21f","#2fae5a","#f4f4f4","#2f66d0")[j%4]) for j in range(8))
    return d,o+rect(0,560,960,70,"#0f7a48")+txt(480,610,"BEM-VINDO AO MARACANÃ",40,"#ffe14a")
def estadio():
    r=random.Random(12); d=grad("gr","#58bf57","#2f8f3c")+grad("te","#f7fafc","#a9b6c4")+defs(); o=path("M0 0 H1300 V150 Q650 60 0 150Z","url(#te)",'stroke="#7f8c9a" stroke-width="2"')
    o="".join((rect(0,100,1300,270,"#2a4f9c"),))+o+"".join(lin([(k,0),(650+(k-650)*.86,105+((k-650)/650)**2*45)],"#8b99a8",2) for k in range(0,1301,65))
    for j in range(13):
        for i in range(108): 
            x=i*12.2+(j%2)*6+r.uniform(-1.5,1.5); y=140+j*15.5+((x-650)/650)**2*14*(1-j/13)+r.uniform(-2,2); c=r.choice(("#ffd21f","#ffd21f","#2fae5a","#f4f4f4","#2f66d0")); p=r.choice(("#7a4a33","#c98d62","#e7b48e","#4f3124")); o+=rect(x-5,y+3,10,12,c,'rx="4"')+el(x,y,4,4.6,p)
            if r.random()<.14: o+=lin([(x-4,y+6),(x-7,y-6)],p,2.4)+lin([(x+4,y+6),(x+7,y-6)],p,2.4)
    for x,c in((250,"#0f8a4a"),(650,"#ffd21f"),(1040,"#0f8a4a")): o+=path(f"M{x-75} 205 q37 -12 75 0 t75 0 v44 q-37 12 -75 0 t-75 0Z",c,'stroke="#00000055"')
    o+=txt(250,235,"VAI, CRAQUE!",18,"#fff")+txt(650,235,"É GOOOL",22,"#0f6a3a")+txt(1040,235,"MARACA",22,"#fff")
    o+=rect(0,345,1300,34,"#12305e")+"".join(txt(110+k*216,369,s,17,c) for k,(s,c) in enumerate((("GUARANÁ TUPÃ","#ffe14a"),("PADARIA DO ZÉ","#fff"),("CHINELOS DO TONHO","#8cf0ff"),("TV PELADA","#7dea6e"),("GUARANÁ TUPÃ","#ffe14a"),("PADARIA DO ZÉ","#fff"))))
    o+=rect(0,379,1300,170,"url(#gr)")+"".join(path(f"M{k} 379 h70 l{(k-650)*.12+8:.0f} 170 h-86Z","#fff",'opacity=".09"') for k in range(0,1300,140))+lin([(0,398),(1300,398)],"#fff",3)+el(650,470,150,38,"none",'stroke="#fff" stroke-width="3"')
    return d,o
FIL='<filter id="bl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.2"/></filter><filter id="bl2" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>'
def raster(nome,w,h,d,o,k=K):
    os.makedirs(CAM,exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        f=os.path.join(t,"a.html"); png=os.path.join(t,"a.png")
        open(f,"w",encoding="utf-8").write(f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;overflow:hidden;background:transparent}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="display:block"><defs>{FIL+d}</defs>{o}</svg>')
        subprocess.run([NAV[0],"--headless=new","--disable-gpu","--no-first-run","--hide-scrollbars","--default-background-color=00000000",f"--force-device-scale-factor={k}",f"--window-size={w},{h+200}",f"--user-data-dir={os.path.join(t,'p')}",f"--screenshot={png}","file:///"+f.replace("\\","/")],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90,check=True)
        im=Image.open(png).convert("RGBA").crop((0,0,round(w*k),round(h*k))); im.save(os.path.join(CAM,nome+".png"))
    return nome,im.size
def nuca(w):
    st=f'stroke="{INK}" stroke-width="1.6"'; P=f"url(#p_{w})"
    return el(-29,3,6,10,P,st)+el(29,3,6,10,P,st)+path("M-28 -12 C-29 14 -22 34 -12 38 H12 C22 34 29 14 28 -12Z",P,st)+path("M-29 4 C-34 -32 -20 -45 0 -45 C20 -45 34 -32 29 4 Q24 20 15 22 Q0 27 -15 22 Q-24 20 -29 4Z",f"url(#h_{w})",st)
CEL=(200,250)   # célula das figuras, pé em (100,236)
def folha(lst):
    o=""
    for i,(w,p) in enumerate(lst):
        g=figura(w,p) if not p.get("costas") else figura(w,p).replace(cabeca(w,"aberto","sorriso"),nuca(w))
        o+=f'<g transform="translate({i%8*200+100} {i//8*250+236})">{g}</g>'
    return 1600,(len(lst)+7)//8*250,defs(),o
CRAQ=("neyrio","penaldo","vini","rolandi")
def arte():
    fest=[(w,comemora(w,i)) for w in CRAQ for i in range(8)]
    corre=[("neyrio",corrida(i/10)) for i in range(10)]+[("neyrio",PARADO),("rua1",PARADO),("rua2",PARADO)]
    cab=f'<g transform="translate(0 2) scale(.52)">{cabeca("neyrio","aberto","sorriso")}</g>'
    T=[("ceu",960,540,*ceu(),K),("longe",1640,620,*longe(),K),("mundo",WW,WH_,*mundo(),K),("cidade",2500,900,*cidade(),K),("fachada",960,760,*fachada(),K),("estadio",1300,540,*estadio(),K),("fest",*folha(fest),2*K),("corre",*folha(corre),K),
       ("bond",140,130,BDEF+defs(),f'<g transform="translate(70 80)">{bondinho(1.1,cab)}</g>',K*1.7),("bondv",140,130,BDEF,f'<g transform="translate(70 80)">{bondinho(1.1)}</g>',K*1.7),("bondp",70,65,BDEF,f'<g transform="translate(35 40)">{bondinho(.42)}</g>',K)]
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(lambda a:raster(*a),T): print(*r,flush=True)

# ===================================================== vídeo
FPS=30; VEL=335; X0=170; XB=4120; T1=(XB-X0)/VEL; TS=T1+.5; TV=TS+1.7; TF=TV+5.2; TE=TF+1.3; TD=TE+2.0; TC=2.7; FIM=TD+4*TC+.6
FOES=[(1130,"rua1",11),(2350,"rua2",12),(3330,"rua1",11)]; NOMES=("NEYRIO","CRISTIANO PENALDO","VINICIUS VÉIO","ROLANDI")
_c={}
def L(n):
    if n not in _c: _c[n]=Image.open(os.path.join(CAM,n+".png"))
    return _c[n]
def cel(n,i,k,esc=1):
    c=(n,i,esc)
    if c not in _c:
        w,h=round(200*k),round(250*k); im=L(n).crop((i%8*w,i//8*h,i%8*w+w,i//8*h+h)); _c[c]=im if esc==1 else im.resize((round(w*esc),round(h*esc)),Image.LANCZOS)
    return _c[c]
def cola(img,spr,x,y):   # canto em pixels, aceita fora da tela
    x,y=round(x),round(y); a,b=max(0,-x),max(0,-y); c,d=min(spr.width,1280-x),min(spr.height,720-y)
    if c>a and d>b: img.alpha_composite(spr.crop((a,b,c,d)),(x+a,y+b))
def camada(img,n,cx,cy=0): cola(img,L(n),-cx*K,-cy*K)
def fonte(t):
    from PIL import ImageFont
    if ("f",t) not in _c: _c["f",t]=ImageFont.truetype(r"C:\Windows\Fonts\ariblk.ttf",t)
    return _c["f",t]
def letra(img,x,y,s,t,cor="#ffe14a"):
    from PIL import ImageDraw
    ImageDraw.Draw(img).text((x,y),s,font=fonte(t),fill=cor,anchor="mm",stroke_width=max(2,t//11),stroke_fill=INK)
def bola(img,x,y,rot):
    if "bola" not in _c:
        from PIL import ImageDraw
        b=Image.new("RGBA",(96,96)); d=ImageDraw.Draw(b); d.ellipse([3,3,92,92],fill="#fbfbf7",outline=INK,width=6); pt=lambda r,a:(48+math.cos(a)*r,48+math.sin(a)*r)
        d.polygon([pt(17,k*1.2566-1.57) for k in range(5)],fill=INK)
        for k in range(5): a=k*1.2566-1.57; d.line([pt(17,a),pt(32,a)],fill=INK,width=5); d.polygon([pt(30,a),pt(41,a-.3),pt(44,a),pt(41,a+.3)],fill=INK)
        _c["bola"]=b
    s=_c["bola"].rotate(-rot).resize((28,28),Image.LANCZOS); cola(img,s,x-14,y-14)
def sombra(img,x,y,w=62,h=13):
    if ("s",w) not in _c:
        from PIL import ImageDraw
        q=Image.new("RGBA",(w*4,h*4)); ImageDraw.Draw(q).ellipse([0,0,w*4-1,h*4-1],fill=(15,15,40,90)); _c["s",w]=q.resize((w,h),Image.LANCZOS)
    cola(img,_c["s",w],x-w/2,y-h/2)
suave=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
def hud(img,pts):
    from PIL import ImageDraw
    d=ImageDraw.Draw(img); d.rounded_rectangle([18,16,232,54],10,fill="#101c3cdd",outline="#ffffff",width=2)
    for k in range(3): x=34+k*30; d.ellipse([x,25,x+13,38],fill="#f0324b"); d.ellipse([x+11,25,x+24,38],fill="#f0324b"); d.polygon([(x+1,34),(x+23,34),(x+12,47)],fill="#f0324b")
    d.text((174,35),f"{pts:05d}",font=fonte(20),fill="#fff",anchor="mm"); d.rounded_rectangle([1176,16,1262,48],8,fill="#0b8a4add"); d.text((1219,32),"TVP",font=fonte(18),fill="#ffe14a",anchor="mm")
def quadro(i):
    t=i/FPS; img=L("ceu").copy(); balanco=math.sin(t*2.1)*5; pts=0
    if t<TV:   # percurso + embarque
        hx=min(XB,X0+VEL*t); cx=max(0,min(WW-960,hx-300)); sobe=suave((t-TS)/1.7); cy=gy(hx)-400-max(0,sobe)*330; pe=lambda x:gy(x)+58
        camada(img,"longe",cx*.16,cy*.05)
        cola(img,L("bondp"),((925+183*(.5+.5*math.sin(t*.35-1)))-35-cx*.16)*K,(252-124*(.5+.5*math.sin(t*.35-1))**1.25-12-cy*.05)*K)
        camada(img,"mundo",cx,cy); bx,by=None,None; g=gy(3000)
        for fx,w,q in FOES:
            th=(fx-250-X0)/VEL; hit=th+.24; u=t-hit
            if u<0: X,Y=fx,pe(fx); sombra(img,(X-cx)*K,(Y-cy)*K); cola(img,cel("corre",q,K).transpose(Image.FLIP_LEFT_RIGHT),(X-cx-100)*K,(Y-cy-236)*K)
            elif u<.9:
                pts+=500; X=fx+u*420; Y=pe(X)-70-math.sin(u/.9*math.pi)*170; s=cel("corre",q,K).crop((60,60,220,330)).rotate(-u*620,expand=True,resample=Image.BICUBIC); cola(img,s,(X-cx)*K-s.width/2,(Y-cy)*K-s.height/2)
                if u<.55: letra(img,(fx-cx+40)*K,(pe(fx)-cy-190-u*40)*K,"TOMA!",44)
            else: pts+=500
            if 0<=t-th<.62:
                v=(t-th)/.24; ini=X0+VEL*th+34
                if v<1: bx=ini+(fx-ini)*v; by=pe(bx)-10-52*v
                else: v=(t-hit)/.38; bx=fx+(hx+34-fx)*v; by=pe(bx)-62+52*v-math.sin(v*math.pi)*60
        e=suave((t-TS+.0)/1.7); BX,BY=4170+e*120,g-110-e*330
        dentro=t>=TS-.02
        if not dentro or t<TS: 
            s=suave((t-T1)/.5) if t>T1 else 0; Y=pe(hx)-math.sin(s*math.pi)*70-s*40
            q=int((min(t,T1)*VEL/158)%1*10); 
            if t<T1: sombra(img,(hx-cx)*K,(pe(hx)-cy)*K)
            cola(img,cel("corre",q if t<T1 else 7,K),(hx+s*50-cx-100)*K,(Y-cy-236)*K)
            if bx is None: st=(t*VEL/79)%1; bx=hx+38+16*math.sin(st*math.pi); by=pe(bx)-10
            if t<T1: bola(img,(bx-cx)*K,(by-cy)*K,t*700)
        if t>TV-.45: nuv(img,(t-TV+.45)/.9)
        cabine(img,(BX-cx)*K,(BY-cy)*K,balanco,dentro)
    elif t<TF+.65:   # sobrevoo
        u=(t-TV)/(TF+.65-TV); cx=suave(u)*1500; cy=20+suave((u-.55)/.45)*180
        camada(img,"cidade",cx,cy); d=suave((u-.72)/.28); from PIL import ImageDraw
        v=suave((t-TV)/1.3); x,y=1000-360*v,386+44*v+12*math.sin((t-TV)*1.3)-d*30
        if t<TV+.45: nuv(img,.5+(t-TV)/.9)
        ImageDraw.Draw(img).line([(-10,y-215),(x,y-103),(1290,y-60)],fill="#2c3340",width=4); cabine(img,x,y,balanco,True)
        if t>TF: camada(img,"fachada",0,-540+(t-TF)/.65*650)
        pts=1500
    elif t<TD:   # entra no Maracanã por cima, sem corte escuro
        u=t-TF-.65; camada(img,"estadio",170,-150*(1-suave(u/1.0))); y=-60+min(1,suave(u/1.1))*350; ps=suave((u-1.25)/.45); fora=u>=1.25
        cabine(img,640,y-max(0,u-1.6)*260,balanco,not fora)
        if fora: Y=(y+60)+(470*K-y-60)*ps**1.6; sombra(img,640,470*K); cola(img,cel("corre",7 if ps<.95 else 10,K),640-100*K,Y-236*K)
        if u>1.75: letra(img,640,150,"MARACANÃ",int(40+50*suave((u-1.75)/.25)))
        if u<.75: camada(img,"fachada",0,110+u/.75*650)
        pts=1500
    else:   # fase completa: cada craque com a sua comemoração
        k=min(3,int((t-TD)/TC)); v=t-TD-k*TC; pts=5000; camada(img,"estadio",60+k*70+v*8)
        w=CRAQ[k]; q=int(v*9)%8
        if w=="penaldo": q=0 if v<.3 else 1 if v<.5 else 2 if v<.7 else 3 if v<.88 else 4
        if w=="vini": q=int(v*11)%8
        flu=-abs(math.sin(v*9))*8 if w=="vini" else 0; ent=suave(v/.18); tre=math.sin(v*90)*9*max(0,1.25-v) if w=="penaldo" and v>.88 else 0
        sombra(img,640,655,240,34); cola(img,cel("fest",k*8+q,2*K,1.02),640-100*K*2*1.02+(1-ent)*-900,655+flu+tre-236*K*2*1.02)
        r=random.Random(5)
        for n in range(110):
            from PIL import ImageDraw
            a,b=r.uniform(0,1280),r.uniform(-720,720); y=(b+(t-TD)*r.uniform(150,300))%760-20; x=a+math.sin(t*3+n)*14; ImageDraw.Draw(img).rectangle([x,y,x+8,y+5+4*math.sin(t*9+n)+4],fill=r.choice(("#ffd21f","#2fae5a","#2f66d0","#ff5b9a","#ffffff")))
        if w=="penaldo" and v>.88: letra(img,930,250+tre,"SIIIIU!",int(60+60*suave((v-.88)/.15)))
        letra(img,250,150,"GOOOL!" if k==0 else "FASE",54 if k==0 else 40,"#ffffff") if k==0 else None
        letra(img,640,690,NOMES[k],36)
    hud(img,pts); return img.convert("RGB")
def cabine(img,x,y,ang,gente):
    n="bond" if gente else "bondp2"
    if n=="bondp2" and n not in _c: _c[n]=L("bondv")
    s=L("bond") if gente else L("bondv"); s=s.rotate(ang*.5,resample=Image.BICUBIC,center=(s.width/2,20)); cola(img,s,x-s.width/2,y-s.height*.6)
def nuv(img,u):   # nuvens brancas cobrindo a passagem (u: 0 -> 1, cobre tudo em .5)
    from PIL import ImageDraw,ImageFilter
    c=("nuv",)
    if c not in _c:
        q=Image.new("RGBA",(3000,900),(255,255,255,0)); d=ImageDraw.Draw(q); r=random.Random(3); d.rectangle([620,0,2380,900],fill="#ffffff")
        for _ in range(110): x=r.choice((r.uniform(330,760),r.uniform(2240,2670))); y=r.uniform(0,900); a=r.uniform(70,170); d.ellipse([x-a,y-a*.7,x+a,y+a*.7],fill="#ffffff")
        q=q.filter(ImageFilter.GaussianBlur(14))
        for _ in range(60):
            e=Image.new("L",(420,300)); ImageDraw.Draw(e).ellipse([40,40,380,260],fill=150); e=e.filter(ImageFilter.GaussianBlur(16)); o=(round(r.uniform(450,2150)),round(r.uniform(-80,720)))
            q.paste("#bcdcf2",(o[0],o[1]+34),e); q.paste("#ffffff",o,e.point(lambda v:min(255,int(v*1.7))))
        _c[c]=q
    cola(img,_c[c],1280-u*4280,-90)
def bruto(i): return quadro(i).tobytes()
def video():
    from multiprocessing import Pool
    ff=shutil.which("ffmpeg") or r"D:\msys2\ucrt64\bin\ffmpeg.exe"
    p=subprocess.Popen([ff,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-crf","19","-movflags","+faststart",os.path.join(OUT,"brasil-hd.mp4")],stdin=subprocess.PIPE)
    with Pool(5) as po:
        for b in po.imap(bruto,range(int(FIM*FPS)),chunksize=6): p.stdin.write(b)
    p.stdin.close(); print("ffmpeg",p.wait(),"duração",round(FIM,1))
if __name__=="__main__":
    if "arte" in sys.argv: arte()
    if "video" in sys.argv: video()
    if "quadros" in sys.argv:
        for n,t in (("1-quadra",.9),("2-ladeira",5.6),("3-copacabana",9.4),("4-bondinho",TV+1.7),("5-maracana",TE+1.6),("6-neyrio",TD+1.5),("7-penaldo",TD+TC+1.6),("8-vini",TD+2*TC+1.3),("9-rolandi",TD+3*TC+1.3)): quadro(int(t*FPS)).save(os.path.join(OUT,n+".png"))
