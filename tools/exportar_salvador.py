"""Exporta os cenários de Salvador para assets/salvador (640x360, 1 unidade do jogo = 4/3 px).

Uso:  python tools/exportar_salvador.py [pelo] [longe] [descida] [baixa] [moto] [fonte]   (sem argumentos: tudo)
Mesma técnica do Rio: SVG rasterizado pelo Edge e reduzido a uma paleta de pixel art.
"""
import math
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "previas", "pixel"))
import conceito  # noqa: E402
import gerar as g  # noqa: E402
from gerar import Image, el, hd, lin, path, rect, tom, txt  # noqa: E402

DIR = os.path.join(RAIZ, "assets", "salvador")
INK = hd.INK
LARGURA, ALTURA, FOLGA = 6800, 760, 200     # mundo em SVG (2 = 1 unidade); FOLGA = céu extra para a subida
CREME, TELHA, VIDRO = "#fff8ea", "#c8643c", "#3f6f8c"
TRONCO = hd.grad("tro", "#a9784a", "#7a5230", 1)
CORES = ["#f2a93b", "#e8657a", "#f7d154", "#7fc97a", "#6cc3d8", "#f08a4b", "#b58bd6", "#f4a6b8", "#5fb7a0", "#e9d3a0"]


def smooth(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def gy(x):
    """Chão do Pelourinho: largo embaixo, ladeira subindo e as praças no alto."""
    return 400 - 160 * smooth((x - 1500) / 1200)


def b(x):
    return gy(x) - 50                       # pé das fachadas: sobra uma calçada larga na frente


# ------------------------------------------------------------------ peças
def traco(c, w=1.8):
    return f'stroke="{c}" stroke-width="{w}"'


def arco(x, y, w, h, c, ex=""):
    return path(f"M{x - w / 2:.1f} {y:.1f} V{y - h + w / 2:.1f} Q{x:.1f} {y - h - w * .12:.1f} {x + w / 2:.1f} {y - h + w / 2:.1f} V{y:.1f}Z", c, ex)


def telhado(x, w, topo):
    o = path(f"M{x - 7} {topo - 8} L{x + 9} {topo - 32} H{x + w - 9} L{x + w + 7} {topo - 8}Z", TELHA, traco("#7d3a22", 1.5))
    o += "".join(lin([(x + 12 + k, topo - 30), (x + 5 + k * 1.05, topo - 9)], "#9d4a2a", 1.3) for k in range(0, int(w - 16), 9))
    return o + lin([(x + 9, topo - 32), (x + w - 9, topo - 32)], "#e08a5c", 2.5)


def janela(x, y, sacada, r, folha):
    o = arco(x, y + 44, 22, 44, VIDRO, traco(CREME, 4)) + lin([(x, y + 4), (x, y + 44)], CREME, 2) + lin([(x - 10, y + 22), (x + 10, y + 22)], CREME, 1.6)
    if r.random() < .45:                    # venezianas abertas
        o += "".join(rect(x + s * 17 - 4, y + 6, 8, 36, folha, traco(tom(folha, .6), 1)) + "".join(rect(x + s * 17 - 3, y + 10 + k * 6, 6, 1.6, tom(folha, .7)) for k in range(5)) for s in (-1, 1))
    if sacada:
        o += rect(x - 19, y + 43, 38, 4, "#2b2b33") + "".join(rect(x - 18 + q * 6, y + 30, 2, 14, "#2b2b33") for q in range(7)) + rect(x - 19, y + 29, 38, 2, "#2b2b33")
        if r.random() < .5:
            o += "".join(el(x - 13 + k * 9, y + 29, 6, 5, r.choice(("#3f9a4d", "#58b45c", "#e8506a", "#ffcf3a"))) for k in range(4))
    return o


def casarao(x, base, w, h, c, r, sacada=False, placa="", toldo="", cauda=60):
    topo, folha = base - h, r.choice(("#1f7a5a", "#7a3b22", "#24508f", "#2f8f8a"))
    o = rect(x, topo, w, h + cauda, c, traco(tom(c, .5))) + rect(x + w * .86, topo, w * .14, h + cauda, "#000", 'opacity=".10"')
    for _ in range(5):                      # reboco gasto
        a, q = r.uniform(x + 6, x + w - 26), r.uniform(topo + 10, base - 70)
        o += path(f"M{a:.0f} {q:.0f} q12 -6 20 1 q4 8 -6 10 q-16 2 -14 -11Z", tom(c, r.choice((.86, 1.16))), 'opacity=".7"')
    o += rect(x - 4, topo - 9, w + 8, 11, CREME, traco("#a89b86", 1)) + telhado(x, w, topo) + rect(x, base - 72, w, 6, CREME)
    o += rect(x, topo, 5, h + cauda, CREME) + rect(x + w - 5, topo, 5, h + cauda, CREME)
    n = max(2, int(w // 42))
    for j in range(max(1, int((h - 76) // 64))):
        for k in range(n):
            o += janela(x + (k + .5) * w / n, topo + 14 + j * 64, sacada, r, folha)
    for k in range(n):
        X = x + (k + .5) * w / n
        porta = r.choice(("#1f7a5a", "#7a3b22", "#24508f", "#54331f"))
        o += arco(X, base, 27, 58, porta, traco(CREME, 4)) + lin([(X, base - 2), (X, base - 52)], tom(porta, .6), 2) + rect(X - 10, base - 28, 7, 22, tom(porta, .8)) + rect(X + 3, base - 28, 7, 22, tom(porta, .8))
    if toldo:
        o += "".join(path(f"M{x + 4 + k * 14} {base - 66} h14 l4 20 q-9 7 -18 0Z", toldo if k % 2 else "#fff", traco(INK, .8)) for k in range(int((w - 8) // 14)))
    if placa:
        t = min(15, (w - 14) / (len(placa) * .72))
        o += rect(x + 6, base - 84, w - 12, 20, "#3a2418", 'rx="3" ' + traco("#c9a15c", 2)) + txt(x + w / 2, base - 74 + t * .36, placa, round(t, 1), "#ffe9b8")
    return o


def igreja_azul(x, base):
    return f'<g transform="translate(0 {base - conceito.CH + 4})">' + conceito.igreja(x) + "</g>"


def igreja_ouro(x, base):
    """Igreja barroca de pedra clara, com volutas e dois torreões."""
    c, st = "#ecdcb6", traco("#8f7748", 2)
    o = rect(x, base - 200, 270, 260, c, st) + path(f"M{x + 66} {base - 200} Q{x + 62} {base - 236} {x + 92} {base - 238} Q{x + 98} {base - 276} {x + 135} {base - 284} Q{x + 172} {base - 276} {x + 178} {base - 238} Q{x + 208} {base - 236} {x + 204} {base - 200}Z", c, st)
    o += "".join(path(f"M{x + a} {base - 212} q{s * 4} -22 {s * 22} -18 q{s * -8} 4 {s * -4} 12Z", "#c9a45a", traco("#8f7748", 1)) for a, s in ((74, 1), (196, -1)))
    o += lin([(x + 135, base - 284), (x + 135, base - 312)], INK, 4) + lin([(x + 125, base - 302), (x + 145, base - 302)], INK, 4)
    for k in (0, 206):
        o += rect(x + k, base - 292, 64, 96, c, st) + arco(x + k + 32, base - 214, 26, 54, "#3a3446", traco("#c9a45a", 4)) + el(x + k + 32, base - 232, 8, 9, "#c9a15c", traco(INK, 1))
        o += path(f"M{x + k - 5} {base - 292} L{x + k + 12} {base - 322} Q{x + k + 32} {base - 352} {x + k + 52} {base - 322} L{x + k + 69} {base - 292}Z", "#d9c496", st) + lin([(x + k + 32, base - 338), (x + k + 32, base - 362)], INK, 3) + lin([(x + k + 25, base - 354), (x + k + 39, base - 354)], INK, 3)
        o += arco(x + k + 32, base - 104, 26, 56, VIDRO, traco("#c9a45a", 4)) + arco(x + k + 32, base, 34, 72, "#5a3420", traco("#c9a45a", 4))
    o += "".join(rect(x - 4, base - y, 278, 7, "#c9a45a", traco("#8f7748", 1)) for y in (204, 126)) + "".join(rect(x + a, base - 200, 7, 200, "#dcc792") for a in (64, 199))
    o += el(x + 135, base - 238, 17, 17, "#5a89a8", traco("#c9a45a", 4)) + "".join(arco(x + a, base - 138, 24, 50, VIDRO, traco("#c9a45a", 4)) for a in (100, 170))
    o += arco(x + 135, base, 58, 104, "#5a3420", traco("#c9a45a", 6)) + lin([(x + 135, base), (x + 135, base - 92)], "#3a2012", 3) + "".join(rect(x + a, base - y, 16, 24, "#7a4a2c") for a in (113, 141) for y in (34, 66))
    return o + rect(x - 14, base - 6, 298, 8, "#d9cfbd", st)


def cruzeiro(x, y):                          # cruz de pedra do largo
    st = traco("#7f746f", 1.5)
    return rect(x - 34, y - 14, 68, 16, "#cbbfae", st) + rect(x - 24, y - 34, 48, 22, "#d8cdbc", st) + path(f"M{x - 10} {y - 34} L{x - 6} {y - 140} H{x + 6} L{x + 10} {y - 34}Z", "#cbbfae", st) + rect(x - 30, y - 118, 60, 11, "#cbbfae", st) + rect(x - 5, y - 150, 10, 14, "#cbbfae", st)


def catedral(x, base):
    c, st = "#f6f1e4", traco("#9c927e", 2)
    o = rect(x, base - 190, 300, 250, c, st) + path(f"M{x + 80} {base - 190} L{x + 150} {base - 244} L{x + 220} {base - 190}Z", c, st) + rect(x - 5, base - 196, 310, 9, "#ddd3bd", st) + rect(x, base - 112, 300, 6, "#ddd3bd")
    for k in (0, 252):
        o += rect(x + k, base - 236, 48, 44, c, st) + arco(x + k + 24, base - 198, 20, 32, "#3a3446", traco("#c9b98f", 3)) + path(f"M{x + k - 3} {base - 236} L{x + k + 24} {base - 270} L{x + k + 51} {base - 236}Z", "#ddd3bd", st) + lin([(x + k + 24, base - 270), (x + k + 24, base - 286)], INK, 3)
    o += "".join(rect(x + a, base - 190, 6, 190, "#e4dac4") for a in (50, 100, 194, 246)) + "".join(arco(x + a, base - 124, 22, 46, VIDRO, traco("#c9b98f", 4)) for a in (28, 78, 150, 222, 272))
    return o + "".join(arco(x + a, base, w, h, "#6a3a22", traco("#c9b98f", 5)) for a, w, h in ((78, 34, 74), (150, 46, 94), (222, 34, 74))) + el(x + 150, base - 206, 12, 12, "#5a89a8", traco("#c9b98f", 3))


def fonte_praca(x, y):
    st, c = traco("#5f7a78", 1.5), "#7fa39c"
    o = el(x, y - 6, 92, 17, "#cbbfae", traco("#7f746f", 2)) + el(x, y - 9, 80, 12, "#5cc3dc") + rect(x - 9, y - 60, 18, 52, c, st) + path(f"M{x - 46} {y - 64} Q{x} {y - 38} {x + 46} {y - 64}Z", c, st) + el(x, y - 64, 46, 7, "#8fd8e8", st)
    o += rect(x - 5, y - 100, 10, 36, c, st) + path(f"M{x - 24} {y - 102} Q{x} {y - 86} {x + 24} {y - 102}Z", c, st) + el(x, y - 102, 24, 4, "#8fd8e8", st) + el(x, y - 116, 6, 9, c, st) + rect(x - 5, y - 112, 10, 12, c, st)
    return o + "".join(path(f"M{x + a} {y - 101} q{a * .5} 6 {a * .55} 34", "none", 'stroke="#dff6fb" stroke-width="2.5" opacity=".9"') for a in (-22, -12, 12, 22)) + "".join(path(f"M{x + a} {y - 62} q{a * .4} 8 {a * .5} 50", "none", 'stroke="#dff6fb" stroke-width="2.5" opacity=".9"') for a in (-42, -24, 24, 42))


def poste(x, y, h=150):
    return lin([(x, y), (x, y - h + 22)], "#26302e", 6) + rect(x - 9, y - 8, 18, 9, "#26302e") + path(f"M{x - 10} {y - h + 22} L{x - 13} {y - h - 2} H{x + 13} L{x + 10} {y - h + 22}Z", "#ffe9a0", traco(INK, 2)) + path(f"M{x - 16} {y - h - 2} L{x} {y - h - 18} L{x + 16} {y - h - 2}Z", "#26302e")


def fitas(x0, x1, y0, y1, r, queda=44):
    n = int(abs(x1 - x0) / 13)
    q = [(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n + queda * math.sin(math.pi * t / n)) for t in range(n + 1)]
    c = ("#f0463c", "#ffd21f", "#2fae5a", "#2f86e0", "#ff7ac0", "#ffffff", "#f58a1f")
    return lin(q, "#fff", 1.5) + "".join(path(f"M{X - 4:.1f} {Y:.1f} h8 l-1 {22 + k % 3 * 5} l-3 -5 l-4 5Z", c[k % 7]) for k, (X, Y) in enumerate(q))


def barraca(x, y, nome, cor):               # barraca de feira com toldo listrado
    o = "".join(rect(x + k, y - 92, 5, 92, "#8a6a50") for k in (4, 141)) + rect(x + 4, y - 38, 142, 34, "#fffdf6", traco(INK, 1.5)) + txt(x + 75, y - 15, nome, 17, cor)
    o += "".join(el(x + 18 + k * 16, y - 43, 8, 7, ("#c97a2c", "#e0913a")[k % 2], traco(INK, 1)) for k in range(8))
    return o + "".join(path(f"M{x - 10 + k * 17} {y - 92} L{x + 8 + k * 13.4} {y - 122} h13.4 L{x + 7 + k * 17} {y - 92} q-8.5 14 -17 0Z", cor if k % 2 else "#fff", traco(INK, 1)) for k in range(10))


def lojinha(x, y, r):                       # berimbaus e tambores à venda na calçada
    o = rect(x, y - 78, 96, 5, "#6a4630") + "".join(rect(x + k, y - 78, 5, 76, "#6a4630") for k in (0, 91))
    o += "".join(path(f"M{x + 14 + k * 15} {y - 72} q12 32 0 62", "none", f'stroke="{c}" stroke-width="3"') + lin([(x + 14 + k * 15, y - 72), (x + 14 + k * 15, y - 10)], "#eee", 1) + el(x + 12 + k * 15, y - 24, 5, 6, "#d08a3a", traco(INK, 1)) for k, c in enumerate(("#a8562a", "#2f8f5a", "#c8402c", "#e0a030", "#2f66c4")))
    return o + "".join(rect(x + 106 + k * 30, y - 34, 26, 34, c, traco(INK, 1.5)) + rect(x + 106 + k * 30, y - 24, 26, 6, "#ffd21f") + rect(x + 106 + k * 30, y - 15, 26, 6, "#2fae5a") + el(x + 119 + k * 30, y - 34, 13, 4, "#f6efdc", traco(INK, 1.2)) for k, c in enumerate(("#d8342c", "#24508f")))


def mural(x, base, w):                      # muro pintado atrás da roda
    r, h = random.Random(6), 236
    o = rect(x, base - h, w, h + 40, "#1f9fb0", traco(INK, 2)) + rect(x - 4, base - h - 8, w + 8, 10, CREME, traco("#a89b86", 1))
    o += path(f"M{x} {base} Q{x + w * .2} {base - 190} {x + w * .42} {base - 120} T{x + w} {base - 150} V{base}Z", "#f2a93b") + path(f"M{x} {base} Q{x + w * .3} {base - 120} {x + w * .55} {base - 80} T{x + w} {base - 100} V{base}Z", "#e8506a") + el(x + w * .82, base - 176, 34, 34, "#ffe14a")
    for _ in range(26):
        o += el(x + r.uniform(8, w - 8), base - r.uniform(8, h - 8), r.uniform(1.5, 4), r.uniform(1.5, 4), r.choice(("#fff", "#ffe14a", "#ff8fd0")), 'opacity=".9"')
    return o + txt(x + w / 2, base - 166, "CAPOEIRA", 58, "#fff", f'stroke="{INK}" stroke-width="11" paint-order="stroke"') + txt(x + w / 2, base - 126, "É GINGA NO PÉ", 28, "#ffe14a", f'stroke="{INK}" stroke-width="7" paint-order="stroke"')


def letreiro(x, y):                         # letras coloridas para foto
    c = ("#f0463c", "#ffd21f", "#2fae5a", "#2f86e0", "#ff7ac0", "#f58a1f", "#35b8d4", "#b58bd6")
    return rect(x - 26, y - 10, 440, 12, "#d9cfbd", traco("#8d8272")) + "".join(txt(x + 4 + k * 55, y - 10, L, 74, tom(c[k], .6)) + txt(x + k * 55, y - 13, L, 74, c[k], f'stroke="{INK}" stroke-width="3" paint-order="stroke"') for k, L in enumerate("SALVADOR"))


def entrada_elevador(x, base):
    """Portaria art déco de cima do elevador; o craque embarca na porta do meio."""
    c, st, ou = "#f3e2bd", traco("#a88a58", 2), "#c9a970"
    o = rect(x + 60, base - 300, 200, 130, c, st) + "".join(rect(x + 76 + k * 24, base - 288, 9, 110, ou) for k in range(8)) + rect(x + 96, base - 318, 128, 20, c, st) + rect(x + 126, base - 334, 68, 18, c, st)
    o += rect(x, base - 190, 320, 250, c, st) + rect(x - 8, base - 198, 336, 12, ou, st) + rect(x + 14, base - 176, 292, 34, "#1f4f66", 'rx="4" ' + traco(ou, 3)) + txt(x + 160, base - 151, "ELEVADOR LACERDA", 23, "#ffe9b8")
    o += "".join(rect(x + a, base - 138, 14, 138, ou) for a in (6, 92, 214, 300))
    o += "".join(rect(x + a, base - 120, 56, 78, "#7fb6cc", traco("#6b5a3a", 3)) + lin([(x + a + 28, base - 120), (x + a + 28, base - 42)], "#6b5a3a", 2) for a in (30, 234))
    o += rect(x + 112, base - 126, 96, 126, "#26323c", traco("#6b5a3a", 4)) + rect(x + 118, base - 120, 84, 120, "#ffe7a8") + rect(x + 118, base - 120, 84, 120, "#b98a4a", 'opacity=".25"') + path(f"M{x + 150} {base - 132} h20 l-10 8Z", "#f0463c")
    return o + "".join(rect(x + 112 - k * 8, base - 2 + k * 7, 96 + k * 16, 8, ("#e4d9c4", "#cfc3ab")[k % 2], traco("#a89b86", 1)) for k in range(3))


def balaustrada(x0, x1, y):
    o = rect(x0, y - 10, x1 - x0, 12, CREME, traco("#a89b86", 1.5)) + rect(x0, y - 52, x1 - x0, 9, CREME, traco("#a89b86", 1.5))
    return o + "".join(path(f"M{k} {y - 43} h8 q5 16 -1 33 h-6 q-6 -17 -1 -33Z", CREME, traco("#b9ab94", 1)) for k in range(int(x0) + 8, int(x1) - 8, 20))


# ------------------------------------------------------------------ o tour
def pelourinho():
    r, o = random.Random(33), ""
    d = hd.grad("cal", "#d8cdbf", "#c2b5a6") + hd.grad("ped", "#a69a92", "#786d69") + TRONCO
    # telhados e torres atrás, em cor lavada
    x = -30
    while x < 5620:
        w, base = r.randint(70, 120), b(x + 50)
        c, h = tom(r.choice(CORES), 1.5), r.randint(226, 300)
        if not (560 < x + w and x < 830 or 3010 < x + w and x < 3330 or 4500 < x):
            o += rect(x, base - h, w, h, c, traco("#b7a48e", 1)) + path(f"M{x - 5} {base - h} L{x + 10} {base - h - 22} H{x + w - 10} L{x + w + 5} {base - h}Z", "#dc9a7c") + "".join(arco(x + k, base - h + 46, 14, 28, "#8fb0c0") for k in range(18, w - 10, 28))
        x += w + r.randint(0, 40)

    def fila(lista):
        nonlocal o
        for x0, w, h, c, sac, placa, toldo in lista:
            o += casarao(x0, b(x0 + w / 2), w, h, CORES[c], r, sac, placa, toldo)
    # 1. Largo do Pelourinho
    fila([(-20, 130, 196, 0, 1, "CASA DO AXÉ", ""), (110, 96, 240, 1, 0, "", ""), (206, 150, 210, 4, 1, "", ""), (356, 110, 250, 2, 0, "", ""), (466, 126, 200, 3, 1, "MOQUECARIA", "#2f86e0"),
          (836, 108, 232, 5, 1, "", ""), (944, 156, 206, 6, 0, "CASA DE CULTURA", ""), (1100, 100, 250, 2, 1, "", ""), (1200, 140, 200, 7, 0, "SORVETE DE UMBU", "#2fae5a"), (1340, 122, 236, 8, 1, "", "")])
    o += igreja_azul(618, b(700))
    # 2. Ladeira: as casas sobem junto com a rua
    x, k = 1462, 0
    nomes = {1: "BERIMBAU & CIA", 4: "ATELIÊ", 6: "TEMPERO DA BAHIA", 9: "RENDAS"}
    while x < 2700:
        w = (112, 134, 98, 122, 104)[k % 5]
        o += casarao(x, b(x + w / 2), w, 190 + (k * 37) % 62, CORES[(k * 3 + 1) % 10], r, k % 2 == 0, nomes.get(k, ""), "#f58a1f" if k in (1, 6) else "", 90)
        x, k = x + w, k + 1
    # 3. Largo do Cruzeiro: igreja de ouro e a roda de capoeira
    fila([(x, 3020 - x, 214, 4, 1, "", ""), (3330, 126, 226, 0, 1, "MUSEU", ""), (3456, 104, 196, 7, 0, "", ""), (3560, 110, 240, 3, 1, "", ""), (4260, 130, 212, 1, 1, "CASA DO BATUQUE", "#ffd21f"), (4390, 116, 246, 2, 0, "", ""), (4506, 104, 200, 5, 1, "", "")])
    o += igreja_ouro(3040, b(3100)) + mural(3676, b(3700), 580)
    # 4. Terreiro de Jesus: catedral, fonte, árvores e baianas
    o += catedral(4680, b(4700))
    fila([(5010, 150, 198, 9, 1, "ESCOLA DE DANÇA", ""), (5160, 104, 230, 6, 0, "", ""), (5500, 118, 204, 8, 1, "", "")])
    # 5. Praça do elevador, aberta para a baía
    o += balaustrada(5618, 6330, b(6000) + 4) + balaustrada(6690, 6810, b(6000) + 4)
    o += entrada_elevador(6350, b(6400))
    # calçada larga, meio-fio e pedras
    P = [(k, gy(k)) for k in range(-20, LARGURA + 21, 20)]
    faixa = lambda dy: "M" + " L".join(f"{a} {q + dy:.1f}" for a, q in P)
    o += path(faixa(-50) + f" L{LARGURA + 20} {ALTURA} L-20 {ALTURA}Z", "url(#cal)", traco("#8d8272", 1.5))
    for j in range(3):                      # lajotas
        for k in range(0, LARGURA, 46):
            X = k + (j % 2) * 23
            if r.random() < .55:
                o += path(f"M{X} {gy(X) - 47 + j * 15:.1f} L{X + 44} {gy(X + 44) - 47 + j * 15:.1f} v13 L{X} {gy(X) - 34 + j * 15:.1f}Z", r.choice(("#cdbfae", "#ddd2c4", "#c6b8a8")), 'opacity=".8"')
    o += path(faixa(-4) + " L" + " L".join(f"{a} {q + 6:.1f}" for a, q in reversed(P)) + "Z", "#eee4d2", traco("#8d8272", 1.2))
    o += path(faixa(6) + f" L{LARGURA + 20} {ALTURA} L-20 {ALTURA}Z", "url(#ped)")
    for j in range(20):
        for k in range(-1, LARGURA // 34 + 1):
            X = k * 34 + (j % 2) * 17 + r.uniform(-2, 2)
            o += rect(X, gy(X + 14) + 9 + j * 17, 30, 14, tom("#9d9189", r.uniform(.84, 1.15)), 'rx="7"')
    # o que fica na calçada
    y = lambda q: gy(q) - 24
    for q in (90, 540, 900, 1430, 1760, 2160, 2560, 3400, 3640, 4300, 4620, 5340, 5640, 6240):
        o += poste(q, y(q) + 4)
    o += lojinha(1010, y(1050), r) + lojinha(2440, y(2470) + 8, r) + cruzeiro(3180, y(3180) + 10) + barraca(210, y(280), "TAPIOCA", "#2fae5a")
    for q in (4650, 5160, 5570):
        o += hd.palmeira(q, y(q), 250)
    o += fonte_praca(5230, y(5230) + 6) + barraca(4985, y(5050), "ACARAJÉ", "#d8342c") + barraca(5390, y(5430), "COCADA", "#2f86e0") + letreiro(5800, y(5900) + 8)
    # bandeirolas de fitas por cima da rua
    for x0, x1 in ((20, 470), (470, 900), (930, 1400), (1560, 1960), (1960, 2360), (2360, 2700), (3380, 3700), (4230, 4580), (5020, 5480)):
        o += fitas(x0, x1, gy(x0) - 236, gy(x1) - 236, r)
    return d, f'<g transform="translate(0 {FOLGA})">{o}</g>'


# ------------------------------------------------------------------ baía ao longe
def saveiro(x, y, e, c="#a3432c"):
    return path(f"M{x - 26 * e} {y} H{x + 28 * e} L{x + 18 * e} {y + 12 * e} H{x - 18 * e}Z", c, traco(INK, 1)) + path(f"M{x} {y - 4} V{y - 60 * e} L{x + 30 * e} {y - 8}Z M{x - 4} {y - 6} V{y - 44 * e} L{x - 22 * e} {y - 8}Z", "#fffaf0", traco("#c9bda5", 1))


def mar(w, y0, y1, r, n):
    return rect(0, y0, w, y1 - y0, "url(#mar)") + "".join(lin([(x := r.uniform(0, w), q := y0 + (y1 - y0) * r.random() ** 1.5), (x + r.uniform(8, 26), q)], "#c8f1f7", 2, 'opacity=".8"') for _ in range(n))


def forte(x, y, e=1):                       # forte redondo no meio da baía
    st = traco("#8f7f62", 1.5)
    return f'<g transform="translate({x} {y}) scale({e})">' + path("M-86 14 Q0 30 86 14 L78 -18 Q0 -34 -78 -18Z", "#e6d8b8", st) + el(0, -18, 78, 13, "#cfc09c", st) + path("M-28 -18 V-44 H28 V-18Z", "#efe4ca", st) + "".join(rect(-70 + k * 20, -8, 8, 8, "#6a5c44") for k in range(8)) + lin([(0, -44), (0, -78)], INK, 2) + path("M0 -78 h22 v13 h-22Z", "#2f86e0") + "</g>"


def longe():
    r = random.Random(14)
    d = hd.grad("mar", "#43bfd8", "#1a86ba") + hd.grad("mo", "#7fb39a", "#a9cfba")
    o = path("M560 236 Q800 196 1060 226 T1700 214 V260 H560Z", "#8fbfc0") + path("M980 240 Q1180 214 1420 240Z", "#6fae98") + mar(1700, 238, 640, r, 170)
    o += forte(980, 292, .8) + "".join(saveiro(x, y, e) for x, y, e in ((760, 276, .6), (1130, 330, .9), (1270, 268, .5), (1440, 300, .7), (1580, 350, 1), (860, 360, 1)))
    o += path("M-10 640 V236 Q120 190 260 214 T520 236 Q620 262 660 330 Q690 420 700 640Z", "url(#mo)")
    x = -10
    while x < 610:                          # cidade alta no morro
        w, y = r.randint(22, 40), 246 + r.randint(0, 60) + max(0, x - 430) * .45
        c = tom(r.choice(CORES), 1.35)
        o += rect(x, y, w, 420, c, traco(tom(c, .8), 1)) + path(f"M{x - 2} {y} L{x + 5} {y - 9} H{x + w - 5} L{x + w + 2} {y}Z", "#d98a68") + "".join(rect(x + 5 + i * 9, y + 8 + j * 14, 4, 7, "#7f9fb0") for i in range(max(1, (w - 6) // 9)) for j in range(5))
        x += w + r.randint(0, 5)
    for x in (70, 340):                     # torres de igreja
        o += "".join(rect(x + k, 176, 18, 90, "#fbf4e2", traco("#c0b394", 1)) + path(f"M{x + k - 2} 176 L{x + k + 9} 152 L{x + k + 20} 176Z", "#e8dcc0") + rect(x + k + 6, 186, 6, 12, "#6a6470") for k in (0, 46)) + rect(x + 18, 204, 28, 60, "#fbf4e2", traco("#c0b394", 1))
    for _ in range(60):
        o += el(r.uniform(0, 660), r.uniform(300, 360), r.uniform(9, 18), r.uniform(7, 12), r.choice(("#5fa673", "#4f9666", "#78b886")))
    return d, o


# ------------------------------------------------------------------ descida e cidade baixa
def mercado(x, base, w=420):
    c, st = "#f2c95c", traco("#9a7424", 2)
    o = rect(x, base - 120, w, 130, c, st) + rect(x - 5, base - 127, w + 10, 9, CREME, st) + path(f"M{x + w / 2 - 60} {base - 126} L{x + w / 2} {base - 162} L{x + w / 2 + 60} {base - 126}Z", c, st) + rect(x, base - 64, w, 6, CREME)
    n = w // 42
    o += "".join(arco(x + 21 + k * 42, base - 72, 20, 38, VIDRO, traco(CREME, 3)) + arco(x + 21 + k * 42, base, 25, 52, "#2f6d5a", traco(CREME, 3)) for k in range(n))
    return o + rect(x + w / 2 - 100, base - 118, 200, 20, "#7a3b22", 'rx="3" ' + traco("#ffe9b8", 2)) + txt(x + w / 2, base - 102, "MERCADO DO PORTO", 17, "#ffe9b8")


def descida():
    """Vista da cabine: baía lá em cima e a rua da cidade baixa no fim (o pé pisa em y = 1064)."""
    r = random.Random(8)
    d = hd.grad("ce", "#2f9be0", "#d9f3fb") + hd.grad("mar", "#43bfd8", "#1583b8")
    o = rect(0, 0, 960, 320, "url(#ce)") + el(780, 90, 40, 40, "#fff6c9") + "".join(el(x, y, a, 14, "#fff", 'opacity=".9"') + el(x - 14, y - 12, a * .5, 17, "#fff", 'opacity=".9"') for x, y, a in ((180, 90, 66), (560, 150, 60)))
    o += path("M0 320 Q300 262 620 300 T960 290 V330 H0Z", "#8fbfc0") + f'<g transform="translate(0 318)">{mar(960, 0, 480, r, 90)}</g>' + forte(610, 430, 1.1) + "".join(saveiro(x, y, e) for x, y, e in ((420, 380, .6), (820, 420, .8), (700, 560, 1.2), (480, 620, 1.3), (880, 640, 1.4)))
    x = -20
    while x < 960:                          # telhados do comércio
        w, y = r.randint(80, 130), 730 + r.randint(0, 50)
        c = tom(r.choice(CORES), 1.15)
        o += rect(x, y, w, 260, c, traco(tom(c, .6), 1.5)) + path(f"M{x - 5} {y} L{x + 14} {y - 24} H{x + w - 14} L{x + w + 5} {y}Z", TELHA, traco("#7d3a22", 1.2)) + "".join(rect(x + 12 + i * 24, y + 16 + j * 34, 12, 20, VIDRO, traco(CREME, 2.5)) for i in range((w - 14) // 24) for j in range(4))
        x += w
    o += mercado(520, 986) + rect(0, 984, 960, 20, "#d9cfbd", traco("#8d8272")) + rect(0, 1000, 960, 140, "#5d5b66") + rect(0, 1000, 960, 6, "#c5beb2") + "".join(rect(k * 120 + 20, 1096, 64, 6, "#ffd23a") for k in range(8))
    return d, o + poste(480, 1000) + rect(866, 826, 6, 176, "#30343f") + rect(806, 782, 126, 46, "#ff7414", 'rx="6" ' + traco(INK, 2)) + txt(869, 802, "PONTO DE", 14, "#fff") + txt(869, 820, "MOTOTÁXI", 18, "#fff")


BAIXA = 6960


def torre_farol(x, y):
    return path(f"M{x - 80} {y + 14} Q{x} {y - 34} {x + 90} {y + 14}Z", "#7d9a5c") + path(f"M{x - 18} {y} L{x - 12} {y - 150} H{x + 12} L{x + 18} {y}Z", "#fff", traco(INK, 1.5)) + "".join(path(f"M{x - 12.5 - k * 1.2:.1f} {y - 128 + k * 40} H{x + 12.5 + k * 1.2:.1f} v18 H{x - 13.4 - k * 1.2:.1f}Z", "#23232b") for k in range(3)) + rect(x - 15, y - 168, 30, 18, "#ffe58a", traco(INK, 1.5)) + path(f"M{x - 19} {y - 168} L{x} {y - 186} L{x + 19} {y - 168}Z", "#d3302c", traco(INK, 1))


def fonte_nova(x, base):                    # o estádio visto da rua
    st = traco("#7f8894", 2)
    o = path(f"M{x} {base} L{x + 26} {base - 170} Q{x + 420} {base - 236} {x + 814} {base - 170} L{x + 840} {base}Z", "#eef0f2", st)
    o += "".join(path(f"M{x + 40 + k * 48} {base} l{(k - 8) * -1.4} -160 h12 l{(k - 8) * 1.4} 160Z", "#c3cad4") for k in range(16)) + "".join(rect(x + 18, base - q, 804, 9, "#aeb7c4") for q in (56, 108))
    o += path(f"M{x - 34} {base - 166} Q{x + 420} {base - 292} {x + 874} {base - 166} L{x + 846} {base - 150} Q{x + 420} {base - 262} {x - 6} {base - 150}Z", "#ffffff", st) + "".join(lin([(x + 20 + k * 80, base - 172 - 52 * math.sin(math.pi * (k + .4) / 10.6)), (x + 34 + k * 78, base - 152 - 48 * math.sin(math.pi * (k + .4) / 10.6))], "#9aa4b2", 3) for k in range(11))
    return o + rect(x + 270, base - 104, 300, 46, "#1f4f9c", 'rx="6" ' + traco("#fff", 3)) + txt(x + 420, base - 70, "FONTE NOVA", 38, "#fff") + "".join(arco(x + 330 + k * 60, base, 40, 52, "#26323c", traco("#fff", 3)) for k in range(4)) + "".join(lin([(x + 40 + k * 95, base - 214 - 30 * math.sin(k)), (x + 40 + k * 95, base - 176)], INK, 2) + path(f"M{x + 40 + k * 95} {base - 214 - 30 * math.sin(k):.0f} h26 v15 h-26Z", ("#f0463c", "#2f86e0", "#ffd21f")[k % 3]) for k in range(9))


def baixa():
    """Caminho da moto: porto, avenida à beira-mar com o farol, dique e o estádio."""
    r, B = random.Random(17), 380
    d, o = hd.grad("asf", "#625f6b", "#403e49") + hd.grad("lag", "#5cc3dc", "#2f93b8") + TRONCO, ""
    o += mercado(330, B)
    for x, w, h, c, p in ((-20, 130, 190, 4, ""), (110, 110, 226, 1, ""), (220, 104, 178, 0, ""), (760, 118, 210, 5, "CAIS DO SABOR"), (878, 128, 184, 8, ""), (1006, 104, 228, 2, ""), (1110, 140, 196, 6, "REDES E CIA")):
        o += casarao(x, B, w, h, CORES[c], r, c % 2 == 0, p, "", 6)
    # beira-mar aberta: o mar é a camada de trás
    o += path(f"M1250 {B} V{B - 30} Q1900 {B - 44} 3500 {B - 30} V{B}Z", "#f3dca6", traco("#cdb074", 1.5)) + torre_farol(2612, B - 34) + balaustrada(1250, 3500, B + 4)
    for x in (1330, 1560, 1800, 2060, 2280, 2760, 2980, 3200, 3420):
        o += hd.palmeira(x, B + 2, 210 + x % 50)
    o += barraca(1650, B + 4, "ÁGUA DE COCO", "#2fae5a").replace('font-size="17"', 'font-size="14"') + barraca(2860, B + 4, "ACARAJÉ", "#d8342c")
    for x, w, h, c, p in ((3500, 120, 216, 3, ""), (3620, 136, 188, 7, "PADARIA DO ZÉ"), (3756, 108, 236, 0, ""), (3864, 126, 200, 4, "")):
        o += casarao(x, B, w, h, CORES[c], r, c % 2 == 1, p, "", 6)
    # dique: lago, pedalinhos e mata em volta
    o += path(f"M3990 {B - 96} Q4300 {B - 150} 4700 {B - 116} T5560 {B - 110} V{B}H3990Z", "#4f9a62") + "".join(el(r.uniform(4000, 5560), B - r.uniform(86, 136), r.uniform(20, 38), r.uniform(15, 26), r.choice(("#3f8a52", "#58a868", "#6cb878", "#347a48"))) for _ in range(120))
    o += path(f"M3990 {B - 84} H5560 V{B}H3990Z", "url(#lag)") + "".join(lin([(x := r.uniform(4000, 5520), y := r.uniform(B - 78, B - 20)), (x + 22, y)], "#c8f1f7", 2) for _ in range(70))
    for x, c in ((4240, "#fff"), (4760, "#ffd23a"), (5230, "#ff8fb0")):   # pedalinho em forma de cisne
        o += path(f"M{x - 34} {B - 44} H{x + 30} L{x + 20} {B - 26} H{x - 26}Z", c, traco(INK, 1.5)) + path(f"M{x + 20} {B - 42} Q{x + 42} {B - 62} {x + 28} {B - 84} Q{x + 34} {B - 96} {x + 44} {B - 86}", "none", f'stroke="{INK}" stroke-width="11" stroke-linecap="round"') + path(f"M{x + 20} {B - 42} Q{x + 42} {B - 62} {x + 28} {B - 84} Q{x + 34} {B - 96} {x + 44} {B - 86}", "none", f'stroke="{c}" stroke-width="7" stroke-linecap="round"') + rect(x + 42, B - 88, 9, 5, "#f58a1f")
    o += balaustrada(3990, 5560, B + 4)
    for x in (4060, 4480, 4980, 5420):
        o += hd.palmeira(x, B + 2, 200 + x % 40)
    o += rect(5560, B - 60, 1420, 64, "#58a868") + "".join(el(r.uniform(5560, 6960), B - r.uniform(40, 70), r.uniform(20, 36), r.uniform(14, 24), r.choice(("#3f8a52", "#58a868", "#6cb878"))) for _ in range(70)) + fonte_nova(5990, B)
    for x in range(200, BAIXA, 460):
        o += poste(x, B + 6, 170)
    # calçada e pista
    o += rect(0, B - 2, BAIXA, 26, "#ddd2c0", traco("#8d8272")) + "".join(rect(k, B + 2, 26, 8, "#c8bba6") for k in range(0, BAIXA, 52)) + "".join(rect(k + 26, B + 12, 26, 8, "#c8bba6") for k in range(0, BAIXA, 52)) + rect(0, B + 24, BAIXA, 7, "#b3a994") + rect(0, B + 31, BAIXA, 140, "url(#asf)")
    return d, o + "".join(rect(k, 462, 70, 5, "#ffd23a") for k in range(20, BAIXA, 150)) + "".join(rect(r.uniform(0, BAIXA), r.uniform(418, 535), r.uniform(8, 30), 2, "#716e7a") for _ in range(420))


# ------------------------------------------------------------------ exportação
def gravar(nome, w, h, d, o, cores, tam=None, partes=1):
    """Rasteriza (em partes, se for largo), reduz a paleta e grava em assets/salvador."""
    passo, fim = math.ceil(w / partes), Image.new("RGBA", tam or (round(w * g.S), round(h * g.S)), (0, 0, 0, 0))
    for k in range(partes):
        n = f"ssa_{nome}_{k}"
        hd.raster(n, passo, h, d, f'<g transform="translate({-k * passo} 0)">{o}</g>', 4 / 3)
        g.pixelar(n, *(tam or (round(passo * g.S), round(h * g.S))), cores)
        fim.paste(Image.open(os.path.join(g.CAM, n + ".png")), (round(k * passo * g.S), 0))
    fim.save(os.path.join(DIR, nome + ".png"), optimize=True)
    print(nome, fim.size)


TAREFAS = {
    "pelo": lambda: gravar("mundo", LARGURA, ALTURA, *pelourinho(), 210, partes=2),
    "longe": lambda: gravar("longe", 1700, 640, *longe(), 150),
    "descida": lambda: gravar("descida", 960, 1140, *descida(), 150),
    "baixa": lambda: gravar("baixa", BAIXA, 540, *baixa(), 200, partes=2),
    "moto": lambda: gravar("moto", 212, 122, *conceito.moto(), 20, (169, 97)),
    "fonte": lambda: g.estadio(1280, g.FONTE).save(os.path.join(DIR, "fonte.png"), optimize=True),
}

if __name__ == "__main__":
    os.makedirs(DIR, exist_ok=True)
    os.makedirs(g.CAM, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda n: TAREFAS[n](), sys.argv[1:] or TAREFAS))
