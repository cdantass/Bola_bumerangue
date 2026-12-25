"""Gera os sons do jogo em assets/sons (44,1 kHz estéreo) e a trilha da praia em assets/musica.

Cada efeito é montado em camadas (ataque, corpo, grave) com um ambiente curto por cima, e os mais
frequentes têm variações para o ouvido não cansar. Requer numpy e ffmpeg.
Uso:  python tools/gerar_sons.py
"""
import os
import shutil
import subprocess
import wave

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SONS, MUSICA = os.path.join(RAIZ, "assets", "sons"), os.path.join(RAIZ, "assets", "musica")
R = 44100
FF = shutil.which("ffmpeg") or "ffmpeg"
rng = np.random.default_rng(7)
TAU = 2 * np.pi


def tempo(d): return np.arange(int(d * R)) / R
def cai(d, tau, ataque=.0015): t = tempo(d); return np.exp(-t / tau) * np.minimum(1, t / ataque)
def ruido(d): return rng.standard_normal(int(d * R))


def tom(d, f0, f1=None, tau=.05):
    """Senoide que escorrega de f0 a f1 com queda exponencial (o 'corpo' de uma pancada)."""
    f1 = f0 if f1 is None else f1
    return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-tempo(d) / tau)) / R)


def filtro(x, lo, hi, q=.35):
    """Passa-faixa suave no espectro."""
    f = np.fft.rfftfreq(len(x), 1 / R) + 1e-6
    g = 1 / (1 + (lo / f) ** (2 / q)) / (1 + (f / hi) ** (2 / q))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def unit(x): return x / (np.abs(x).max() + 1e-9)
def sat(x, k): return np.tanh(x * k) / np.tanh(k)


def soma(*partes):
    n = max(int(a * R) + len(x) for a, x, _ in partes)
    out = np.zeros(n)
    for a, x, v in partes:
        i = int(a * R)
        out[i:i + len(x)] += x * v
    return out


def ambiente(x, tam=.18, mix=.16, brilho=6000):
    """Reverberação estéreo: cauda de ruído decaindo, diferente em cada ouvido."""
    n, lados = len(x) + int(tam * 3 * R), []
    for _ in range(2):
        ir = filtro(ruido(tam * 3) * np.exp(-tempo(tam * 3) / (tam * .45)), 180, brilho)
        ir /= np.sqrt((ir ** 2).sum())
        m = 2 ** int(np.ceil(np.log2(n + len(ir))))
        molhado = np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(ir, m), m)[:n]
        lados.append(np.pad(x, (0, n - len(x))) + molhado * mix)
    return np.stack(lados, 1)


def grava(nome, x, pico, k=None):
    x = x if x.ndim == 2 else np.stack([x, x], 1)
    x = x / np.abs(x).max() * pico
    fim = np.nonzero(np.abs(x).max(1) > pico * .002)[0][-1] + 1
    x = x[:fim]
    n = min(400, len(x))
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    with wave.open(os.path.join(SONS, f"{nome}{'' if k is None else k}.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(R)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------------ bola e corpo
def chute(j):
    return ambiente(sat(soma((0, tom(.22, 330 * j, 92 * j, .025) * cai(.22, .045), .9),
                             (0, unit(filtro(ruido(.09), 800, 4200)) * cai(.09, .017), 1.3),
                             (0, tom(.09, 520 * j, 400 * j) * cai(.09, .02), .55)), 1.8), .14, .12)


def bomba():
    sopro = unit(filtro(ruido(.5), 300, 2600)) * np.sin(np.pi * tempo(.5) / .5) ** 2
    return ambiente(sat(soma((0, tom(.6, 260, 52, .06) * cai(.6, .13), 1), (0, unit(filtro(ruido(.2), 600, 5000)) * cai(.2, .035), 1.5),
                             (.04, sopro, .55)), 2.4), .4, .2)


def quique(j):
    return ambiente(soma((0, tom(.14, 210 * j, 150 * j, .02) * cai(.14, .035), 1), (0, tom(.08, 455 * j) * cai(.08, .016), .4),
                         (0, tom(.06, 830 * j) * cai(.06, .009), .2), (0, unit(filtro(ruido(.03), 700, 3500)) * cai(.03, .005), .3)), .1, .08)


def acerto(j):
    return ambiente(sat(soma((0, tom(.24, 380 * j, 95 * j, .02) * cai(.24, .045), .9), (0, unit(filtro(ruido(.16), 450 * j, 3400)) * cai(.16, .03), 1.5),
                             (0, unit(filtro(ruido(.01), 2500, 9000)) * cai(.01, .003), .6)), 2.6), .16, .14)


def bloqueio(j):
    return ambiente(soma((0, tom(.16, 415 * j) * cai(.16, .032), 1), (0, tom(.12, 1010 * j) * cai(.12, .02), .5), (0, tom(.1, 1720 * j) * cai(.1, .011), .3),
                         (0, unit(filtro(ruido(.03), 900, 6000)) * cai(.03, .006), .5), (0, tom(.12, 150, 95) * cai(.12, .03), .6)), .2, .16)


def carrinho(j):
    t = tempo(.42)
    graos = .55 + .45 * unit(filtro(ruido(.42), 5, 45))
    return ambiente(soma((0, filtro(ruido(.42), 420 * j, 4200) * graos * np.minimum(1, t / .02) * np.exp(-t / .16), 1), (0, tom(.12, 130, 70) * cai(.12, .03), .5)), .1, .08)


def dano():
    return ambiente(sat(soma((0, tom(.4, 260, 70, .06) * cai(.4, .09), 1), (0, unit(filtro(ruido(.2), 300, 2400)) * cai(.2, .05), 1.4),
                             (.02, tom(.35, 330, 150, .12) * cai(.35, .1, .01), .5)), 2.2), .3, .18)


def sopro(d, a, b, tau):
    t = tempo(d)
    x, y = unit(filtro(ruido(d), a * .6, a * 1.8)), unit(filtro(ruido(d), b * .6, b * 1.8))
    u = t / d
    return (x * (1 - u) + y * u) * np.sin(np.pi * u ** tau) ** 1.6


def quebra(j):
    partes = [(0, tom(.35, 210 * j, 75, .04) * cai(.35, .06), .9), (0, unit(filtro(ruido(.25), 500, 5500)) * cai(.25, .05), 1.4)]
    for _ in range(11):      # lascas
        f = rng.uniform(600, 2600)
        partes.append((rng.uniform(.01, .26), tom(.06, f, f * .8) * cai(.06, rng.uniform(.005, .015)) + unit(filtro(ruido(.06), f, f * 3)) * cai(.06, .008), rng.uniform(.25, .7)))
    return ambiente(sat(soma(*partes), 1.7), .22, .16)


def passo(j):
    return ambiente(soma((0, unit(filtro(ruido(.07), 260 * j, 1900 * j)) * cai(.07, .014, .003), 1), (0, tom(.06, 170 * j, 110) * cai(.06, .012), .35)), .08, .06)


def skate():
    t = tempo(1.1)
    rolo = filtro(ruido(1.1), 240, 1900) * (.7 + .3 * np.sign(np.sin(TAU * 17 * t)))
    return ambiente(unit(rolo) * np.minimum(1, t / .12) * np.exp(-np.maximum(0, t - .45) / .25), .15, .1)


# ------------------------------------------------------------------ apito, torcida, motor
def apito(d, f=2780, trinado=36):
    t = tempo(d)
    fase = TAU * np.cumsum(f + 95 * np.sin(TAU * trinado * t) + 60 * np.minimum(1, t / .05)) / R
    corpo = np.sin(fase) + .22 * np.sin(2 * fase) + .1 * np.sin(3 * fase) + .10 * unit(filtro(ruido(d), 2000, 6500))
    env = np.minimum(1, t / .012) * np.minimum(1, (d - t) / .035) * (.66 + .34 * np.sin(TAU * trinado * t + 1))
    return corpo * env


def vozes(d, n, grito):
    """Multidão: muitas vozes com vogal aberta, cada uma com altura, hora e lado próprios."""
    t, lados = tempo(d), [np.zeros(int(d * R)), np.zeros(int(d * R))]
    for _ in range(n):
        f = rng.choice([1, 1.5, 2]) * rng.uniform(125, 215)
        deriva = 1 + .02 * np.sin(TAU * rng.uniform(3.5, 6) * t + rng.uniform(0, 6)) + grito * .22 * np.exp(-((t - rng.uniform(.2, .7)) / .4) ** 2)
        fase = np.cumsum(f * deriva) / R
        dente = (2 * (fase % 1) - 1) * (1 + .5 * filtro(ruido(d), 1, 60))
        ini, dur = rng.uniform(0, .22) if grito else 0, rng.uniform(.6, 1) * d
        env = np.clip((t - ini) / .16, 0, 1) * np.exp(-np.maximum(0, t - ini - dur * .3) / (dur * .3)) if grito else .5 + .5 * np.sin(TAU * round(rng.uniform(1, 6)) * t / d + rng.uniform(0, 6))
        p = rng.uniform(.15, .85)
        lados[0] += dente * env * p
        lados[1] += dente * env * (1 - p)
    out = []
    for x in lados:
        ar = filtro(ruido(d), 500, 5200)
        forma = filtro(x, 480, 1050, .5) + .5 * filtro(x, 1050, 1900, .5) + .12 * filtro(x, 2200, 3600, .5)
        casca = np.minimum(1, t / .15) * np.exp(-np.maximum(0, t - .7) / (d * .25)) if grito else 1
        out.append(unit(forma) + .35 * unit(ar) * casca)
    return np.stack(out, 1)


def salao(x, tam, mix):
    a, b = ambiente(x[:, 0], tam, mix, 4500), ambiente(x[:, 1], tam, mix, 4500)
    return np.stack([a[:, 0], b[:, 1]], 1)


def motor():
    d = 1.5
    t = tempo(d)
    giro = np.interp(t, [0, .12, .35, .55, 1.2, 1.5], [18, 30, 95, 55, 150, 165])
    fase = np.cumsum(giro) / R
    pulso = np.exp(-(fase % 1) * 7) * (1 + .3 * np.sin(np.pi * np.floor(fase)))
    x = sat(filtro(pulso - pulso.mean() + .12 * ruido(d) * np.exp(-(fase % 1) * 5), 55, 1700), 2)
    return ambiente(x * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .4), .2, .12)


# ------------------------------------------------------------------ notas e percussão
def marimba(f, d=.7):
    return soma((0, tom(d, f) * cai(d, .16), 1), (0, tom(d, f * 3.93) * cai(d, .04), .22), (0, tom(d, f * 9.2) * cai(d, .014), .08),
                (0, unit(filtro(ruido(.02), 1500, 5000)) * cai(.02, .004), .12))


def sino(f, d=1.1):
    t = tempo(d)
    return np.sin(TAU * f * t + 1.6 * np.exp(-t / .12) * np.sin(TAU * f * 3.01 * t)) * cai(d, .28, .003)


def metais(notas, d):
    t, x = tempo(d), np.zeros(int(d * R))
    for f in notas:
        for k in (-.004, 0, .005):
            x += 2 * ((f * (1 + k) * t + rng.random()) % 1) - 1
    brilho = np.exp(-t / .35)
    return (filtro(x, 90, 900) + filtro(x, 900, 4200) * brilho) * np.minimum(1, t / .018) * np.exp(-np.maximum(0, t - d * .55) / (d * .16))


def corda(f, d=1.0):
    """Corda dedilhada (Karplus-Strong), base do berimbau."""
    n = int(R / f)
    buf, out = rng.uniform(-1, 1, n), np.empty(int(d * R))
    for i in range(0, len(out), n):
        m = min(n, len(out) - i)
        out[i:i + m] = buf[:m]
        buf = .996 * (.5 * buf + .5 * np.roll(buf, 1))
    return out


def berimbau(f):
    x = corda(f)
    return ambiente(soma((0, unit(filtro(x, f * .8, 2600)) * cai(1, .3), 1), (0, tom(1, f) * cai(1, .22), .6), (0, unit(filtro(ruido(.02), 1500, 6000)) * cai(.02, .004), .4)), .2, .12)


def surdo():
    return ambiente(soma((0, tom(.9, 98, 62, .03) * cai(.9, .24), 1), (0, unit(filtro(ruido(.03), 300, 2200)) * cai(.03, .006), .25)), .25, .12)


def caixa():
    return ambiente(soma((0, unit(filtro(ruido(.2), 1600, 8500)) * cai(.2, .035), 1), (0, tom(.1, 235, 180) * cai(.1, .025), .6)), .15, .12)


def palma(): return soma(*[(k * .011, unit(filtro(ruido(.09), 900, 4200)) * cai(.09, .006 if k < 2 else .03), .7 if k < 2 else 1) for k in range(3)])


def vitoria():
    do, sol, la, si, re, mi = 261.63, 392.0, 440.0, 493.88, 293.66, 329.63
    x = soma((0, metais([do, mi, sol], .22), 1), (.24, metais([do, mi, sol], .16), .9), (.42, metais([do * 1.335, la, do * 2], .3), 1), (.75, metais([sol, si, re * 2], .3), 1),
             (1.08, metais([do / 2, do, mi, sol, do * 2, mi * 2], 1.5), 1.25))
    ritmo = soma(*[(a, tom(.7, 98, 60, .03) * cai(.7, .2), 1) for a in (0, .42, .75, 1.08)], *[(a, palma(), .35) for a in (.24, .6, .92, 1.08, 1.35, 1.62)])
    return ambiente(soma((0, unit(x), 1), (0, unit(ritmo), .5)), .6, .24)


# ------------------------------------------------------------------ fundos em laço
def laco(x, sobra):
    """Emenda o fim no começo com uma passagem suave de igual potência."""
    n = int(sobra * R)
    u = np.linspace(0, np.pi / 2, n)[:, None]
    corpo = x[:-n].copy()
    corpo[:n] = corpo[:n] * np.sin(u) + x[-n:] * np.cos(u)
    return corpo


def mar():
    d = 18.0
    t, lados = tempo(d), []
    base = [(rng.uniform(0, 6), k) for k in (2, 3)]
    for lado in range(2):
        onda = sum(np.clip(np.sin(TAU * k * t / 16 + a + lado * .35), 0, 1) ** 2.2 for a, k in base)
        lados.append(filtro(ruido(d), 140, 900) * (.25 + .6 * onda) + filtro(ruido(d), 1200, 6000) * (.04 + .5 * onda ** 1.6))
    return laco(np.stack(lados, 1), 2)


def exporta_ogg(x, pasta, nome, pico):
    x = x / np.abs(x).max() * pico
    subprocess.run([FF, "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(R), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "4",
                    os.path.join(pasta, nome)], input=(x * 32767).astype("<i2").tobytes(), check=True)


def trilha(origem, nome):
    """Tira o silêncio do começo e do fim: a música entra na hora e repete sem buraco."""
    crua = subprocess.run([FF, "-loglevel", "error", "-i", origem, "-f", "s16le", "-ar", str(R), "-ac", "2", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(crua, "<i2").reshape(-1, 2) / 32768
    p = int(.02 * R)
    vol = np.sqrt((x[:len(x) // p * p] ** 2).mean(1).reshape(-1, p).mean(1))
    som = np.nonzero(vol > vol.max() * .03)[0]
    x = x[max(0, som[0] * p - p // 2):(som[-1] + 1) * p].copy()
    n = int(1.2 * R)
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    x[:200] *= np.linspace(0, 1, 200)[:, None]
    print(f"{nome}: começa em {som[0] * p / R:.2f} s do original, dura {len(x) / R:.1f} s")
    exporta_ogg(x, MUSICA, nome, .95)


def main():
    os.makedirs(SONS, exist_ok=True)
    os.makedirs(MUSICA, exist_ok=True)
    for k, j in enumerate((1, .93, 1.07), 1):
        grava("chute", chute(j), .72, k)
        grava("quique", quique(j), .26, k)
        grava("acerto", acerto(j), .70, k)
        grava("passo", passo(j), .10, k)
    for k, j in enumerate((1, .9), 1):
        grava("bloqueio", bloqueio(j), .48, k)
        grava("carrinho", carrinho(j), .42, k)
        grava("quebra", quebra(j), .68, k)
        grava("apito", ambiente(soma((0, apito(.13), 1), (.17, apito(.26 * j), 1)), .3, .16), .26, k)
        grava("torcida", salao(vozes(2.6, 46, True), .7, .3), .50, k)
    grava("bomba", bomba(), .85)
    grava("dano", dano(), .70)
    grava("pulo", ambiente(soma((0, sopro(.2, 450, 1500, .8), 1), (0, unit(passo(1)[:, 0]), .5)), .1, .08), .20)
    grava("arremesso", ambiente(sopro(.3, 500, 2200, .7), .1, .1), .28)
    grava("item", ambiente(soma(*[(k * .07, sino(f), 1) for k, f in enumerate((783.99, 1046.5, 1318.5))]), .5, .25), .32)
    grava("vitoria", vitoria(), .60)
    grava("motor", motor(), .38)
    grava("fitinha", ambiente(soma((0, marimba(1174.7), .8), (.07, marimba(1760), 1)), .3, .2), .24)
    grava("berimbau_grave", berimbau(196), .20)
    grava("berimbau_agudo", berimbau(220), .20)
    grava("berimbau_chiado", ambiente(unit(filtro(corda(230, .12), 700, 6000)) * cai(.12, .025), .1, .1), .13)
    grava("surdo", surdo(), .40)
    grava("caixa", caixa(), .15)
    grava("menu", ambiente(marimba(880, .15), .08, .08), .20)
    grava("confirma", ambiente(soma((0, marimba(659.3), .8), (.08, marimba(987.8), 1)), .3, .18), .30)
    grava("alerta", ambiente(soma((0, marimba(1318.5, .2), 1), (.1, marimba(1318.5, .2), 1), (.2, marimba(1661.2, .3), 1)), .12, .1), .42)
    grava("recruta", ambiente(soma(*[(k * .08, marimba(f), 1) for k, f in enumerate((523.3, 659.3, 784, 1046.5))], (.34, palma(), .5), (.5, palma(), .5)), .3, .18), .36)
    grava("skate", skate(), .30)
    grava("ronda", ambiente(apito(.42, 2350, 24), .6, .3), .12)
    exporta_ogg(mar(), MUSICA, "mar.ogg", .6)
    exporta_ogg(laco(salao(vozes(14, 40, False), .6, .3)[:14 * R], 2), MUSICA, "arquibancada.ogg", .6)
    trilha(os.path.join(RAIZ, "Ipanema_Afternoon.mp3"), "copacabana.ogg")


if __name__ == "__main__":
    main()
