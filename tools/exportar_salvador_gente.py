"""Exporta o povo de Salvador para assets/personagens (células de 128x120, como as outras folhas).

  capoeira1..3.png  folha da rua + GINGA, AÚ e MEIA-LUA (adversários e roda)
  pelo1..4.png      adversários do Pelourinho, com a roupa do lugar
  salvador.png      uma linha por figurante: berimbau, palmas, tambor, baiana, turista, pandeiro, piloto da moto
Uso:  python tools/exportar_salvador_gente.py
"""
import math

from PIL import Image, ImageDraw

import exportar_assets as ea

px, pose, V = ea.px, ea.pose, ea.px["V"]
A, INK, sh = px["A"], px["INK"], px["sh"]


def L(skin, hair, style, top, shirt, short, foot="descalco", **k):
    return dict(dict(skin=skin, hair=hair, style=style, top=top, shirt=shirt, short=short, foot=foot, boca="sorriso"), **k)


def ancoras(p):
    """Quadril, peito, topo da cabeça e mãos na célula, com a mesma conta do px.body."""
    baixo = max(V(a, 15)[1] + V(a - b, 15)[1] for a, b in p["legs"])
    quadril = (18 + 46, 20 + 88 - baixo - p["air"])
    q = V(180 - p["lean"], 19)
    peito = (quadril[0] + q[0], quadril[1] + q[1])
    c = V(180 - p["lean"], 3)
    maos = []
    for a, e in p["arms"]:
        m, n = V(a, 11), V(a + e, 10)
        maos.append((peito[0] + 1 + m[0] + n[0], peito[1] + 3 + m[1] + n[1]))
    return quadril, peito, (int(peito[0] + c[0]) - 15, int(peito[1] + c[1]) - 25), maos


def camada(fn):
    """Desenha em camada própria e contorna, como o resto do boneco."""
    im = Image.new("RGBA", (ea.CEL_W, ea.CEL_H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    return px["outline"](im)


# ------------------------------------------------------------------ capoeira
def cordao(im, cor):
    """Corda colorida na cintura: a faixa mais alta da calça branca."""
    p, branco = im.load(), None
    for y in range(40, 112):
        xs = [x for x in range(52, 75) if p[x, y][:3] == (244, 244, 238)]
        if len(xs) >= 9:
            branco = (y, xs)
            break
    if branco:
        y, xs = branco
        for k in (0, 1):
            for x in range(xs[0], xs[-1] + 1):
                if p[x, y + k][3] and p[x, y + k] != INK:
                    p[x, y + k] = A(cor)
        for k in range(2, 9):
            p[xs[0] + 2, y + k] = A(cor)
            p[xs[0] + 3, y + k] = A(sh(cor, .7))
    return im


def ginga(u):
    t = (1 - math.cos(2 * math.pi * u)) / 2
    m = lambda a, b: tuple(x + (y - x) * t for x, y in zip(a, b))
    baixo = 10 * math.sin(math.pi * t)
    f, tr = (46 + baixo, 66 + baixo), (-48, 12)
    return pose(20 + 5 * math.sin(2 * math.pi * u), [m(f, tr), m(tr, f)], [m((-40, 60), (72, 95)), m((72, 95), (-40, 60))])


def meia_lua(i):
    a = (-34, 24, 72, 112, 128, 96, 48, 4)[i]
    return pose((14, 4, -16, -34, -40, -26, -6, 10)[i], [(a, 6), (-8, 22)], [(-60, 20), (100 - i * 12, 20)])


def capoeirista(l, cor):
    c = lambda im: cordao(im, cor)
    fig = lambda p, f="normal": c(ea.figura(l, p, f))
    anims = {k: [c(q) for q in v] for k, v in ea.animacoes_rua(l).items()}
    estrela = c(ea.figura(l, pose(0, [(38, 6), (-38, -6)], [(150, 8), (-150, -8)]), "esforco"))
    anims["ginga"] = [fig(ginga(i / 8)) for i in range(8)]
    anims["au"] = [ea.girar(estrela, -45 * i) for i in range(8)]
    anims["meialua"] = [ea.assentar(fig(meia_lua(i), "esforco")) for i in range(8)]
    return anims


BR = (244, 244, 238)
CAPO = [(L((104, 66, 46), (24, 18, 18), "black", "nu", BR, BR, calca=True, brow=1), (255, 205, 40)),
        (L((140, 92, 62), (30, 22, 20), "curto", "camisa", (250, 250, 246), BR, calca=True), (40, 150, 230)),
        (L((78, 48, 36), (20, 16, 18), "coque", "regata", (40, 160, 90), BR, calca=True), (226, 60, 50))]
PELO = [L((112, 72, 50), (24, 18, 18), "bone", "camisa", (220, 50, 56), (246, 246, 240), "chinelo", cap=(36, 96, 200), brow=1, boca="dentes"),
        L((86, 54, 40), (20, 16, 16), "black", "florida", (30, 150, 170), (240, 200, 60), "chinelo", fcor=(230, 80, 50), oculos=True),
        L((160, 108, 74), (40, 26, 20), "descolorido", "regata", (250, 206, 50), (40, 60, 130), "descalco", brow=2, boca="lingua"),
        L((98, 62, 44), (24, 18, 18), "chapeu", "listrada", (40, 120, 76), (236, 230, 214), "chinelo", boca="bigode")]


# ------------------------------------------------------------------ figurantes
def berimbau(i):
    p = pose(3, [(12, 8), (-12, 6)], [(38, 95), (52 + (8 if i % 2 else 0), 70)])
    im = ea.figura(L((92, 58, 42), (22, 18, 18), "chapeu", "camisa", (250, 250, 246), BR, calca=True), p)
    _, _, _, m = ancoras(p)
    x, y = m[0]

    def arco(d):
        d.arc([x - 16, y - 52, x + 14, y + 30], -84, 84, fill=(150, 92, 44, 255), width=2)
    im.alpha_composite(camada(arco))
    d = ImageDraw.Draw(im)
    d.line([x, y - 51, x, y + 29], fill=(230, 230, 236, 255))                       # arame
    d.ellipse([x - 9, y + 6, x + 1, y + 17], fill=(206, 130, 52, 255), outline=INK)  # cabaça
    d.ellipse([x - 7, y + 8, x - 4, y + 11], fill=(240, 180, 96, 255))
    d.line([m[1][0], m[1][1], x + 2, y - 6 + i % 2 * 4], fill=(240, 214, 150, 255), width=1)
    return im


def palmas(l):
    def f(i):
        a = i % 2
        return ea.figura(l, pose(4 + a * 3, [(12, 8), (-12, 6)], [(56 - a * 14, 50 - a * 20), (56 + a * 18, 50)]))
    return f


def tambor(i):
    a = i % 2
    p = pose(-4, [(16 - a * 4, 12), (-14 + a * 4, 8)], [(20 + a * 50, 80), (74 - a * 50, 80)])
    im = ea.figura(L((96, 60, 42), (22, 18, 18), "bone", "camisa", (246, 206, 40), (30, 130, 70), "chinelo", cap=(30, 30, 36), calca=True), p)
    q, *_ = ancoras(p)
    x, y = q[0] + 13, q[1] - 6

    def caixa(d):
        d.rectangle([x - 11, y, x + 11, y + 20], fill=(210, 44, 44, 255))
        d.rectangle([x - 11, y + 5, x + 11, y + 9], fill=(250, 206, 40, 255))
        d.rectangle([x - 11, y + 10, x + 11, y + 14], fill=(34, 140, 72, 255))
        d.rectangle([x - 11, y + 15, x + 11, y + 17], fill=(26, 26, 32, 255))
        d.ellipse([x - 12, y - 4, x + 12, y + 4], fill=(246, 240, 224, 255))
    im.alpha_composite(camada(caixa))
    d = ImageDraw.Draw(im)
    for k, (bx, by) in enumerate(((x - 5, y), (x + 6, y))):                         # baquetas
        alto = 14 if k == a else 2
        d.line([bx, by - alto, bx + 7, by - alto - 9], fill=(236, 214, 170, 255), width=2)
        d.ellipse([bx - 2, by - alto - 2, bx + 2, by - alto + 2], fill=(250, 250, 246, 255), outline=INK)
    return im


def baiana(i):
    a = (0, 1, 2, 1)[i]
    p = pose(2, [(6, 4), (-6, 4)], [(50 + a * 34, 40), (-20, 40)])
    im = ea.figura(L((100, 62, 44), (24, 18, 18), "curto", "camisa", (252, 250, 244), (252, 250, 244)), p)
    q, c, (hx, hy), _ = ancoras(p)
    x, y = q

    def saia(d):
        s = (a - 1) * 1.5
        d.polygon([(x - 8, y - 5), (x + 8, y - 5), (x + 21 + s, 110), (x - 21 + s, 110)], fill=(252, 250, 244, 255))
        d.ellipse([x - 21 + s, 106, x + 21 + s, 113], fill=(252, 250, 244, 255))
        for k in (-12, -4, 5, 13):
            d.line([x + k * .4, y + 2, x + k + s, 110], fill=(206, 210, 222, 255))
        d.line([x - 18 + s, 104, x + 18 + s, 104], fill=(120, 190, 230, 255))
        d.rectangle([x - 8, y - 6, x + 8, y - 3], fill=(230, 70, 70, 255))
    im.alpha_composite(camada(saia))

    def turbante(d):
        d.chord([hx + 5, hy + 1, hx + 26, hy + 18], 176, 364, fill=(252, 250, 244, 255))
        d.ellipse([hx + 9, hy - 3, hx + 20, hy + 6], fill=(252, 250, 244, 255))
        d.line([hx + 7, hy + 8, hx + 24, hy + 7], fill=(206, 210, 222, 255))
    im.alpha_composite(camada(turbante))
    d = ImageDraw.Draw(im)
    for k in range(6):                                                              # colares
        d.rectangle([c[0] - 6 + k * 2, c[1] + 4 + (k % 5 > 0) * 2, c[0] - 5 + k * 2, c[1] + 5 + (k % 5 > 0) * 2], fill=((226, 60, 50, 255), (255, 205, 40, 255), (40, 120, 220, 255))[k % 3])
    return im


def turista(i):
    a = 1 if i == 3 else 0
    p = pose(4, [(12, 8), (-12, 6)], [(70, 78), (62, 80)])
    im = ea.figura(L((242, 196, 168), (196, 120, 60), "bone", "florida", (240, 110, 60), (214, 196, 150), "tenis", fcor=(230, 230, 236), cap=(250, 250, 246)), p)
    x, y = ancoras(p)[3][0]
    im.alpha_composite(camada(lambda d: (d.rectangle([x - 4, y - 7, x + 6, y], fill=(50, 52, 62, 255)), d.rectangle([x + 6, y - 5, x + 8, y - 2], fill=(150, 200, 230, 255)))))
    if a:
        ImageDraw.Draw(im).polygon([(x + 9, y - 9), (x + 12, y - 5), (x + 17, y - 4), (x + 12, y - 2), (x + 9, y + 3), (x + 8, y - 3)], fill=(255, 252, 214, 255))
    return im


def pandeiro(i):
    a = i % 2
    p = pose(3, [(14, 10), (-14, 6)], [(70, 60), (52 + a * 22, 60)])
    im = ea.figura(L((132, 86, 58), (30, 22, 20), "longo", "camisa", (240, 110, 170), BR, calca=True), p)
    x, y = ancoras(p)[3][0]
    im.alpha_composite(camada(lambda d: (d.ellipse([x - 4, y - 14, x + 12, y + 2], fill=(190, 110, 50, 255)), d.ellipse([x - 2, y - 12, x + 10, y], fill=(246, 238, 220, 255)))))
    d = ImageDraw.Draw(im)
    for q in range(5):
        d.point((x + 4 + 8 * math.cos(q * 1.26 + a), y - 6 + 8 * math.sin(q * 1.26 + a)), fill=(255, 220, 90, 255))
    return im


def piloto(i):
    """Mototaxista: capacete numerado, colete refletivo por cima da camiseta, calça e tênis."""
    chave = (254, 0, 254)
    p = pose(14 + i, [(74, 92), (74, 92)], [(66, 14), (62, 14)])
    im = ea.figura(L((112, 72, 50), (24, 18, 18), "curto", "camisa", chave, (52, 74, 122), "tenis", fcor=(40, 40, 48), calca=True), p)
    q, c, (hx, hy), _ = ancoras(p)
    pix, tons = im.load(), {chave: 1.0, sh(chave, .78): .8, sh(chave, .72): .72}
    fila, colete = [(int((q[0] + c[0]) / 2) - 3, int((q[1] + c[1]) / 2) + 2)], set()
    while fila:
        x, y = fila.pop()
        if (x, y) in colete or pix[x, y][:3] not in tons:
            continue
        colete.add((x, y))
        fila += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    topo = min(y for _, y in colete)
    for y in range(ea.CEL_H):
        for x in range(ea.CEL_W):
            k = tons.get(pix[x, y][:3])
            if k and pix[x, y][3]:
                cor = (244, 244, 246)
                if (x, y) in colete:
                    cor = (232, 238, 244) if (y - topo) in (9, 10, 16, 17) else (255, 116, 20)
                pix[x, y] = A(sh(cor, k))

    def capacete(d):
        d.chord([hx + 3, hy + 0, hx + 28, hy + 26], 150, 372, fill=(255, 116, 20, 255))
        d.rectangle([hx + 3, hy + 13, hx + 10, hy + 21], fill=(255, 116, 20, 255))
        d.rectangle([hx + 22, hy + 8, hx + 30, hy + 10], fill=(40, 40, 48, 255))
    im.alpha_composite(camada(capacete))
    d = ImageDraw.Draw(im)
    d.rectangle([hx + 9, hy + 3, hx + 19, hy + 9], fill=(250, 250, 246, 255))
    px["text"](d, (hx + 14.5, hy + 6.5), "27", 8, INK, sw=0)
    d.line([hx + 10, hy + 21, hx + 17, hy + 27], fill=(40, 40, 48, 255), width=2)
    return im


def main():
    for i, (l, cor) in enumerate(CAPO, 1):
        ea.folha(capoeirista(l, cor), "personagens", f"capoeira{i}.png")
    for i, l in enumerate(PELO, 1):
        ea.folha(ea.animacoes_rua(l), "personagens", f"pelo{i}.png")
    fig = {"berimbau": berimbau, "palmas": palmas(CAPO[1][0]), "tambor": tambor, "baiana": baiana, "turista": turista, "pandeiro": pandeiro}
    linhas = {k: [f(i) for i in range(4)] for k, f in fig.items()}
    linhas["piloto"] = [piloto(0), piloto(1)]
    ea.folha(linhas, "personagens", "salvador.png")


if __name__ == "__main__":
    main()
