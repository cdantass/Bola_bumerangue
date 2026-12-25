"""Exporta as camadas do craque (corpo, rosto, cabelo, olhos...) para assets/personagens/craque/.

O jogo empilha as camadas e troca as cores-chave na hora (src/Sprites.cpp), então os quatro
craques, o personagem criado, os zagueiros e os bosses usam os mesmos desenhos.

Uso:  python tools/exportar_craque.py
Cores-chave: 100 no canal = cor cheia; mais ou menos = tom mais claro ou mais escuro.
"""
import math
import os

from PIL import Image, ImageDraw

import exportar_assets as ea

sel, px = ea.sel, ea.px
A, sh, INK, outline, mix_V = sel["A"], sel["sh"], sel["INK"], sel["outline"], px["V"]
CW, CH, PX, PY = ea.CEL_W, ea.CEL_H, ea.PE_X, ea.PE_Y
DEST = os.path.join(ea.ASSETS, "personagens", "craque")
PELE, CABELO, CAMISA, CALCAO, CHUTEIRA = (100, 0, 0), (0, 100, 0), (0, 0, 100), (100, 100, 0), (0, 100, 100)
BRANCO, BOCA, ROSA = (255, 255, 255, 255), (110, 24, 36, 255), (240, 104, 128, 255)
P, P_ESC, P_LUZ = A(PELE), A(sh(PELE, .74)), A(sh(PELE, 1.14))
H, H_MEIO, H_LUZ = A(CABELO), A(sh(CABELO, 1.8)), A(sh(CABELO, 2.5))
RASPADO = A(sh(PELE, .66))


# ------------------------------------------------------------------ cabeça (44x46, 3/4 para a direita)
def rosto(d, f, e):
    if e == "costas":
        d.ellipse([11, 10, 33, 38], fill=P)
        return
    if f == 0:      # fino
        d.ellipse([10, 10, 34, 36], fill=P)
        d.polygon([(13, 28), (34, 27), (33, 35), (28, 40), (21, 40), (15, 35)], fill=P)
    elif f == 1:    # quadrado
        d.ellipse([10, 9, 34, 34], fill=P)
        d.polygon([(12, 24), (35, 24), (36, 37), (30, 42), (18, 41), (13, 35)], fill=P)
        d.line([25, 41, 29, 41], fill=P_ESC)
    else:           # redondo
        d.ellipse([8, 9, 37, 41], fill=P)
        d.arc([18, 30, 36, 42], 40, 130, fill=P_ESC)
    d.ellipse([7, 20, 13, 28], fill=P, outline=P_ESC)
    d.arc([9, 22, 12, 26], 60, 300, fill=P_ESC)
    d.ellipse([32, 22, 38, 29], fill=P)
    d.arc([32, 22, 38, 29], 290, 130, fill=P_ESC)
    d.point((36, 24), fill=P_LUZ)
    d.point((34, 28), fill=INK)


def cabelo(d, k, e):
    if e == "costas":
        if k in (0, 6):
            return
        if k == 1:
            d.polygon([(18, 26), (16, 8), (19, 1), (22, 5), (25, 1), (28, 8), (26, 26)], fill=H)
        else:
            g = 5 if k == 3 else 0
            d.ellipse([9 - g, 4 - g, 35 + g, 33], fill=H)
            d.line([14, 14, 22, 7], fill=H_LUZ)
            if k in (5, 7):
                d.rectangle([11, 18, 33, 38], fill=H)
        return
    testa = [(20, 15), (35, 14), (35, 20), (18, 20)]
    if k == 0:      # careca brilhando
        d.line([18, 13, 24, 11], fill=P_LUZ, width=2)
    elif k == 1:    # moicano
        d.chord([10, 9, 34, 29], 175, 350, fill=RASPADO)
        d.rectangle([12, 18, 14, 25], fill=RASPADO)
        d.polygon(testa, fill=P)
        d.polygon([(14, 14), (9, 8), (14, 8), (13, 2), (19, 6), (21, 0), (25, 5), (30, 0), (31, 5), (37, 3), (35, 9), (38, 11), (34, 15), (27, 13), (20, 15)], fill=H)
        for a in ((17, 12, 15, 6), (22, 11, 22, 4), (27, 11, 29, 4), (32, 11, 35, 6)):
            d.line(a, fill=H_MEIO)
        for a in ((13, 3, 15, 5), (21, 1, 22, 3), (30, 1, 29, 3), (36, 4, 34, 5), (10, 8, 12, 9)):
            d.line(a, fill=H_LUZ)
    elif k == 2:    # topete de gel
        d.chord([9, 5, 35, 26], 165, 350, fill=H)
        d.polygon(testa, fill=P)
        d.polygon([(12, 13), (17, 4), (28, 1), (38, 4), (39, 10), (34, 9), (36, 14), (30, 12), (18, 14)], fill=H)
        d.line([18, 7, 27, 3], fill=H_LUZ, width=2)
        d.line([31, 4, 36, 7], fill=H_LUZ)
        d.rectangle([10, 14, 13, 22], fill=H)
    elif k == 3:    # black power
        d.ellipse([4, 1, 38, 25], fill=H)
        d.ellipse([3, 9, 16, 25], fill=H)
        d.polygon([(17, 15), (36, 14), (37, 27), (14, 27), (14, 20)], fill=P)
        d.ellipse([7, 20, 13, 28], fill=P, outline=P_ESC)
        for x, y in ((9, 9), (14, 5), (20, 3), (26, 4), (32, 7), (12, 13), (19, 9), (25, 9), (31, 12), (7, 15)):
            d.point((x, y), fill=H_LUZ)
            d.point((x + 1, y + 1), fill=H_MEIO)
    elif k == 4:    # coque
        d.ellipse([1, 6, 13, 18], fill=H)
        d.arc([3, 8, 11, 16], 30, 260, fill=H_MEIO)
        d.chord([9, 5, 35, 25], 170, 352, fill=H)
        d.polygon(testa, fill=P)
        d.polygon([(10, 14), (14, 14), (13, 22), (10, 24)], fill=H)
        d.line([15, 10, 24, 7], fill=H_MEIO)
        d.line([20, 12, 31, 9], fill=H_MEIO)
    elif k == 5:    # comprido
        d.chord([8, 4, 36, 27], 165, 352, fill=H)
        d.polygon(testa, fill=P)
        d.polygon([(8, 13), (14, 12), (15, 20), (13, 28), (15, 34), (13, 44), (4, 43), (5, 34), (3, 27), (6, 19)], fill=H)
        for a in ((8, 18, 6, 27), (10, 26, 8, 40), (17, 9, 27, 7)):
            d.line(a, fill=H_MEIO)
    elif k == 6:    # meia-lua de 2002
        d.chord([10, 8, 34, 29], 175, 350, fill=A(sh(PELE, .82)))
        d.polygon([(18, 17), (35, 16), (35, 20), (16, 20)], fill=P)
        d.polygon([(22, 15), (22, 10), (26, 7), (32, 8), (35, 12), (35, 15)], fill=H)
        d.line([25, 10, 30, 9], fill=H_LUZ)
    elif k == 7:    # tranças
        d.chord([9, 5, 35, 27], 165, 352, fill=H)
        d.polygon(testa, fill=P)
        for x in (12, 17, 22, 27):
            d.arc([x, 5, x + 10, 19], 180, 290, fill=H_MEIO)
        for x, y in ((3, 40), (7, 43), (11, 41)):
            d.line([x + 4, 14, x + 1, y], fill=H, width=3)
            for v in range(18, y, 5):
                d.point((x + 2, v), fill=H_LUZ)
    else:           # curto
        d.chord([9, 6, 35, 27], 168, 352, fill=H)
        d.polygon(testa, fill=P)
        d.rectangle([10, 14, 13, 22], fill=H)
        d.line([17, 10, 25, 8], fill=H_MEIO)


def olho(d, x, y, w, h, pup=2):
    d.ellipse([x, y, x + w, y + h], fill=BRANCO, outline=INK)
    d.rectangle([x + w - pup - 1, y + h // 2 - 1, x + w - 2, y + h // 2 + 1], fill=INK)


def olhos(d, k, e):
    if e == "costas":
        return
    if e == "esforco":
        d.polygon([(40, 8), (43, 14), (40, 16), (38, 13)], fill=A((150, 220, 255)))
    if k == 4 and e != "dor":       # óculos escuros ficam em todas as caras
        d.line([12, 21, 20, 20], fill=INK, width=2)
        d.polygon([(18, 18), (28, 18), (27, 25), (20, 25)], fill=A((34, 30, 48)))
        d.polygon([(29, 18), (37, 17), (36, 24), (30, 25)], fill=A((34, 30, 48)))
        d.line([20, 20, 23, 20], fill=A((150, 190, 230)))
        d.line([31, 20, 33, 20], fill=A((150, 190, 230)))
        return
    if e == "dor":
        for x in (20, 29):
            d.line([x, 19, x + 5, 24], fill=INK, width=2)
            d.line([x + 5, 19, x, 24], fill=INK, width=2)
        return
    if e == "zen":
        d.line([20, 22, 23, 24, 26, 22], fill=INK)
        d.line([29, 22, 32, 24, 34, 22], fill=INK)
    elif k == 1:    # arregalado
        olho(d, 18, 16, 9, 9, 3)
        olho(d, 28, 16, 8, 9, 3)
        d.line([18, 13, 26, 13], fill=H, width=2)
        d.line([30, 12, 36, 12], fill=H, width=2)
        return
    else:
        olho(d, 20, 19, 7, 6)
        if e == "pisca":
            d.line([29, 22, 31, 21, 33, 21, 35, 22], fill=INK)
        else:
            olho(d, 29, 19, 6, 6)
        if k == 3:  # sonolento
            d.rectangle([21, 19, 26, 21], fill=P_ESC)
            d.line([20, 22, 27, 22], fill=INK)
            if e != "pisca":
                d.rectangle([30, 19, 34, 21], fill=P_ESC)
                d.line([29, 22, 35, 22], fill=INK)
    if k == 2:      # bravo
        d.line([18, 15, 27, 18], fill=H, width=2)
        d.line([30, 18, 37, 15], fill=H, width=2)
    else:
        d.line([19, 17, 26, 16], fill=H, width=2)
        d.line([30, 15, 36, 16], fill=H, width=2)


def boca(d, k, e):
    if e == "costas":
        return
    if e == "dor":
        d.ellipse([25, 30, 33, 38], fill=BOCA, outline=INK)
    elif e == "zen":
        d.line([23, 33, 27, 35, 32, 33], fill=BOCA)
    elif e == "siu":
        d.ellipse([22, 29, 34, 41], fill=BOCA, outline=INK)
        d.rectangle([25, 30, 31, 32], fill=BRANCO)
        d.rectangle([26, 37, 30, 39], fill=ROSA)
    elif k == 0:    # meio sorriso
        d.polygon([(22, 32), (29, 32), (36, 30), (34, 34), (29, 36), (24, 35)], fill=BRANCO, outline=INK)
        d.line([20, 31, 21, 33], fill=P_ESC)
    elif k == 1:    # sorrisão
        d.chord([18, 24, 38, 39], 5, 172, fill=BOCA, outline=INK)
        d.polygon([(19, 32), (37, 32), (35, 35), (21, 35)], fill=BRANCO)
        for x in (24, 28, 32):
            d.line([x, 32, x, 34], fill=A((180, 180, 200)))
    elif k == 2:    # sério
        d.line([22, 34, 33, 33], fill=INK)
        d.line([25, 37, 30, 37], fill=P_ESC)
    elif k == 3:    # língua
        d.chord([19, 26, 35, 38], 0, 180, fill=BOCA, outline=INK)
        d.rectangle([21, 32, 33, 33], fill=BRANCO)
        d.ellipse([26, 33, 33, 42], fill=ROSA, outline=A((170, 50, 80)))
    else:           # janelinha
        d.chord([20, 26, 36, 38], 0, 180, fill=BOCA, outline=INK)
        d.rectangle([22, 32, 27, 34], fill=BRANCO)
        d.rectangle([30, 32, 34, 34], fill=BRANCO)


def barba(d, k, e):
    if e == "costas":
        return
    if k == 1:
        d.polygon([(23, 36), (32, 36), (30, 42), (25, 42)], fill=H)
    elif k == 2:
        d.polygon([(12, 25), (15, 25), (17, 31), (21, 30), (35, 30), (35, 37), (29, 43), (19, 42), (13, 36)], fill=H)
        d.line([18, 38, 27, 41], fill=H_MEIO)
    else:
        d.polygon([(21, 31), (27, 28), (33, 28), (37, 31), (33, 31), (27, 31)], fill=H)


def acessorio(d, k, e):
    if k == 1:      # faixa
        d.polygon([(10, 14), (35, 12), (35, 15), (10, 17)], fill=BRANCO)
        d.line([10, 17, 35, 15], fill=A((190, 195, 210)))
    elif k == 2:    # brinco
        if e != "costas":
            d.rectangle([9, 28, 10, 29], fill=BRANCO)
            d.point((10, 30), fill=A((170, 225, 250)))
    else:           # boné na cor da camisa
        d.chord([8, 2, 36, 25], 172, 356, fill=A(CAMISA))
        d.line([14, 8, 24, 5], fill=A(sh(CAMISA, 1.3)))
        if e != "costas":
            d.polygon([(28, 11), (43, 12), (43, 15), (28, 15)], fill=A(sh(CAMISA, .8)))


def camada_cabeca(fn, k, e):
    """Só os pixels que a peça acrescenta sobre o rosto liso, já com contorno."""
    base = Image.new("RGBA", (44, 46), (0, 0, 0, 0))
    rosto(ImageDraw.Draw(base), k if fn is rosto else 0, e)
    if fn is rosto:
        return outline(base)
    com = base.copy()
    fn(ImageDraw.Draw(com), k, e)
    a, b = outline(base), outline(com)
    out = Image.new("RGBA", a.size, (0, 0, 0, 0))
    pa, pb, po = a.load(), b.load(), out.load()
    for y in range(46):
        for x in range(44):
            if pa[x, y] != pb[x, y]:
                po[x, y] = pb[x, y]
    return out


# ------------------------------------------------------------------ cabeças prontas dos craques
def neymarra(e):
    """Moicano castanho de pontas claras, lateral raspada, brinco e meio sorriso."""
    im = Image.new("RGBA", (44, 46), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rosto(d, 0, e)
    olhos(d, 0, e)
    boca(d, 0, e)
    cabelo(d, 1, e)
    acessorio(d, 2, e)
    return pintar(outline(im), {PELE: (204, 142, 100), CABELO: (44, 28, 24)})


def pintar(im, cores):
    p = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = p[x, y]
            for (kr, kg, kb), c in cores.items():
                on = [v for v, k in zip((r, g, b), (kr, kg, kb)) if k]
                if a and all((v > 0) == (k > 0) for v, k in zip((r, g, b), (kr, kg, kb))) and len(set(on)) == 1:
                    if (kr, kg, kb) == CABELO and on[0] > 200:
                        p[x, y] = (236, 186, 92, a)     # pontas queimadas de sol
                    else:
                        p[x, y] = tuple(max(1, min(255, int(v * on[0] / 100))) for v in c) + (a,)
                    break
    return im


def cabeca_pronta(quem, e):
    if quem == "neymarra":
        return neymarra(e)
    im = sel["cara"](quem, e if e in ("esforco", "dor") else "normal")
    pele = [j[2]["skin"] for j in sel["J"] if j[0] == quem][0]
    s, q = A(pele), ImageDraw.Draw(im)
    if e == "costas":
        im = Image.new("RGBA", im.size, (0, 0, 0, 0))
        q = ImageDraw.Draw(im)
        c = {"penaldo": (36, 24, 22), "vini": (28, 20, 22), "rolandi": (250, 216, 110)}[quem]
        q.ellipse([11, 10, 33, 38], fill=s)
        q.ellipse([9, 4, 35, 33], fill=A(c))
        return outline(im)
    if e == "pisca":
        q.rectangle([29, 17, 36, 25], fill=s)
        q.line([29, 22, 31, 21, 33, 21, 35, 22], fill=INK)
    if e == "zen":
        q.rectangle([19, 17, 27, 26], fill=s)
        q.rectangle([29, 17, 35, 25], fill=s)
        q.line([20, 22, 23, 24, 26, 22], fill=INK)
        q.line([29, 22, 31, 24, 34, 22], fill=INK)
    if e == "siu":
        q.polygon([(19, 29), (36, 28), (35, 37), (27, 39), (20, 36)], fill=s)
        q.rectangle([37, 29, 43, 41], fill=(0, 0, 0, 0))
        q.ellipse([22, 28, 34, 41], fill=BOCA, outline=INK)
        q.rectangle([25, 29, 31, 31], fill=BRANCO)
        q.rectangle([26, 37, 30, 39], fill=ROSA)
    return im


# ------------------------------------------------------------------ corpo de lado (esqueleto do protótipo)
sel["head"] = lambda L, f: Image.new("RGBA", (32, 34), (0, 0, 0, 0))


def visual(descalco):
    return sel["look"](skin=PELE, shirt=CAMISA, short=CALCAO, fcor=CHUTEIRA, foot="descalco" if descalco else "tenis")


def lado(pose, descalco):
    """Devolve corpo, braço da frente, posição da cabeça e do número, na célula."""
    b = sel["body"](visual(descalco), pose)
    low = [mix_V(a, 15)[1] + mix_V(a - c, 15)[1] for a, c in pose["legs"]]
    add, V, pe = sel["add"], mix_V, sel["FEET"]
    hy = 60 + (pe - 4 - (60 + max(low))) - pose["air"]
    chest = add((46, hy), V(180 - pose["lean"], 19))
    ht = add(chest, V(180 - pose["lean"], 3))
    a, el = pose["arms"][0]
    sho = add(chest, (1, 3))
    e = add(sho, V(a, 11))
    ha = add(e, V(a + el, 10))
    m = Image.new("L", b.size, 0)
    ImageDraw.Draw(m).line([sho, e, ha], fill=255, width=9, joint="curve")
    ImageDraw.Draw(m).ellipse([ha[0] - 5, ha[1] - 5, ha[0] + 5, ha[1] + 5], fill=255)
    frente = Image.new("RGBA", b.size, (0, 0, 0, 0))
    frente.paste(b, (0, 0), m)
    dx, dy = PX - 46, PY - pe
    return cel(b, dx, dy), cel(frente, dx, dy), (int(ht[0]) - 21 + dx, int(ht[1]) - 36 + dy), (round(chest[0]) - 1 + dx, round(chest[1]) + 10 + dy)


def cel(im, x, y):
    c = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    c.alpha_composite(im, (x, y))
    return c


# ------------------------------------------------------------------ corpo de frente (comemorações)
def de_frente(pose, descalco):
    def pt(q):
        return PX + q[0], PY + q[1]

    def seg(d, a, b, g, c):
        d.line([pt(a), pt(b)], fill=A(c), width=g)
        for q in (a, b):
            x, y = pt(q)
            d.ellipse([x - g / 2 + .5, y - g / 2 + .5, x + g / 2 - .5, y + g / 2 - .5], fill=A(c))

    def mix(a, b, t):
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t

    corpo = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    bracos = corpo.copy()
    hp, nk = pose["hp"], pose["nk"]

    def camada(destino, fn):
        c = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        fn(ImageDraw.Draw(c))
        destino.alpha_composite(outline(c))

    for (k, f, dx), lx in zip(pose["pe"], (-4, 4)):
        def perna(d, k=k, f=f, dx=dx, lx=lx):
            q = (hp[0] + lx, hp[1])
            seg(d, q, k, 7, PELE)
            seg(d, k, f, 6, PELE)
            if not descalco:
                seg(d, mix(k, f, .5), f, 6, (240, 240, 240))
            seg(d, q, mix(q, k, .75), 9, CALCAO)
            seg(d, f, (f[0] + dx, f[1] + 1), 5 if descalco else 6, PELE if descalco else CHUTEIRA)
        camada(corpo, perna)

    def tronco(d):
        d.polygon([pt((nk[0] - 10, nk[1] + 1)), pt((nk[0] + 10, nk[1] + 1)), pt((hp[0] + 7, hp[1])), pt((hp[0] - 7, hp[1]))], fill=A(CAMISA))
        d.line([pt((nk[0] + 8, nk[1] + 4)), pt((hp[0] + 6, hp[1] - 2))], fill=A(sh(CAMISA, .78)), width=2)
        d.rectangle([*pt((hp[0] - 7, hp[1] - 2)), *pt((hp[0] + 7, hp[1] + 3))], fill=A(CALCAO))
    camada(corpo, tronco)
    for (c, m), lx, tipo in zip(pose["br"], (-9, 9), pose.get("mao", ("", ""))):
        def braco(d, c=c, m=m, lx=lx, tipo=tipo):
            s = (nk[0] + lx, nk[1] + 4)
            seg(d, s, c, 5, PELE)
            seg(d, c, m, 5, PELE)
            seg(d, s, mix(s, c, .65), 7, CAMISA)
            seg(d, m, m, 7, PELE)
            dedos = {"aberta": ((-5, -8), (-1, -10), (3, -9), (7, -6), (-7, -1)), "baixo": ((-2, 6), (2, 7), (6, 5))}.get(tipo, ())
            for dx, dy in dedos:
                d.line([pt(m), pt((m[0] + (dx if lx > 0 else -dx), m[1] + dy))], fill=A(PELE), width=2)
        camada(corpo if pose.get("atras") else bracos, braco)
    num = (-1, -1) if pose.get("rosto") == "costas" else (round(PX + nk[0]), round(PY + nk[1] + 12))
    return corpo, bracos, (int(PX + nk[0] - 22), int(PY + nk[1] - 39)), num


def comemoracoes():
    """Seis comemorações de 8 quadros; a ordem é a de sprites::Festa."""
    st = dict(hp=(0, -32), nk=(0, -53), pe=[((-5, -19), (-7, -5), -4), ((5, -19), (7, -5), 4)])
    out = {k: [] for k in ("careta", "siu", "sambinha", "zen", "aviaozinho", "nenem")}
    for i in range(8):
        s, c = math.sin(i * math.pi / 4), math.cos(i * math.pi / 4)
        out["careta"].append(dict(st, br=[((-25, -54), (-25, -71 + round(s))), ((25, -54), (26, -71 - round(s)))],
                                  mao=("aberta", "aberta"), rosto="pisca" if i < 6 else "normal"))
        if i == 0:
            p = dict(hp=(0, -24), nk=(0, -44), pe=[((-11, -17), (-8, -5), -4), ((11, -17), (8, -5), 4)], br=[((-19, -34), (-20, -22)), ((19, -34), (20, -22))], rosto="esforco")
        elif i < 4:
            y = (-20, -32, -20)[i - 1]
            p = dict(hp=(0, -32 + y), nk=(0, -53 + y), pe=[((-5, -20 + y), (-9, -9 + y), -4), ((5, -20 + y), (3, -7 + y), 4)],
                     br=[((-21, -58 + y), (-25, -74 + y)), ((21, -58 + y), (27, -74 + y))], rosto="costas" if i == 2 else "normal", atras=True)
            if i == 2:      # no alto a cabeça não pode sair da célula
                p = dict(p, hp=(0, -58), nk=(0, -79))
                p["pe"] = [((-5, -46), (-9, -35), -4), ((5, -46), (3, -33), 4)]
                p["br"] = [((-21, -82), (-25, -96)), ((21, -82), (27, -96))]
        else:
            p = dict(hp=(0, -28), nk=(0, -50), pe=[((-13, -17), (-20, -5), -4), ((13, -17), (20, -5), 4)],
                     br=[((-22, -38), (-29, -25)), ((22, -38), (29, -25))], mao=("baixo", "baixo"), rosto="siu")
        out["siu"].append(p)
        a, b = max(0, s), max(0, -s)
        out["sambinha"].append(dict(hp=(round(5 * s), -31), nk=(round(-2 * s), -52), pe=[((-7 + 5 * s, -18 - 6 * a), (-8, -5 - 9 * a), -4), ((7 + 5 * s, -18 - 6 * b), (8, -5 - 9 * b), 4)],
                                    br=[((-22, -46 - 7 * s), (-22 - 6 * c, -60 - 9 * s)), ((22, -46 + 7 * s), (24 - 6 * c, -60 + 9 * s))]))
        q = round(s)
        out["zen"].append(dict(hp=(0, -9), nk=(0, -31 - max(0, q)), pe=[((-20, -7), (-3, -4), 4), ((20, -7), (3, -4), -4)], br=[((-19, -20), (-22, -10)), ((19, -20), (22, -10))], rosto="zen"))
        out["aviaozinho"].append(dict(hp=(round(3 * s), -31), nk=(round(7 * s), -51 + abs(q)), pe=[((-6, -18 - 7 * a), (-8, -5 - 12 * a), -4), ((6, -18 - 7 * b), (8, -5 - 12 * b), 4)],
                                      br=[((-21 + 7 * s, -48 + 9 * s), (-37 + 7 * s, -49 + 15 * s)), ((21 + 7 * s, -48 - 9 * s), (37 + 7 * s, -49 - 15 * s))]))
        g = round(5 * s)
        out["nenem"].append(dict(st, nk=(round(2 * s), -53), br=[((-19 + g, -37), (5 + g, -36)), ((19 + g, -39), (-6 + g, -40))], rosto="zen" if i % 4 < 2 else "normal"))
    return out


# ------------------------------------------------------------------ montagem
def quadros():
    """(linha, coluna, corpo(descalco), expressão, giro, encosta_no_chao)"""
    def l(p, e="normal", giro=0, assenta=False):
        return (lambda desc: lado(p, desc)), e, giro, assenta
    L = [[l(sel["idle_pose"](i / 6)) for i in range(6)],
         [l(sel["run_pose"](i / 10)) for i in range(10)],
         [l(sel["kick_pose"](i / 5), "esforco") for i in range(6)],
         [l(p, "esforco" if i == 0 else "normal", 0, True) for i, p in enumerate(ea.PULO)],
         [l(p, "esforco", 0, True) for p in ea.CARRINHO],
         [l(p, "esforco") for p in ea.PUXAR],
         [l(p, "dor", 0, True) for p in ea.DOR],
         [l(sel["fall_pose"](0), "dor", g, True) for g in (15, 40, 65, 82)],
         [l(sel["walk_pose"](i / 8)) for i in range(8)]]
    for v in comemoracoes().values():
        L.append([((lambda desc, p=p: de_frente(p, desc)), p.get("rosto", "normal"), 0, False) for p in v])
    # bicicleta: o corpo deita para trás e a perna sobe
    L.append([l(pose, "esforco", giro) for pose, giro in (
        (ea.pose(-4, [(58, 88), (-14, 40)], [(78, 20), (-60, 50)]), 25),
        (ea.pose(-10, [(20, 60), (70, 20)], [(-70, 10), (60, 20)]), 62),
        (ea.pose(-10, [(88, 6), (10, 40)], [(-80, 5), (70, 20)]), 84),
        (ea.pose(-6, [(60, 40), (20, 50)], [(-60, 20), (60, 20)]), 48))])
    # garupa: sentado na moto, segurando no piloto
    L.append([l(ea.pose(6 + k, [(76, 92), (76, 92)], [(64, 24), (58, 24)]), "normal") for k in (0, 2)])
    return L


def main():
    os.makedirs(DEST, exist_ok=True)
    linhas = quadros()
    tam = (CW * 10, CH * len(linhas))
    pecas = {f"rosto{k}": (rosto, k) for k in range(3)}
    pecas |= {f"cabelo{k}": (cabelo, k) for k in range(9)}
    pecas |= {f"olhos{k}": (olhos, k) for k in range(5)}
    pecas |= {f"boca{k}": (boca, k) for k in range(5)}
    pecas |= {f"barba{k}": (barba, k) for k in range(1, 4)}
    pecas |= {f"acessorio{k}": (acessorio, k) for k in range(1, 4)}
    prontas = ("neymarra", "penaldo", "vini", "rolandi")
    folhas = {n: Image.new("RGBA", tam, (0, 0, 0, 0)) for n in [*pecas, *prontas, "corpo", "descalco", "frente"]}
    cab, numeros = {}, []

    def cabeca(n, e):
        if (n, e) not in cab:
            cab[n, e] = cabeca_pronta(n, e) if n in prontas else camada_cabeca(*pecas[n], e)
        return cab[n, e]

    for i, linha in enumerate(linhas):
        for j, (corpo, e, giro, assenta) in enumerate(linha):
            c, f, pos, num = corpo(False)
            cd = corpo(True)[0]

            def girar(im):
                return im.rotate(giro, center=(PX, PY - 40), resample=Image.NEAREST) if giro else im
            dy = 0
            if assenta:
                ref = c.copy()
                ref.alpha_composite(cel(cabeca("rosto0", e), *pos))
                dy = PY + 1 - girar(ref).getbbox()[3]

            def por(nome, im):
                im = girar(im)
                folhas[nome].paste(im, (j * CW, i * CH + dy))
            por("corpo", c)
            por("descalco", cd)
            por("frente", f)
            for n in [*pecas, *prontas]:
                por(n, cel(cabeca(n, e), *pos))
            if num[0] >= 0 and not giro:
                numeros.append(f"{i} {j} {num[0]} {num[1] + dy}")
    for n, im in folhas.items():
        im.save(os.path.join(DEST, n + ".png"), optimize=True)
    with open(os.path.join(DEST, "numeros.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(numeros) + "\n")
    dig = Image.new("RGBA", (80, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(dig)
    for n in range(10):
        px["text"](d, (n * 8 + 4, 5), str(n), 9, BRANCO, sw=0)
    dig.save(os.path.join(DEST, "digitos.png"))
    print(len(folhas), "camadas,", len(linhas), "linhas")


if __name__ == "__main__":
    main()
