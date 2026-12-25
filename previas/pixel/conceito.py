"""Imagens-conceito de São Paulo e Salvador (só para aprovação; nada daqui está no jogo).
Uso: python conceito.py   -> 11-sao-paulo.png e 12-salvador.png"""
import math
import os
import random

import gerar as g
from gerar import Image, ImageDraw, el, hd, lin, path, rect, tom, txt

INK, CH = hd.INK, 402           # topo do chão em unidades do SVG (o craque pisa em 464)


def janelas(x, y, w, h, c, r, px=13, py=17, a=7, b=9):
    return "".join(rect(i, j, a, b, r.choice(c)) for j in range(int(y), int(y + h - b), py) for i in range(int(x), int(x + w - a), px))


def predio(x, base, w, h, c, r, vid=("#5f87a6", "#86b3cc", "#d9edf5")):
    o = rect(x, base - h, w, h, c, f'stroke="{tom(c, .6)}" stroke-width="1.5"') + rect(x + w * .8, base - h, w * .2, h, tom(c, .8))
    return o + janelas(x + 6, base - h + 10, w - 8, h - 14, vid, r) + rect(x - 2, base - h - 4, w + 4, 6, tom(c, 1.2))


def sao_paulo():
    r = random.Random(12)
    d = hd.grad("ce", "#5f8fc4", "#f4dcc0") + hd.grad("asf", "#5d5b66", "#3f3d48")
    o = rect(0, 0, 960, 540, "url(#ce)") + el(700, 120, 60, 60, "#fff1c9", 'opacity=".8"')
    for x, y, a in ((120, 70, 70), (430, 50, 90), (840, 60, 60)):
        o += el(x, y, a, 16, "#fff", 'opacity=".75"') + el(x + 20, y - 12, a * .5, 18, "#fff", 'opacity=".75"')
    x = -10
    while x < 960:                                  # horizonte
        w = r.randint(28, 52)
        o += rect(x, CH - (h := r.randint(150, 260)), w, h, r.choice(("#a9b7cc", "#b6c1d2", "#9dadc6")))
        x += w
    for x, h in ((250, 395), (806, 380)):           # antenas da avenida
        o += path(f"M{x - 16} {CH - 230} L{x} {CH - h} L{x + 16} {CH - 230}", "none", 'stroke="#d8503c" stroke-width="3"')
        for k in range(8):
            y = CH - 240 - k * 18
            a = 15 * (1 - k / 9)
            o += lin([(x - a, y), (x + a, y - 14)], "#f4f4f4" if k % 2 else "#d8503c", 2) + lin([(x + a, y), (x - a, y - 14)], "#d8503c", 2)
    for x, w, h, c in ((-20, 84, 250, "#c9b9a4"), (66, 70, 300, "#8fa3b8"), (214, 74, 238, "#d8cbb8"), (640, 76, 265, "#b98a72"), (718, 66, 215, "#dcd6cc"), (786, 80, 292, "#7f94ad"), (868, 100, 240, "#cbb8a0")):
        o += predio(x, CH, w, h, c, r)
    # prédio curvo de brises
    o += "".join(path(f"M130 {CH - 200 + k * 13} q45 -16 90 0", "none", f'stroke="{"#efe9dd" if k % 2 else "#a79f92"}" stroke-width="8"') for k in range(15))
    # museu suspenso de pilares vermelhos
    o += rect(300, 250, 330, 8, "#8e1f1c") + rect(312, 258, 306, 66, "#46525f", f'stroke="{INK}" stroke-width="2"') + "".join(rect(318 + k * 20, 264, 15, 54, r.choice(("#7fa9c4", "#a5cbdc", "#6b93b0"))) for k in range(15))
    o += rect(296, 236, 338, 20, "#d3302c", f'stroke="{INK}" stroke-width="2"') + rect(296, 322, 338, 14, "#d3302c", f'stroke="{INK}" stroke-width="2"')
    for x in (296, 612):
        o += rect(x, 236, 22, CH - 236, "#d3302c", f'stroke="{INK}" stroke-width="2"') + rect(x + 15, 240, 6, CH - 242, "#a3211f")
    o += rect(318, 336, 294, CH - 336, "#6f7a86", 'opacity=".55"')
    # muro grafitado
    o += rect(-10, 312, 300, 82, "#22b8a6", f'stroke="{INK}" stroke-width="2"') + path("M-10 394 Q60 300 130 350 T290 320 V394Z", "#ff5f8f") + path("M-10 394 Q90 340 170 380 T290 360 V394Z", "#ffd23a")
    o += txt(140, 368, "SAMPA", 54, "#fff", f'stroke="{INK}" stroke-width="10" paint-order="stroke"')
    # ipê-roxo
    for x, h in ((686, 150), (920, 130)):
        o += path(f"M{x - 5} {CH - 6} Q{x - 2} {CH - h * .5} {x - 14} {CH - h} L{x} {CH - h * .7} L{x + 16} {CH - h} Q{x + 2} {CH - h * .5} {x + 6} {CH - 6}Z", "#6b4a3a")
        o += "".join(el(x + r.uniform(-46, 46), CH - h - r.uniform(-24, 46), r.uniform(10, 20), r.uniform(8, 15), r.choice(("#c04fc0", "#d977d8", "#a13aa6", "#e79be6"))) for _ in range(34))
    # ponto de ônibus
    o += rect(700, 300, 150, 8, "#30343f") + rect(706, 308, 6, 92, "#30343f") + rect(838, 308, 6, 92, "#30343f") + rect(712, 314, 126, 60, "#a8d4e4", 'opacity=".55"') + rect(724, 372, 100, 8, "#d3302c")
    o += lin([(872, CH - 4), (872, 268)], "#30343f", 5) + rect(850, 252, 44, 34, "#1f63c0", 'rx="5"') + txt(872, 273, "ÔNIBUS", 9, "#fff")
    # calçada geométrica preta e branca
    o += rect(0, CH - 8, 960, 9, "#d7d2c8", 'stroke="#8d8272"') + rect(0, CH, 960, 74, "#ece8df")
    for j in range(3):
        for k in range(-1, 21):
            X, Y = k * 50 + (j % 2) * 25, CH + j * 25
            o += path(f"M{X} {Y} h25 l12 12 h-25 v13 h-12Z", "#33313a")
    o += rect(0, CH + 74, 960, 7, "#c5beb2") + rect(0, CH + 81, 960, 70, "url(#asf)") + "".join(rect(k * 120 + 20, 520, 64, 6, "#ffd23a") for k in range(8))
    return d, o


def onibus():
    c, st = "#d3302c", f'stroke="{INK}" stroke-width="3"'
    o = rect(4, 6, 372, 126, c, st + ' rx="12"') + rect(6, 96, 368, 14, "#fff") + rect(6, 110, 368, 5, "#f4b72a")
    for k in range(4):
        o += rect(18 + k * 66, 34, 58, 48, "#a9def0", st + ' rx="4"')
    o += rect(284, 34, 40, 92, "#a9def0", st + ' rx="4"') + lin([(304, 36), (304, 124)], INK, 2) + path("M332 34 H364 Q372 36 372 48 V84 H332Z", "#c9effa", st)
    o += rect(84, 11, 206, 18, "#1c1c22", 'rx="3"') + txt(187, 26, "10  ESTÁDIO", 15, "#ffb52e") + rect(360, 92, 14, 12, "#fff2b0", st)
    for x in (76, 246):
        o += el(x, 132, 25, 25, "#1b1b22") + el(x, 132, 11, 11, "#b9bec8")
    return "", o


def taxi():
    st = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round"'
    o = path("M6 66 Q8 48 34 46 L58 20 Q62 14 74 14 H140 Q150 14 158 22 L184 46 Q214 50 216 66 V84 H6Z", "#f6f6f2", st)
    o += path("M62 46 L78 24 H106 V46Z M114 24 H138 Q144 24 150 30 L166 46 H114Z", "#9fd8ec", st) + rect(6, 62, 210, 6, "#2f66c4") + rect(94, 2, 40, 13, "#ffd23a", st + ' rx="3"') + txt(114, 13, "TÁXI", 11, INK)
    for x in (50, 172):
        o += el(x, 84, 17, 17, "#1b1b22") + el(x, 84, 7, 7, "#b9bec8")
    return "", o + rect(206, 54, 9, 8, "#fff2b0", st)


def casarao(x, w, h, c, r, tipo=0):
    b, st = CH - 4, f'stroke="{tom(c, .55)}" stroke-width="1.8"'
    o = rect(x, b - h, w, h, c, st) + rect(x - 3, b - h - 8, w + 6, 10, "#fff8ea", 'stroke="#a89b86" stroke-width="1"')
    o += path(f"M{x - 6} {b - h - 8} L{x + 8} {b - h - 30} H{x + w - 8} L{x + w + 6} {b - h - 8}Z", "#c8643c", 'stroke="#7d3a22" stroke-width="1.5"') + "".join(lin([(x + 10 + k, b - h - 28), (x + 4 + k * 1.05, b - h - 9)], "#9d4a2a", 1.3) for k in range(0, int(w - 14), 9))
    n = max(2, int(w // 40))
    for j in range(int((h - 78) // 66) + 1):
        for k in range(n):
            X, Y = x + (k + .5) * w / n, b - h + 16 + j * 66
            o += path(f"M{X - 11} {Y + 44} V{Y + 10} Q{X} {Y - 4} {X + 11} {Y + 10} V{Y + 44}Z", "#3f6f8c", 'stroke="#fff8ea" stroke-width="4"') + lin([(X, Y + 4), (X, Y + 44)], "#fff8ea", 2)
            if tipo:
                o += rect(X - 16, Y + 42, 32, 4, "#2b2b33") + "".join(rect(X - 15 + q * 6, Y + 32, 2, 11, "#2b2b33") for q in range(6))
    for k in range(n):
        X = x + (k + .5) * w / n
        o += path(f"M{X - 13} {b} V{b - 44} Q{X} {b - 60} {X + 13} {b - 44} V{b}Z", r.choice(("#1f7a5a", "#7a3b22", "#24508f")), 'stroke="#fff8ea" stroke-width="4"')
    return o


def igreja(x):
    b, c, st = CH - 4, "#6db4e2", 'stroke="#2f6d99" stroke-width="2"'
    o = rect(x, b - 210, 190, 210, c, st) + path(f"M{x + 48} {b - 210} Q{x + 60} {b - 250} {x + 95} {b - 268} Q{x + 130} {b - 250} {x + 142} {b - 210}Z", c, st) + el(x + 95, b - 228, 11, 11, "#fff8ea", st)
    for k in (0, 142):
        o += rect(x + k, b - 280, 48, 90, c, st) + path(f"M{x + k + 13} {b - 218} V{b - 250} Q{x + k + 24} {b - 266} {x + k + 35} {b - 250} V{b - 218}Z", "#2d3d55", 'stroke="#fff8ea" stroke-width="3"') + path(f"M{x + k - 4} {b - 280} Q{x + k + 4} {b - 318} {x + k + 24} {b - 338} Q{x + k + 44} {b - 318} {x + k + 52} {b - 280}Z", "#fff8ea", st) + lin([(x + k + 24, b - 338), (x + k + 24, b - 356)], INK, 3) + lin([(x + k + 17, b - 349), (x + k + 31, b - 349)], INK, 3)
    o += "".join(rect(x - 3, b - y, 196, 6, "#fff8ea") for y in (212, 122)) + "".join(rect(x + a, b - 280, 6, 280, "#fff8ea") for a in (0, 45, 139, 184))
    for a in (66, 95, 124):
        o += path(f"M{x + a - 10} {b - 138} V{b - 170} Q{x + a} {b - 184} {x + a + 10} {b - 170} V{b - 138}Z", "#2d3d55", 'stroke="#fff8ea" stroke-width="3"')
    return o + path(f"M{x + 72} {b} V{b - 70} Q{x + 95} {b - 98} {x + 118} {b - 70} V{b}Z", "#7a3b22", 'stroke="#fff8ea" stroke-width="5"') + lin([(x + 95, b), (x + 95, b - 80)], "#54260f", 2)


def salvador():
    r = random.Random(21)
    d = hd.grad("ce", "#2f9be0", "#d9f3fb") + hd.grad("mar", "#35b8d4", "#1583b8") + hd.grad("ped", "#a69a92", "#7f746f")
    o = rect(0, 0, 960, 540, "url(#ce)") + el(120, 74, 38, 38, "#fff6c9") + el(120, 74, 62, 62, "#fff6c9", 'opacity=".35"')
    for x, y, a in ((330, 60, 66), (600, 96, 50), (850, 50, 80)):
        o += el(x, y, a, 14, "#fff", 'opacity=".9"') + el(x - 14, y - 12, a * .5, 17, "#fff", 'opacity=".9"')
    # baía de Todos-os-Santos, ilha e saveiros
    o += path("M0 262 Q160 236 330 258 V275 H0Z", "#6fb1a5") + rect(0, 264, 480, 140, "url(#mar)")
    o += "".join(lin([(x := r.uniform(0, 440), y := r.uniform(272, 390)), (x + r.uniform(10, 26), y)], "#c8f1f7", 2) for _ in range(34))
    for x, y, e in ((60, 300, 1), (356, 288, .7)):
        o += path(f"M{x - 26 * e} {y} H{x + 28 * e} L{x + 18 * e} {y + 12 * e} H{x - 18 * e}Z", "#a3432c", f'stroke="{INK}"') + path(f"M{x} {y - 4} V{y - 60 * e} L{x + 30 * e} {y - 8}Z M{x - 4} {y - 6} V{y - 44 * e} L{x - 22 * e} {y - 8}Z", "#fffaf0", 'stroke="#c9bda5"')
    # farol listrado na ponta
    o += path("M196 330 Q250 292 330 330Z", "#7d9a5c") + path("M250 312 L256 214 H276 L282 312Z", "#fff", f'stroke="{INK}" stroke-width="1.5"') + "".join(path(f"M{255 - k * .8:.1f} {232 + k * 26} H{277 + k * .8:.1f} v13 H{254.4 - k * .8:.1f}Z", "#23232b") for k in range(3)) + rect(253, 200, 26, 14, "#ffe58a", f'stroke="{INK}" stroke-width="1.5"') + path("M250 200 L266 186 L282 200Z", "#d3302c", f'stroke="{INK}"')
    # elevador art déco ligando as duas cidades
    c, st = "#f3e2bd", 'stroke="#a88a58" stroke-width="2"'
    o += rect(96, 118, 44, CH - 118, c, st) + rect(102, 106, 32, 14, c, st) + "".join(rect(106 + k * 11, 128, 4, CH - 134, "#c9a970") for k in range(3)) + rect(136, 130, 300, 26, c, st) + "".join(rect(146 + k * 20, 136, 13, 12, "#5a89a8") for k in range(14)) + rect(130, 154, 306, 6, "#c9a970")
    o += rect(410, 104, 50, CH - 104, c, st) + rect(417, 92, 36, 14, c, st) + "".join(rect(421 + k * 13, 116, 5, CH - 122, "#c9a970") for k in range(3))
    # ladeira de casarões coloridos e a igreja azul
    for x, w, h, cor, t in ((452, 84, 168, "#f2a93b", 1), (536, 72, 214, "#e8657a", 0), (800, 78, 226, "#f7d154", 1), (878, 92, 178, "#7fc97a", 0)):
        o += casarao(x, w, h, cor, r, t)
    o += igreja(609)
    o += rect(0, CH - 40, 452, 36, "#fff8ea", 'stroke="#a89b86" stroke-width="1.5"') + "".join(path(f"M{k} {CH - 8} V{CH - 24} q8 -10 16 0 V{CH - 8}Z", "#58b7cf") for k in range(6, 440, 26)) + rect(0, CH - 46, 452, 8, "#fff8ea", 'stroke="#a89b86"')
    # fitinhas coloridas
    for a, b, y in ((452, 800, 150), (700, 962, 120)):
        q = [(a + (b - a) * t / 26, y + 44 * math.sin(math.pi * t / 26)) for t in range(27)]
        o += lin(q, "#fff", 1.5) + "".join(path(f"M{X - 4} {Y} h8 l-1 {24 + k % 3 * 5} l-3 -5 l-4 5Z", ("#f0463c", "#ffd21f", "#2fae5a", "#2f86e0", "#ff7ac0", "#fff", "#f58a1f")[k % 7]) for k, (X, Y) in enumerate(q))
    # poste
    o += lin([(486, CH - 4), (486, 268)], "#26302e", 6) + rect(476, 246, 20, 24, "#ffe9a0", f'stroke="{INK}" stroke-width="2"') + path("M472 246 L486 234 L500 246Z", "#26302e")
    # tabuleiro da baiana
    o += path("M20 330 L104 298 L188 330Z", "#fff", f'stroke="{INK}" stroke-width="1.5"') + "".join(path(f"M{34 + k * 28} 330 h14 v12 q-7 6 -14 0Z", c) for k, c in enumerate(("#f0463c", "#2f86e0", "#ffd21f", "#2fae5a", "#ff7ac0"))) + rect(28, 330, 5, 70, "#8a6a50") + rect(176, 330, 5, 70, "#8a6a50")
    o += rect(100, 366, 74, 30, "#fff", f'stroke="{INK}" stroke-width="1.5"') + txt(137, 388, "ACARAJÉ", 14, "#c8402c") + "".join(el(110 + k * 14, 361, 7, 6, "#c97a2c", f'stroke="{INK}"') for k in range(5))
    X = 66   # baiana
    o += path(f"M{X - 34} 398 Q{X - 28} 356 {X - 10} 350 H{X + 10} Q{X + 28} 356 {X + 34} 398Z", "#fffdf6", 'stroke="#b9ab94" stroke-width="1.5"') + path(f"M{X - 17} 354 Q{X} 334 {X + 17} 354 L{X + 12} 366 H{X - 12}Z", "#fffdf6", 'stroke="#b9ab94" stroke-width="1.5"') + el(X, 326, 12, 14, "#7a4a33", f'stroke="{INK}" stroke-width="1.2"') + path(f"M{X - 15} 322 Q{X - 14} 302 {X} 302 Q{X + 14} 302 {X + 15} 322 Q{X} 312 {X - 15} 322Z", "#fffdf6", 'stroke="#b9ab94"') + "".join(el(X - 9 + k * 4.5, 345, 2.6, 2.6, ("#f0463c", "#ffd21f", "#2f86e0")[k % 3]) for k in range(5)) + path(f"M{X - 5} 331 q5 5 10 0", "none", 'stroke="#fff" stroke-width="2"') + el(X - 4, 324, 1.6, 2, INK) + el(X + 5, 324, 1.6, 2, INK)
    # pedra de calçamento
    o += rect(0, CH - 6, 960, 10, "#d9cfbd", 'stroke="#8d8272"') + rect(0, CH + 4, 960, 140, "url(#ped)")
    for j in range(9):
        for k in range(-1, 32):
            o += rect(k * 32 + (j % 2) * 16 + r.uniform(-2, 2), CH + 7 + j * 16, 28, 13, tom("#a0948c", r.uniform(.84, 1.14)), 'rx="6"')
    return d, o


def moto():
    st, c = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round"', "#f5b81c"
    o = "".join(el(x, 92, 25, 25, "#1b1b22") + el(x, 92, 15, 15, "#8d93a0") + el(x, 92, 4, 4, "#1b1b22") for x in (34, 176))
    o += lin([(34, 92), (84, 84), (120, 88)], "#565c68", 9) + lin([(176, 92), (152, 34)], "#c4cad4", 7) + rect(82, 66, 38, 26, "#7b828e", st + ' rx="5"') + lin([(20, 82), (84, 94)], "#c4cad4", 7)
    o += path("M96 50 Q112 30 146 38 L154 54 Q132 72 100 66Z", c, st) + path("M12 50 Q50 40 98 50 L96 62 Q50 62 16 60Z", "#2a2a33", st) + path("M14 60 Q50 66 96 62 L86 72 Q46 76 24 70Z", c, st)
    o += path("M150 66 Q178 52 204 76", "none", f'stroke="{c}" stroke-width="7"') + lin([(152, 34), (138, 24)], INK, 5) + el(160, 42, 8, 9, "#fff2b0", st) + rect(100, 48, 40, 13, "#fff", 'rx="2"') + txt(120, 58.5, "TÁXI", 11, INK)
    return "", o


def tronco(nome, linha, col):     # da cintura para cima, para sentar na moto
    im = (g.desc("neyrio", "parado", col) if nome == "neyrio" else g.spr(nome, linha, col)).copy()
    im.paste((0, 0, 0, 0), (0, 88, 128, 120))
    return im


def perna(d, a, b, c, pele, calcao):
    d.line([a, b, c], fill=(34, 22, 30, 255), width=11, joint="curve")
    d.line([a, b, c], fill=pele, width=8, joint="curve")
    d.line([a, ((a[0] + b[0] * 2) / 3, (a[1] + b[1] * 2) / 3)], fill=calcao, width=9)
    d.rounded_rectangle([c[0] - 3, c[1] - 2, c[0] + 9, c[1] + 4], 2, fill=pele, outline=(34, 22, 30, 255))


TAM = {"c_bus": (317, 134), "c_taxi": (164, 77), "c_moto": (169, 97)}   # tamanho final em pixels


def main():
    os.makedirs(g.CAM, exist_ok=True)
    T = [("c_sp", 960, 540, *sao_paulo(), 90), ("c_ssa", 960, 540, *salvador(), 90), ("c_bus", 384, 162, *onibus(), 24), ("c_taxi", 222, 104, *taxi(), 16), ("c_moto", 212, 122, *moto(), 18)]
    with hd.ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda t: hd.raster(*t[:5], 4 / 3), T))
    for t in T:
        g.pixelar(t[0], *TAM.get(t[0], (round(t[1] * g.S), round(t[2] * g.S))), t[5])

    sp = g.L("c_sp").copy()
    bus = g.L("c_bus").copy()
    face = g.E_().sel["cara"]("neyrio", "normal").crop((0, 0, 44, 38))
    bus.alpha_composite(face, (128, 29))
    g.cola(sp, bus, 316, 219)
    g.cola(sp, g.L("c_taxi"), 60, 272)
    g.pe(sp, g.spr("quadra2", 1, 3), 262, 300, True)
    g.letra(sp, 320, 24, "CONCEITO: SÃO PAULO", 18)

    ba = g.L("c_ssa").copy()
    g.pe(ba, g.spr("quadra1", 1, 2), 470, 292, True)
    mx, my = 236, 238
    m = g.L("c_moto")
    ImageDraw.Draw(ba).ellipse([mx + 4, my + 86, mx + 166, my + 98], fill=(70, 62, 66, 255))
    g.cola(ba, tronco("neyrio", 0, 0), mx + 45 - 64, my + 44 - 88)
    g.cola(ba, tronco("ladeira1", 0, 0), mx + 88 - 64, my + 40 - 88)
    g.cola(ba, m, mx, my)
    d = ImageDraw.Draw(ba)
    perna(d, (mx + 45, my + 42), (mx + 66, my + 54), (mx + 62, my + 76), (204, 142, 100, 255), (34, 82, 190, 255))
    perna(d, (mx + 86, my + 40), (mx + 110, my + 52), (mx + 104, my + 76), (122, 76, 54, 255), (60, 66, 88, 255))
    g.letra(ba, 320, 24, "CONCEITO: SALVADOR", 18)
    for im, n in ((sp, "11-sao-paulo"), (ba, "12-salvador")):
        im.convert("RGB").resize((1920, 1080), Image.NEAREST).save(os.path.join(g.AQ, n + ".png"))


if __name__ == "__main__":
    main()
