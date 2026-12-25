"""Exporta os cenários do Rio e o mapa do Brasil para assets/ (640x360, 1 unidade do jogo = 4/3 px).

Uso:  python tools/exportar_rio.py [rio] [mapa] [gol]     (sem argumentos: tudo)
A arte vem da prévia aprovada (previas/pixel/gerar.py); precisa do Microsoft Edge para o SVG.
"""
import math
import os
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "previas", "pixel"))
import gerar as g  # noqa: E402
from gerar import Image, ImageDraw, el, hd, lin, path, rect, tom, txt  # noqa: E402

RIO = os.path.join(RAIZ, "assets", "rio")
LARGURA = 8840          # SVG; 2 unidades de SVG = 1 unidade do jogo
ESTACAO = 8370


def praia():
    """O que há na areia e no calçadão, além das palmeiras e quiosques."""
    y, o = hd.gy(3000), ""

    def rede(x):        # futevôlei
        n = lin([(x, y - 14), (x, y - 92)], "#7a5230", 5) + lin([(x + 150, y - 14), (x + 150, y - 92)], "#7a5230", 5)
        n += rect(x, y - 90, 150, 34, "#ffffff", 'opacity=".25"') + rect(x, y - 92, 150, 5, "#f0463c")
        return n + "".join(lin([(x + k, y - 90), (x + k, y - 56)], "#fff", 1.2) for k in range(0, 151, 12)) + "".join(lin([(x, y - k), (x + 150, y - k)], "#fff", 1.2) for k in (82, 74, 66, 56))

    def posto(x, n):    # torre do salva-vidas
        t = path(f"M{x} {y - 8} L{x + 16} {y - 120} H{x + 84} L{x + 100} {y - 8} H{x + 84} L{x + 74} {y - 100} H{x + 26} L{x + 16} {y - 8}Z", "#e9e1d1", 'stroke="#8d8272" stroke-width="2"')
        t += rect(x + 6, y - 178, 88, 60, "#f0463c", 'stroke="#8a1f1a" stroke-width="2"') + rect(x + 16, y - 168, 68, 26, "#9fd0ea", 'stroke="#33505f" stroke-width="2"')
        t += rect(x - 4, y - 188, 108, 11, "#fff", 'stroke="#8d8272" stroke-width="1.5"') + txt(x + 50, y - 124, f"POSTO {n}", 14, "#fff")
        return t + lin([(x + 90, y - 188), (x + 90, y - 236)], "#6a5648", 3) + path(f"M{x + 91} {y - 236} l30 9 l-30 9Z", "#ffd21f")

    o += posto(3260, 3) + rede(3800) + posto(4720, 4) + posto(5990, 5) + posto(7000, 6) + rede(7860)
    return o


def rio():
    os.makedirs(RIO, exist_ok=True)
    hd.mural = lambda *a, **k: ""
    palmas = [(x, 215 + (x * 7) % 45) for x in (2760, 3140, 3640, 4400, 5000, 5440, 6200, 6860, 7420, 8130, 8760)]
    quiosques = [(2900, "ÁGUA DE COCO"), (4480, "AÇAÍ"), (5560, "MILHO VERDE"), (6480, "PASTEL"), (7500, "MATE GELADO")]
    d, o = hd.mundo(LARGURA, ESTACAO, palmas, quiosques, praia())
    n = iter(range(99))                 # areia limpa: só um guarda-sol a cada quatro
    o, total = re.subn(r'<ellipse[^>]*#b98f55[^>]*/><[^>]*/><path[^>]*/><path[^>]*/>', lambda m: m[0] if next(n) % 4 == 1 else "", o)
    assert total > 20, "guarda-sóis não encontrados"
    o += g.muro()
    terco, alto = LARGURA // 3 // 6 * 6, hd.WH_   # em partes: o navegador limita o tamanho da imagem
    cortes = [0, terco, 2 * terco, LARGURA]
    tarefas = [("ceu", 960, 540, *hd.ceu(), 40), ("longe", 1700, 640, *g.longe(), 150),
               *((f"mundo_{k}", fim - ini, alto, d, f'<g transform="translate({-ini} 0)">{o}</g>', 200) for k, (ini, fim) in enumerate(zip(cortes, cortes[1:]))),
               ("cidade", 2520, 900, *g.cidade(), 180), ("bond", 250, 220, hd.BDEF, f'<g transform="translate(125 142)">{hd.bondinho(1.95)}</g>', 40)]
    os.makedirs(g.CAM, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda t: hd.raster(*t[:5], 4 / 3), tarefas))
    for t in tarefas:
        g.pixelar(t[0], round(t[1] * g.S), round(t[2] * g.S), t[5])
    mundo = Image.new("RGBA", (round(LARGURA * g.S), round(alto * g.S)), (0, 0, 0, 0))
    for k, ini in enumerate(cortes[:-1]):
        mundo.paste(Image.open(os.path.join(g.CAM, f"mundo_{k}.png")), (round(ini * g.S), 0))
    mundo.save(os.path.join(RIO, "mundo.png"), optimize=True)
    for n in ("ceu", "longe", "cidade", "bond"):
        Image.open(os.path.join(g.CAM, n + ".png")).save(os.path.join(RIO, n + ".png"), optimize=True)
    g.estadio(1280).save(os.path.join(RIO, "maracana.png"), optimize=True)
    tela = Image.new("RGBA", (640, 360))
    g.nuvens(tela, .5)
    g._c["nuv"].save(os.path.join(RIO, "nuvens.png"), optimize=True)
    print("rio:", mundo.size)


def gol():
    """Gol do chefão em duas metades de 80x200: fundo (rede, trave de trás e travessão) e frente (rede e trave)."""
    im = Image.new("RGBA", (160, 200))
    d = ImageDraw.Draw(im)
    rede, branco, sombra = (222, 230, 234, 150), (255, 255, 255, 255), (160, 172, 186, 255)
    tras, frente, h1, h2, f1, f2 = (8, 118), (39, 190), 104, 118, 30, 33     # pés das traves, alturas e fundo da rede
    mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def malha(a, b, c, e, n, m):        # quadrilátero a-b (em cima) e c-e (embaixo)
        for k in range(n + 1):
            d.line([*mix(a, b, k / n), *mix(c, e, k / n)], fill=rede)
        for k in range(m + 1):
            d.line([*mix(a, c, k / m), *mix(b, e, k / m)], fill=rede)

    def lados(dx):
        p = lambda q, x=0, y=0: (q[0] + dx + x, q[1] - y)
        return p(tras, 0, h1), p(tras, 14, h1 - 5), p(tras), p(tras, f1, 0), p(frente, 0, h2), p(frente, 14, h2 - 6), p(frente), p(frente, f2, 0)

    def poste(x, y, h):
        d.rectangle([x - 2, y - h, x + 2, y], fill=branco)
        d.line([x + 2, y - h, x + 2, y], fill=sombra)

    a, a2, ap, af, b, b2, bp, bf = lados(0)
    d.polygon([ap, af, bf, bp], fill=(20, 60, 30, 70))
    malha(a, a2, ap, af, 4, 11)         # lateral de trás
    malha(a2, b2, af, bf, 10, 11)       # fundo
    malha(a, b, a2, b2, 10, 3)          # teto
    poste(*tras, h1)
    d.line([*a, *b], fill=branco, width=5)
    d.line([a[0], a[1] + 3, b[0], b[1] + 3], fill=sombra)
    a, a2, ap, af, b, b2, bp, bf = lados(80)
    malha(b, b2, bp, bf, 4, 12)         # lateral da frente
    poste(frente[0] + 80, frente[1], h2)
    im.save(os.path.join(RIO, "gol.png"), optimize=True)


# ------------------------------------------------------------------ mapa do Brasil (recorte leste)
LON0, LAT0, ESC = -62.5, -3.4, 12.2     # canto superior esquerdo e pixels por grau


def ponto(lon, lat):
    return (lon - LON0) * ESC, (LAT0 - lat) * ESC


COSTA = [(-44.3, -2.5), (-43.0, -2.4), (-41.3, -2.9), (-39.9, -2.9), (-38.5, -3.7), (-37.2, -4.8), (-36.0, -5.1), (-35.3, -5.3), (-35.0, -6.5),
         (-34.8, -7.6), (-34.9, -8.6), (-35.3, -9.4), (-36.3, -10.4), (-37.1, -11.1), (-37.6, -12.2), (-38.2, -12.9), (-38.6, -12.85), (-38.75, -13.2), (-39.0, -13.7),
         (-38.95, -14.8), (-39.0, -16.2), (-39.2, -17.4), (-39.7, -18.4), (-39.8, -19.6), (-40.3, -20.4), (-40.9, -21.4), (-41.0, -22.1), (-42.0, -22.95),
         (-43.1, -22.95), (-44.0, -23.05), (-44.7, -23.35), (-45.4, -23.8), (-46.4, -24.05), (-47.4, -24.7), (-48.4, -25.4), (-48.6, -26.5), (-48.6, -27.6),
         (-48.8, -28.5), (-49.8, -29.3), (-50.3, -30.4), (-51.2, -31.4), (-52.2, -32.2), (-53.4, -33.7)]
OESTE = [(-55.6, -30.9), (-57.6, -30.2), (-55.8, -28.2), (-53.8, -27.1), (-54.6, -25.6), (-54.3, -24.1), (-55.6, -23.0), (-57.9, -22.1), (-57.8, -20.0), (-58.4, -18.0), (-60.2, -16.3), (-62.5, -13.8)]
FRANCISCO = [(-46.0, -20.2), (-45.0, -18.2), (-44.6, -16.0), (-43.5, -13.8), (-42.8, -11.0), (-41.2, -9.6), (-40.3, -9.3), (-38.4, -9.3), (-36.4, -10.4)]


def mapa():
    W, H = 640, 360
    r = random.Random(3)
    im = Image.new("RGBA", (W, H), (26, 74, 128, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6):            # mar com ondinhas
        for x in range((y // 6 % 2) * 14, W, 28):
            if r.random() < .5:
                d.line([x, y, x + r.randint(3, 8), y], fill=(40, 98, 158, 255))
    costa = [ponto(*p) for p in COSTA]
    brasil = [(0, -10), (costa[0][0], -10), *costa, *[ponto(*p) for p in OESTE], (0, ponto(0, -13.8)[1])]
    sul = [costa[-1], ponto(-54.9, -34.9), ponto(-57.5, -34.4), (ponto(-58, -35)[0], H + 10), (-10, H + 10), (-10, ponto(0, -13)[1]), *[ponto(*p) for p in reversed(OESTE)]]

    def terra(pts, sombra):
        return [(x + sombra[0], y + sombra[1]) for x, y in pts]
    for k, c in ((9, (32, 86, 142, 255)), (6, (46, 112, 168, 255)), (3, (96, 168, 200, 255))):   # água rasa em volta da costa
        for p in (sul, brasil):
            d.line(p, fill=c, width=k * 2, joint="curve")
    d.polygon(sul, fill=(120, 116, 104, 255))
    d.polygon(terra(brasil, (2, 3)), fill=(20, 40, 60, 255))
    d.polygon(brasil, fill=(92, 160, 78, 255))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(brasil, fill=255)
    rel = im.copy()
    q = ImageDraw.Draw(rel)
    for _ in range(3800):               # relevo por bioma: amazônia, caatinga, cerrado e mata atlântica
        x, y = r.uniform(0, W), r.uniform(0, H)
        lon, lat = LON0 + x / ESC, LAT0 - y / ESC
        if lat > -13 and lon > -45.5:
            c = (206, 176, 96)
        elif lat > -11:
            c = (52, 128, 66)
        elif lon < -46 and lat > -21:
            c = (150, 172, 82)
        else:
            c = (74, 148, 72)
        k = r.uniform(.86, 1.12)
        a = r.uniform(3, 8)
        q.ellipse([x - a, y - a * .5, x + a, y + a * .5], fill=tuple(min(255, int(v * k)) for v in c) + (255,))
    for lon, lat in [(-44.5 + r.uniform(-1.3, 1.6), -22.3 + r.uniform(-.8, .7)) for _ in range(9)] + [(-43.4 + r.uniform(-.6, .6), -19 + r.uniform(-3, 3)) for _ in range(12)] + [(-41.4 + r.uniform(-.5, .5), -12.6 + r.uniform(-1.4, 1.4)) for _ in range(9)]:
        x, y = ponto(lon, lat)          # serras
        a = r.randint(4, 7)
        q.polygon([(x - a, y + a * .7), (x, y - a), (x + a, y + a * .7)], fill=(98, 108, 84, 255))
        q.polygon([(x, y - a), (x + a, y + a * .7), (x + 1, y + a * .7)], fill=(70, 78, 66, 255))
        q.point((x, y - a), fill=(240, 240, 232, 255))
    q.line([ponto(*p) for p in FRANCISCO], fill=(70, 150, 205, 255), width=2, joint="curve")
    im.paste(rel, (0, 0), m)
    d = ImageDraw.Draw(im)
    d.line(costa, fill=(248, 232, 176, 255), width=2, joint="curve")
    d.line([ponto(*p) for p in OESTE], fill=(60, 74, 56, 255), width=2, joint="curve")
    rio_, sp, ba = ponto(-43.2, -22.75), ponto(-46.63, -23.4), ponto(-38.6, -12.8)

    def rota(a, b, dob):                # rota tracejada entre cidades
        for k in range(0, 40, 2):
            pts = []
            for t in (k / 40, (k + 1) / 40):
                s = math.sin(t * math.pi) * dob
                pts.append((a[0] + (b[0] - a[0]) * t + s, a[1] + (b[1] - a[1]) * t + s * .3))
            d.line(pts, fill=(255, 250, 230, 255), width=2)
    rota(rio_, sp, 5)
    rota(sp, ba, -26)
    im.save(os.path.join(RAIZ, "assets", "mapa.png"), optimize=True)
    print("mapa: RJ", rio_, "SP", sp, "BA", ba)


if __name__ == "__main__":
    for nome in (sys.argv[1:] or ["rio", "gol", "mapa"]):
        globals()[nome]()
