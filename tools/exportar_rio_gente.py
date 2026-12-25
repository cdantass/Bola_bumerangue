"""Exporta o povo do Rio para assets/personagens (células de 128x120, como as outras folhas).

  rio_quadra1..6.png, rio_ladeira1..5.png, rio_praia1..14.png   adversários, todos diferentes
      (folha da rua + linha 6: EMBAIXADA na quadra, SKATE na ladeira)
  rio_crianca1..5.png   filhos das famílias da praia (folha da rua + linha 6: ACENO)
  rio_povo.png          figurantes: uma linha por pessoa, 8 quadros andando + 4 parada (ordem em POVO)
  rio_itens.png         pranchas (linha 0) e polícia de quadriciclo (linha 1)
Uso:  python tools/exportar_rio_gente.py
"""
import math
import os

from PIL import Image, ImageDraw

import exportar_assets as ea

INK = ea.px["INK"]
A, sh, pose = ea.px["A"], ea.px["sh"], ea.pose

# ------------------------------------------------------------------ tipos de corpo
CABELOS = '''elif st in("rabo","trancas","faixa","viseira","bob"):
        if st=="rabo": d.ellipse([1,9,10,24],fill=h)
        if st=="bob": d.rectangle([6,10,12,24],fill=h)
        if st=="trancas":
            for k in range(3): d.line([5+k*3,12,3+k*3,30],fill=h,width=2); d.point((4+k*3,24),fill=A((255,210,60)))
        d.chord([7,3,25,20],180,350,fill=h); d.rectangle([7,10,10,15],fill=h)
        if st in("faixa","viseira"): d.rectangle([8,9,25,11],fill=A(L.get("cap",(240,70,70))))
        if st=="viseira": d.rectangle([22,10,31,12],fill=A(L.get("cap",(240,70,70))))
    elif st=="bone":'''


def corpo(*trocas):
    """Carrega o px.py com outras proporções: o boneco continua com o mesmo traço."""
    fonte = open(os.path.join(ea.REF, "px.py"), encoding="utf-8").read().split("SKY,FAR,MID,WORLD=")[0]
    for a, b in (('elif st=="bone":', CABELOS), *trocas):
        assert a in fonte, a
        fonte = fonte.replace(a, b, 1)
    ns = {"__name__": "px"}
    exec(compile(fonte, "px.py", "exec"), ns)
    return ns


TRONCO = 'tor=[(chest[0]-9,chest[1]+1),(chest[0]+8,chest[1]+1),(hip[0]+6,hip[1]+1),(hip[0]-6,hip[1]+1)]'
OMBRO = 'd.ellipse([chest[0]-9,chest[1]-3,chest[0]+8,chest[1]+7],fill=A(base))'
CINTURA = '[(hip[0]-7,hip[1]-3),(hip[0]+7,hip[1]-3),(hip[0]+7,hip[1]+4),(hip[0]-7,hip[1]+4)]'
CORPOS = {
    "normal": corpo(),
    "alto": corpo(("T,S=15,15", "T,S=17,17"), ('V(180-pose["lean"],19)', 'V(180-pose["lean"],21)'), ("V(a,11)", "V(a,12)"), ("V(a+el,10)", "V(a+el,11)")),
    "baixo": corpo(("T,S=15,15", "T,S=12,12"), ('V(180-pose["lean"],19)', 'V(180-pose["lean"],17)')),
    "gordo": corpo(("T,S=15,15", "T,S=13,13"), (TRONCO, 'tor=[(chest[0]-10,chest[1]+1),(chest[0]+9,chest[1]+1),(chest[0]+15,chest[1]+11),(hip[0]+12,hip[1]+1),(hip[0]-9,hip[1]+1),(chest[0]-11,chest[1]+10)]'),
                   (OMBRO, OMBRO.replace("-9", "-11").replace("+8", "+10")), (CINTURA, '[(hip[0]-9,hip[1]-2),(hip[0]+11,hip[1]-2),(hip[0]+9,hip[1]+4),(hip[0]-8,hip[1]+4)]')),
    "crianca": corpo(("T,S=15,15", "T,S=9,9"), ('V(180-pose["lean"],19)', 'V(180-pose["lean"],13)'), ("V(a,11)", "V(a,8)"), ("V(a+el,10)", "V(a+el,7)"),
                     (TRONCO, TRONCO.replace("-9", "-7").replace("+8", "+6").replace("+6,hip", "+5,hip")), (OMBRO, OMBRO.replace("-9", "-7").replace("+8", "+6")),
                     (CINTURA, '[(hip[0]-5,hip[1]-3),(hip[0]+5,hip[1]-3),(hip[0]+5,hip[1]+3),(hip[0]-5,hip[1]+3)]')),
}
MEDIDA = {"normal": (15, 19), "alto": (17, 21), "baixo": (12, 17), "gordo": (13, 19), "crianca": (9, 13)}  # perna, tronco

P1, P2, P3, P4, P5 = (244, 200, 170), (222, 164, 122), (184, 124, 86), (136, 88, 60), (92, 58, 44)   # peles
PRETO, CASTANHO, LOIRO, RUIVO, GRISALHO = (26, 20, 22), (84, 52, 34), (236, 196, 100), (190, 84, 40), (214, 214, 220)


def L(skin, hair, style, top, shirt, short, foot="descalco", tipo="normal", **k):
    return dict(dict(skin=skin, hair=hair, style=style, top=top, shirt=shirt, short=short, foot=foot, boca="sorriso", tipo=tipo), **k)


def fig(l, p, face="normal"):
    im = ea.na_celula(CORPOS[l["tipo"]]["body"](l, p, face), 46, ea.px["FEET"])
    return l["extra"](im, l, p) if "extra" in l else im


def ancoras(l, p):
    """Quadril, peito e mãos na célula, com a mesma conta do px.body."""
    V, (perna, tronco) = ea.px["V"], MEDIDA[l["tipo"]]
    baixo = max(V(a, perna)[1] + V(a - b, perna)[1] for a, b in p["legs"])
    q = (64, 20 + 88 - baixo - p["air"])
    t = V(180 - p["lean"], tronco)
    c, m = (q[0] + t[0], q[1] + t[1]), []
    for a, e in p["arms"]:
        u, v = V(a, 11), V(a + e, 10)
        m.append((c[0] + 1 + u[0] + v[0], c[1] + 3 + u[1] + v[1]))
    return q, c, m


def camada(im, fn):
    c = Image.new("RGBA", im.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(c))
    im.alpha_composite(ea.px["outline"](c))
    return im


def rua(l):
    px = CORPOS["normal"]
    f = lambda p, face="normal": fig(l, p, face)
    return {
        "parado": [f(px["idle_pose"](i / 6)) for i in range(6)],
        "andar": [f(px["walk_pose"](i / 8)) for i in range(8)],
        "corrida": [f(px["run_pose"](i / 10)) for i in range(10)],
        "chute": [f(px["kick_pose"](i / 5), "esforco") for i in range(6)],
        "dor": [ea.assentar(f(p, "dor")) for p in ea.DOR],
        "queda": [ea.girar(f(px["fall_pose"](0), "dor"), a) for a in (15, 40, 65, 82)],
    }


# ------------------------------------------------------------------ linhas especiais
def embaixada(i):
    """Um joelho sobe de cada vez enquanto a bola quica no ar (a bola é do jogo)."""
    s = math.sin(2 * math.pi * i / 8)
    a, b = max(0, s), max(0, -s)
    return pose(-3, [(10 + 58 * a, 14 + 70 * a), (-8 + 66 * b, 10 + 76 * b)], [(62 + 18 * s, 10), (-62 + 18 * s, -10)])


def skate(l, i):
    b = math.sin(2 * math.pi * i / 4)
    im = fig(l, pose(22 + 3 * b, [(46, 84), (-12, 46)], [(80 + 8 * b, 6), (-96 + 8 * b, -6)], 9), "esforco")

    def prancha(d):
        d.line([42, 107, 86, 107], fill=A(l["short"]), width=3)
        d.line([40, 105, 43, 107], fill=A(l["short"]), width=3)
        d.line([86, 107, 89, 105], fill=A(l["short"]), width=3)
        for x in (49, 79):
            d.ellipse([x - 2, 109, x + 2, 113], fill=(244, 240, 226, 255))
    return camada(im, prancha)


# ------------------------------------------------------------------ adversários
QUADRA = [
    L(P5, PRETO, "black", "nu", (0, 0, 0), (226, 50, 60), boca="lingua"),
    L(P2, CASTANHO, "moicano", "regata", (244, 244, 240), (30, 140, 90), tipo="baixo", boca="dentes", brow=2),
    L(P4, PRETO, "trancas", "listrada", (130, 60, 190), (30, 30, 40), tipo="alto", boca="sorriso"),
    L(P3, PRETO, "bone", "nu", (0, 0, 0), (250, 160, 30), cap=(30, 30, 38), tipo="gordo", boca="bigode"),
    L(P1, RUIVO, "curto", "camisa", (30, 160, 200), (250, 250, 246), brow=2, boca="bico"),
    L(P5, PRETO, "faixa", "regata", (250, 206, 40), (36, 70, 180), cap=(240, 70, 90), tipo="alto", boca="dentes")]
LADEIRA = [
    L(P2, LOIRO, "viseira", "camisa", (250, 90, 50), (50, 60, 90), "tenis", fcor=(240, 240, 244), cap=(30, 30, 38), tipo="alto", oculos=True),
    L(P4, PRETO, "black", "listrada", (40, 170, 120), (230, 200, 60), "tenis", fcor=(226, 60, 60)),
    L(P1, (230, 90, 170), "rabo", "regata", (40, 40, 52), (110, 200, 230), "tenis", fcor=(250, 210, 60), boca="bico"),
    L(P5, PRETO, "coque", "camisa", (244, 244, 240), (150, 60, 200), "tenis", fcor=(60, 210, 160), tipo="baixo", boca="dentes"),
    L(P3, PRETO, "bone", "florida", (226, 60, 110), (30, 90, 80), "tenis", fcor=(30, 30, 38), cap=(70, 200, 220), boca="lingua")]
PRAIA = [
    L(P2, LOIRO, "longo", "nu", (0, 0, 0), (250, 120, 40), tipo="alto", boca="sorriso"),
    L(P4, PRETO, "coque", "regata", (240, 70, 120), (40, 60, 140), boca="dentes"),
    L(P1, CASTANHO, "curto", "nu", (0, 0, 0), (50, 160, 230), tipo="gordo", boca="bigode"),
    L(P5, PRETO, "black", "nu", (0, 0, 0), (250, 210, 40), oculos=True),
    L(P3, CASTANHO, "rabo", "regata", (60, 200, 170), (240, 240, 240), boca="bico", brow=1),
    L(P3, PRETO, "careca", "regata", (30, 34, 48), (226, 60, 60), tipo="alto", barba=True, boca="dentes", brow=2),
    L(P1, RUIVO, "longo", "camisa", (110, 210, 250), (70, 60, 160), tipo="baixo"),
    L(P4, PRETO, "bone", "nu", (0, 0, 0), (120, 60, 180), "chinelo", cap=(250, 206, 40), boca="lingua"),
    L(P2, PRETO, "moicano", "nu", (0, 0, 0), (30, 40, 60), tipo="baixo", brow=2, boca="dentes"),
    L(P5, PRETO, "trancas", "regata", (250, 130, 40), (30, 130, 90), "chinelo", fcor=(250, 250, 250)),
    L(P1, LOIRO, "chapeu", "florida", (40, 140, 220), (240, 230, 200), "chinelo", tipo="gordo", boca="sorriso"),
    L(P3, CASTANHO, "faixa", "nu", (0, 0, 0), (230, 60, 140), cap=(250, 250, 246), tipo="alto", boca="bico"),
    L(P4, PRETO, "curto", "listrada", (220, 50, 60), (30, 34, 48), boca="bigode", oculos=True),
    L(P2, GRISALHO, "curto", "nu", (0, 0, 0), (30, 160, 120), barba=True, boca="smirk", brow=1)]
CRIANCAS = [
    L(P4, PRETO, "black", "camisa", (250, 206, 40), (30, 90, 200), tipo="crianca"),
    L(P1, LOIRO, "rabo", "regata", (240, 80, 150), (110, 60, 190), tipo="crianca"),
    L(P3, PRETO, "bone", "listrada", (40, 150, 230), (240, 240, 240), "chinelo", cap=(226, 60, 60), tipo="crianca", boca="dentes"),
    L(P5, PRETO, "trancas", "camisa", (70, 210, 160), (250, 130, 50), tipo="crianca"),
    L(P2, RUIVO, "moicano", "camisa", (150, 70, 210), (40, 44, 60), "chinelo", fcor=(250, 206, 40), tipo="crianca", boca="lingua")]


# ------------------------------------------------------------------ figurantes
def vestido(cor, faixa):
    def f(im, l, p):
        q, c, _ = ancoras(l, p)
        return camada(im, lambda d: (d.polygon([(q[0] - 7, q[1] - 6), (q[0] + 7, q[1] - 6), (q[0] + 13, q[1] + 17), (q[0] - 13, q[1] + 17)], fill=A(cor)),
                                     d.line([q[0] - 12, q[1] + 15, q[0] + 12, q[1] + 15], fill=A(faixa), width=2),
                                     d.line([q[0] - 7, q[1] - 5, q[0] + 7, q[1] - 5], fill=A(sh(cor, .75)), width=2)))
    return f


def mate(im, l, p):
    """Vendedor de mate: os dois galões de metal pendurados nos ombros."""
    _, c, _ = ancoras(l, p)
    for dx, cor in ((-15, (240, 120, 30)), (13, (250, 206, 50))):
        x, y = c[0] + dx, c[1] + 15
        camada(im, lambda d: (d.line([c[0], c[1] + 1, x, y], fill=(60, 60, 70, 255), width=2), d.rectangle([x - 7, y, x + 7, y + 17], fill=(200, 206, 216, 255)),
                              d.rectangle([x - 7, y + 5, x + 7, y + 11], fill=A(cor)), d.rectangle([x - 3, y - 3, x + 3, y], fill=(150, 156, 168, 255))))
    return im


def saco(im, l, p):
    """Vendedor de biscoito: sacão transparente cheio de pacotes."""
    _, c, _ = ancoras(l, p)
    x, y = c[0] - 16, c[1] + 6

    def f(d):
        d.ellipse([x - 13, y - 4, x + 9, y + 26], fill=(232, 240, 246, 255))
        for k in range(9):
            a, b = x - 8 + k % 3 * 6, y + 2 + k // 3 * 7
            d.rectangle([a, b, a + 4, b + 4], fill=((60, 170, 90, 255), (226, 60, 60, 255))[k % 2])
    return camada(im, f)


def na_mao(fn):
    def f(im, l, p):
        x, y = ancoras(l, p)[2][0]
        return camada(im, lambda d: fn(d, x, y))
    return f


sorvete = na_mao(lambda d, x, y: (d.polygon([(x - 2, y - 2), (x + 4, y - 2), (x + 1, y + 6)], fill=(220, 160, 90, 255)), d.ellipse([x - 3, y - 9, x + 5, y - 2], fill=(255, 150, 190, 255))))
coco = na_mao(lambda d, x, y: (d.ellipse([x - 4, y - 7, x + 6, y + 3], fill=(60, 160, 70, 255)), d.line([x + 2, y - 7, x + 5, y - 13], fill=(240, 60, 90, 255))))
sacola = na_mao(lambda d, x, y: (d.rectangle([x - 6, y + 4, x + 6, y + 15], fill=(240, 220, 160, 255)), d.line([x - 6, y + 9, x + 6, y + 9], fill=(230, 90, 60, 255), width=2)))
celular = na_mao(lambda d, x, y: d.rectangle([x, y - 6, x + 4, y + 1], fill=(60, 70, 90, 255)))


def policia(im, l, p):
    """Farda azul-acinzentada, colete escuro, cinto e distintivo (corporação genérica)."""
    q, c, _ = ancoras(l, p)
    camada(im, lambda d: (d.polygon([(c[0] - 8, c[1] + 2), (c[0] + 7, c[1] + 2), (q[0] + 7, q[1] - 5), (q[0] - 7, q[1] - 5)], fill=(34, 42, 62, 255)),
                          d.rectangle([q[0] - 8, q[1] - 4, q[0] + 8, q[1] - 2], fill=(20, 20, 26, 255))))
    d = ImageDraw.Draw(im)
    d.rectangle([c[0] + 1, c[1] + 6, c[0] + 4, c[1] + 9], fill=(255, 212, 60, 255))
    d.rectangle([c[0] - 6, c[1] + 11, c[0] + 5, c[1] + 12], fill=(236, 240, 246, 255))
    return im


FARDA, CALCA = (112, 138, 166), (42, 52, 78)
PM = [L(P4, PRETO, "bone", "camisa", FARDA, CALCA, "tenis", fcor=(20, 20, 24), meia=(20, 20, 24), cap=(34, 42, 62), calca=True, tipo="alto", extra=policia, boca="smirk"),
      L(P2, CASTANHO, "bone", "camisa", FARDA, CALCA, "tenis", fcor=(20, 20, 24), meia=(20, 20, 24), cap=(34, 42, 62), calca=True, extra=policia)]
BR = (246, 246, 242)
# A ordem é usada em src/Backdrop.cpp e src/Crew.cpp: 0-13 calçadão, 14-20 pais, 21-28 favela, 29-31 altinha, 32-33 polícia.
POVO = [
    L(P4, PRETO, "bone", "camisa", (250, 130, 30), (40, 44, 60), "chinelo", cap=(250, 130, 30), extra=mate),
    L(P2, CASTANHO, "rabo", "regata", (60, 60, 76), (230, 60, 130), "tenis", fcor=(120, 230, 90), tipo="alto", correr=True),
    L(P1, GRISALHO, "chapeu", "camisa", (150, 200, 230), (214, 200, 160), "chinelo", tipo="gordo", boca="bigode"),
    L(P5, PRETO, "coque", "regata", (250, 206, 50), (250, 206, 50), extra=vestido((250, 206, 50), (230, 80, 60))),
    L(P3, PRETO, "chapeu", "camisa", BR, (50, 80, 150), "chinelo", tipo="baixo", extra=saco),
    L(P2, LOIRO, "longo", "bikini", (40, 170, 190), (40, 170, 190), "chinelo", fcor=(250, 250, 250), extra=sacola),
    L(P4, GRISALHO, "curto", "nu", (0, 0, 0), (60, 110, 200), tipo="gordo", boca="sorriso", oculos=True),
    L(P1, RUIVO, "bob", "florida", (240, 110, 150), BR, "chinelo", extra=celular),
    L(P5, PRETO, "faixa", "regata", (240, 60, 60), (30, 30, 40), "tenis", fcor=(250, 250, 250), cap=(250, 250, 250), correr=True),
    L(P3, CASTANHO, "trancas", "regata", (150, 80, 210), (60, 180, 150), extra=sorvete),
    L(P2, GRISALHO, "bob", "florida", (120, 90, 200), (120, 90, 200), "chinelo", tipo="baixo", extra=vestido((120, 90, 200), (250, 220, 120))),
    L(P4, PRETO, "careca", "listrada", (40, 90, 170), (230, 220, 200), "chinelo", tipo="alto", barba=True, extra=coco),
    L(P1, LOIRO, "viseira", "regata", (110, 220, 180), (250, 250, 246), "tenis", fcor=(240, 90, 160), cap=(250, 250, 246), correr=True, tipo="baixo"),
    L(P5, GRISALHO, "bone", "camisa", (220, 60, 60), (40, 50, 80), "chinelo", cap=BR, boca="bigode"),
    # pais e mães, na ordem das famílias
    L(P4, PRETO, "coque", "regata", (240, 90, 60), (240, 90, 60), extra=vestido((240, 90, 60), (255, 220, 90))),
    L(P2, CASTANHO, "curto", "camisa", (60, 150, 220), (230, 210, 170), "chinelo", tipo="alto", barba=True),
    L(P1, LOIRO, "bob", "bikini", (60, 90, 200), (60, 90, 200), "chinelo", oculos=True),
    L(P3, PRETO, "chapeu", "florida", (40, 150, 90), BR, "chinelo", tipo="gordo", boca="bigode"),
    L(P5, PRETO, "careca", "regata", BR, (40, 130, 220), "chinelo", tipo="gordo", barba=True),
    L(P5, PRETO, "trancas", "regata", (60, 190, 200), (250, 250, 250), "chinelo"),
    L(P2, RUIVO, "rabo", "camisa", (250, 210, 80), (60, 70, 110), "chinelo", tipo="alto", oculos=True),
    # favela
    L(P5, PRETO, "coque", "florida", (230, 70, 90), (230, 70, 90), "chinelo", tipo="gordo", extra=vestido((230, 70, 90), (255, 220, 110))),
    L(P3, PRETO, "bone", "camisa", (40, 40, 52), (110, 120, 140), "tenis", fcor=(240, 60, 60), cap=(240, 60, 60), calca=True, extra=celular),
    L(P4, GRISALHO, "chapeu", "listrada", (90, 140, 200), (120, 90, 70), "chinelo", calca=True, boca="bigode"),
    L(P2, PRETO, "trancas", "regata", (250, 150, 190), (50, 70, 140), "tenis", fcor=(250, 250, 250)),
    L(P5, PRETO, "black", "camisa", (110, 200, 90), (40, 50, 90), "tenis", fcor=(250, 210, 60), tipo="alto"),
    L(P3, GRISALHO, "bob", "camisa", (170, 120, 210), (90, 80, 120), "chinelo", tipo="baixo", extra=sacola),
    L(P4, PRETO, "rabo", "camisa", (250, 200, 60), (40, 44, 60), "chinelo", calca=True),
    L(P1, CASTANHO, "curto", "regata", (226, 60, 60), (240, 240, 240), "chinelo", tipo="gordo", barba=True),
    # altinha
    L(P3, PRETO, "faixa", "nu", (0, 0, 0), (240, 70, 90), cap=(60, 220, 200), oculos=True),
    L(P2, LOIRO, "rabo", "bikini", (250, 120, 50), (250, 120, 50)),
    L(P5, PRETO, "descolorido", "nu", (0, 0, 0), (60, 200, 230), tipo="alto"),
    *PM]


def povo(l):
    anda = CORPOS["normal"]["run_pose" if l.get("correr") else "walk_pose"]
    para = CORPOS["normal"]["idle_pose"]
    return [fig(l, anda(i / 8)) for i in range(8)] + [fig(l, para(i / 4)) for i in range(4)]


def prancha(cor, faixa):
    im = Image.new("RGBA", (ea.CEL_W, ea.CEL_H), (0, 0, 0, 0))

    def f(d):
        d.ellipse([75, 34, 92, 110], fill=A(cor))
        d.line([84, 37, 84, 107], fill=A(faixa), width=3)
        d.line([78, 60, 90, 52], fill=A(faixa), width=3)
        d.line([78, 90, 90, 82], fill=A(sh(cor, .75)), width=2)
    return camada(im, f)


def quadriciclo(i):
    p = pose(8, [(70, 70), (66, 72)], [(56, 12), (50, 14)])
    im = Image.new("RGBA", (ea.CEL_W, ea.CEL_H), (0, 0, 0, 0))
    im.alpha_composite(fig(PM[1], p), (0, 0))
    im = im.transform(im.size, Image.AFFINE, (1, 0, 2, 0, 1, 14 + i))        # sentado, 14 px acima do chão

    def f(d):
        y = i
        d.polygon([(34, 84 + y), (62, 82 + y), (74, 88 + y), (92, 80 + y), (100, 90 + y), (96, 98 + y), (38, 98 + y)], fill=(236, 240, 246, 255))
        d.polygon([(38, 92 + y), (98, 92 + y), (96, 98 + y), (38, 98 + y)], fill=(40, 90, 190, 255))
        d.line([88, 82 + y, 82, 68 + y], fill=(60, 64, 76, 255), width=3)
        d.rectangle([98, 86 + y, 102, 90 + y], fill=(255, 236, 140, 255))
        d.line([40, 84 + y, 40, 66 + y], fill=(60, 64, 76, 255), width=2)
        d.rectangle([36, 62 + y, 44, 66 + y], fill=((240, 50, 60, 255), (50, 110, 250, 255))[i])     # giroflex
    camada(im, f)
    for x in (44, 92):
        camada(im, lambda d: (d.ellipse([x - 12, 88, x + 12, 112], fill=(40, 40, 48, 255)), d.ellipse([x - 5, 95, x + 5, 105], fill=(190, 196, 208, 255)),
                              d.line([x - 4 * (1 - i), 96, x + 4 * (1 - i), 104], fill=(90, 94, 106, 255), width=2)))
    return im


def main():
    for nome, grupo in (("quadra", QUADRA), ("ladeira", LADEIRA), ("praia", PRAIA), ("crianca", CRIANCAS)):
        for k, l in enumerate(grupo, 1):
            anims = rua(l)
            if nome == "quadra":
                anims["embaixada"] = [fig(l, embaixada(i)) for i in range(8)]
            elif nome == "ladeira":
                anims["skate"] = [skate(l, i) for i in range(4)]
            elif nome == "crianca":
                anims["aceno"] = [fig(l, pose(0, [(12, 8), (-12, 6)], [(118 + 30 * (i % 2), 0), (-30, 20)])) for i in range(2)]
            ea.folha(anims, "personagens", f"rio_{nome}{k}.png")
    ea.folha({f"p{i}": povo(l) for i, l in enumerate(POVO)}, "personagens", "rio_povo.png")
    cores = [((250, 206, 40), (226, 60, 60)), ((60, 200, 220), (250, 250, 246)), ((240, 90, 150), (250, 220, 90)), ((250, 250, 246), (40, 150, 90))]
    ea.folha({"pranchas": [prancha(*c) for c in cores], "quadriciclo": [quadriciclo(0), quadriciclo(1)]}, "personagens", "rio_itens.png")


if __name__ == "__main__":
    main()
