"""Exporta a arte dos protótipos (referencias/px.py e sel.py) para assets/.

Uso:  python tools/exportar_assets.py            exporta tudo
      python tools/exportar_assets.py --previa   também gera a folha em previas/
Requer Pillow e a fonte DejaVu (vem com o matplotlib). Resolução lógica: 480x270.
"""
import math
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(RAIZ, "referencias")
ASSETS = os.path.join(RAIZ, "assets")
CEL_W, CEL_H, PE_X, PE_Y = 128, 120, 64, 112  # célula e ponto do pé (origem do personagem)


def carregar(arquivo, ate):
    """Executa só as definições do protótipo, até o marcador (sem gerar vídeo)."""
    fonte = open(os.path.join(REF, arquivo), encoding="utf-8").read()
    assert ate in fonte, f"marcador ausente em {arquivo}: {ate}"
    ns = {"__name__": arquivo}
    antes = os.getcwd()
    os.chdir(REF)  # o sel.py lê o px.py por caminho relativo
    try:
        exec(compile(fonte.split(ate)[0], arquivo, "exec"), ns)
    finally:
        os.chdir(antes)
    return ns


px = carregar("px.py", "SKY,FAR,MID,WORLD=")
sel = carregar("sel.py", "def tela(")


# ------------------------------------------------------------------ poses novas
def pose(lean, legs, arms, air=0):
    return dict(lean=lean, legs=legs, arms=arms, air=air)


PULO = [pose(-4, [(58, 88), (-14, 40)], [(78, 20), (-60, 50)]),     # impulso
        pose(4, [(66, 104), (18, 82)], [(88, -8), (-125, -20)]),    # ápice, encolhido
        pose(10, [(34, 40), (-22, 44)], [(80, 5), (-140, -15)]),   # descida
        pose(20, [(56, 92), (-6, 72)], [(38, 40), (-50, 30)])]       # aterrissagem
CARRINHO = [pose(-34, [(66, 24), (52, 84)], [(-70, -10), (70, 30)]),
            pose(-56, [(82, 4), (62, 104)], [(-48, -12), (100, 20)]),
            pose(-60, [(84, 2), (58, 110)], [(-44, -16), (120, 15)])]
PUXAR = [pose(-4, [(16, 14), (-16, 10)], [(58, 100), (-30, 40)]),    # dedos na boca: apito
         pose(-10, [(18, 16), (-16, 10)], [(66, 112), (-44, 30)])]
DOR = [pose(-18, [(30, 30), (-10, 40)], [(84, -10), (-100, -30)]),
       pose(-26, [(46, 40), (4, 50)], [(92, -6), (-120, -20)])]


def girar(im, graus):
    """Gira em torno do corpo e encosta o ponto mais baixo no chão."""
    g = im.rotate(graus, center=(PE_X, PE_Y - 40), resample=Image.NEAREST)
    return assentar(g)


def assentar(g):
    """Encosta o ponto mais baixo do sprite na linha do chão."""
    out = Image.new("RGBA", g.size, (0, 0, 0, 0))
    out.paste(g, (0, PE_Y + 1 - g.getbbox()[3]))
    return out


def na_celula(spr, ox, oy):
    c = Image.new("RGBA", (CEL_W, CEL_H), (0, 0, 0, 0))
    c.alpha_composite(spr, (PE_X - ox, PE_Y - oy))
    return c


def craque(L, p, face="normal"):
    return na_celula(sel["corpo"](L, p, face), 58, sel["FEET"] + 20)


def figura(L, p, face="normal"):
    return na_celula(px["body"](L, p, face), 46, px["FEET"])


def comemora(quem, L):
    """Uma comemoração com a cara de cada craque (8 quadros)."""
    q = []
    for i in range(8):
        u = i / 8
        s, c = math.sin(2 * math.pi * u), math.cos(2 * math.pi * u)
        if quem == "neyrio":      # rola no chão segurando a canela
            p = pose(30, [(74, 112), (62, 100)], [(56, 20), (48, 25)])
            q.append(girar(craque(L, p, "dor"), -45 * i))
        elif quem == "penaldo":   # salta, gira no ar e crava de peito estufado
            if i == 0:
                q.append(craque(L, pose(22, [(58, 100), (20, 90)], [(-60, 20), (-50, 20)]), "esforco"))
            elif i < 5:
                spr = craque(L, pose(-4, [(16, 40), (-14, 40)], [(82, 8), (-150, -10)], (9, 18, 18, 9)[i - 1]))
                q.append(spr.transpose(Image.FLIP_LEFT_RIGHT) if i in (2, 3) else spr)
            else:
                q.append(craque(L, pose(-12, [(34, 4), (-34, -4)], [(-36, -6), (-52, -4)]), "esforco"))
        elif quem == "vini":      # sambinha na bandeirinha
            q.append(craque(L, pose(8 * s, [(26 * s + 6, 30 + 28 * max(0, s)), (-26 * s - 4, 30 + 28 * max(0, -s))],
                                    [(72 + 20 * c, 12), (-120 + 30 * c, -40)], abs(c) * 2)))
        else:                     # rolandi: medita flutuando
            q.append(craque(L, pose(0, [(82, 140), (-82, -140)], [(62, 30), (-62, -30)], 10 + 4 * s)))
    return q


def animacoes_craque(quem, L):
    return {
        "parado": [craque(L, sel["idle_pose"](i / 6)) for i in range(6)],
        "corrida": [craque(L, sel["run_pose"](i / 10)) for i in range(10)],
        "chute": [craque(L, sel["kick_pose"](i / 5), "esforco") for i in range(6)],
        "pulo": [assentar(craque(L, p, "esforco" if i == 0 else "normal")) for i, p in enumerate(PULO)],
        "carrinho": [assentar(craque(L, p, "esforco")) for p in CARRINHO],
        "puxar": [craque(L, p, "esforco") for p in PUXAR],
        "dor": [assentar(craque(L, p, "dor")) for p in DOR],
        "queda": [girar(craque(L, sel["fall_pose"](0), "dor"), a) for a in (15, 40, 65, 82)],
        "comemora": comemora(quem, L),
    }


def animacoes_rua(L):
    return {
        "parado": [figura(L, px["idle_pose"](i / 6)) for i in range(6)],
        "andar": [figura(L, px["walk_pose"](i / 8)) for i in range(8)],
        "corrida": [figura(L, px["run_pose"](i / 10)) for i in range(10)],
        "chute": [figura(L, px["kick_pose"](i / 5), "esforco") for i in range(6)],
        "dor": [assentar(figura(L, p, "dor")) for p in DOR],
        "queda": [girar(figura(L, px["fall_pose"](0), "dor"), a) for a in (15, 40, 65, 82)],
    }


def passada(pose_fn, n=200):
    """Pixels por ciclo para o pé de apoio não patinar: mede o recuo do pé de apoio
    (o mais baixo entre os que vão para trás) e desconta a fase de voo."""
    def pes(p):
        out = []
        for a, b in pose_fn(p)["legs"]:
            k, f = px["V"](a, 15), px["V"](a - b, 15)
            out.append((k[0] + f[0], k[1] + f[1]))
        return out
    total, contato = 0.0, 0
    for i in range(n):
        a, b = pes(i / n), pes((i + 1) / n)
        apoio = [k for k in (0, 1) if a[k][0] > b[k][0]]
        if apoio:
            k = max(apoio, key=lambda j: a[j][1])
            total += a[k][0] - b[k][0]
            contato += 1
    return total * n / contato


# ------------------------------------------------------------------ gravação
def salvar(im, *partes):
    destino = os.path.join(ASSETS, *partes)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    im.save(destino, optimize=True)


def folha(anims, *partes):
    im = Image.new("RGBA", (CEL_W * max(map(len, anims.values())), CEL_H * len(anims)), (0, 0, 0, 0))
    for linha, quadros in enumerate(anims.values()):
        for col, q in enumerate(quadros):
            if q.getbbox()[0] == 0 or q.getbbox()[2] == CEL_W or q.getbbox()[1] == 0:
                print("aviso: sprite encosta na borda:", partes[-1], list(anims)[linha], col)
            im.paste(q, (col * CEL_W, linha * CEL_H))
    salvar(im, *partes)


FPS = {"parado": 7, "chute": 14, "pulo": 0, "carrinho": 12, "puxar": 8, "dor": 8, "queda": 10, "comemora": 9}


def tabela(anims, nome):
    linhas = [f"# celula {CEL_W}x{CEL_H}, pe em {PE_X},{PE_Y}",
              "# animacao linha quadros fps passada_px (passada > 0: quadro avanca pela distancia)"]
    for i, (k, v) in enumerate(anims.items()):
        p = {"corrida": passada(px["run_pose"]), "andar": passada(px["walk_pose"])}.get(k, 0)
        linhas.append(f"{k} {i} {len(v)} {FPS.get(k, 0)} {p:.1f}")
    with open(os.path.join(ASSETS, "personagens", nome), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(linhas) + "\n")


def exportar_bola(n=18):
    """Quatro quadros da bola girando; cada célula é quadrada (lado = altura da folha)."""
    bola = Image.new("RGBA", (n * 4, n), (0, 0, 0, 0))
    b = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.ellipse([0, 0, n - 1, n - 1], fill=(250, 250, 246, 255), outline=px["INK"])
    d.arc([1, 1, n - 2, n - 2], 20, 130, fill=(196, 202, 214, 255), width=2)
    d.polygon([(7, 6), (10, 6), (12, 9), (9, 11), (6, 9)], fill=px["INK"])
    for p in ([(2, 4), (4, 2), (5, 4)], [(13, 2), (15, 5), (13, 5)], [(15, 11), (13, 14), (13, 12)], [(4, 13), (7, 15), (4, 15)]):
        d.polygon(p, fill=px["INK"])
    for i in range(4):
        bola.paste(b.rotate(-90 * i), (n * i, 0))
    salvar(bola, "bola.png")


def main():
    # Fundo do Brasil em camadas (paralaxe 0 / 0.1 / 0.4 / 1).
    for nome in ("sky", "far", "mid", "world"):
        im = px[nome]()
        salvar(im, "brasil", {"sky": "ceu", "far": "longe", "mid": "meio", "world": "mundo"}[nome] + ".png")
        print(nome, im.size)
    # Linha do chão (onde os pés pisam), em coordenadas do mundo.
    with open(os.path.join(ASSETS, "brasil", "terreno.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# x y_dos_pes\n")
        for x in [0, *range(1330, 2331, 20), px["TW"]]:
            f.write(f"{x} {px['gy'](x) + 10:.2f}\n")

    craques = {}
    for quem, _, L, _ in sel["J"]:
        craques[quem] = animacoes_craque(quem, L)
        folha(craques[quem], "personagens", f"{quem}.png")
    tabela(craques["neyrio"], "craques.txt")

    nomes = ["quadra1", "quadra2", "ladeira1", "ladeira2", "selaron1", "selaron2", "praia1", "praia2", "praia3"]
    rua = {}
    for nome, (_, L) in zip(nomes, px["FOES"], strict=True):
        rua[nome] = animacoes_rua(L)
    for i, (_, L, _) in enumerate(px["BEACH"], 1):
        rua[f"banhista{i}"] = animacoes_rua(L)
    for nome, a in rua.items():
        folha(a, "personagens", f"{nome}.png")
    tabela(rua["quadra1"], "rua.txt")

    caras = Image.new("RGBA", (44 * 3, 46 * 4), (0, 0, 0, 0))
    for i, (quem, *_) in enumerate(sel["J"]):
        for k, f in enumerate(("normal", "esforco", "dor")):
            caras.paste(sel["cara"](quem, f), (44 * k, 46 * i))
    salvar(caras, "personagens", "caras.png")

    exportar_bola()

    if "--previa" in sys.argv:
        previa(craques)


def previa(craques):
    os.makedirs(os.path.join(RAIZ, "previas"), exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:   # todas as animações, uma por vez, com os quatro craques lado a lado
        p = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1536x480",
                              "-r", "30", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                              os.path.join(RAIZ, "previas", "animacoes.mp4")], stdin=subprocess.PIPE)
        for nome in craques["neyrio"]:
            fps = {"corrida": 16, "pulo": 6}.get(nome, FPS.get(nome, 8))
            for t in range(66):
                im = Image.new("RGBA", (512, 160), (40, 120, 100, 255))
                d = ImageDraw.Draw(im)
                d.rectangle([0, 137, 512, 160], fill=(24, 84, 70, 255))
                px["text"](d, (256, 12), nome.upper(), 12, (255, 224, 50, 255))
                for i, a in enumerate(craques.values()):
                    im.alpha_composite(a[nome][int(t / 30 * fps) % len(a[nome])], (i * 128, 24))
                p.stdin.write(im.convert("RGB").resize((1536, 480), Image.NEAREST).tobytes())
        p.stdin.close()
        p.wait()
    mostra = [("pulo", 0), ("pulo", 1), ("pulo", 2), ("carrinho", 1), ("puxar", 1), ("dor", 0),
              ("comemora", 1), ("comemora", 3), ("comemora", 6)]
    im = Image.new("RGBA", (len(mostra) * 110, 4 * 122), (40, 120, 100, 255))
    d = ImageDraw.Draw(im)
    for j, a in enumerate(craques.values()):
        d.line([0, j * 122 + PE_Y, im.width, j * 122 + PE_Y], fill=(24, 84, 70, 255))
        for i, (k, n) in enumerate(mostra):
            im.alpha_composite(a[k][n].crop((9, 0, 119, CEL_H)), (i * 110, j * 122))
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(os.path.join(RAIZ, "previas", "poses-novas.png"))
    mundo = Image.open(os.path.join(ASSETS, "brasil", "mundo.png"))
    fundo = Image.new("RGBA", mundo.size, (124, 190, 240, 255))
    fundo.alpha_composite(mundo)
    fundo.crop((270, 60, 750, 270)).resize((1440, 630), Image.NEAREST).save(os.path.join(RAIZ, "previas", "murais.png"))
    fundo.crop((2700, 200, 3660, 470)).resize((1920, 540), Image.NEAREST).save(os.path.join(RAIZ, "previas", "selaron-copacabana.png"))


if __name__ == "__main__":
    main()
