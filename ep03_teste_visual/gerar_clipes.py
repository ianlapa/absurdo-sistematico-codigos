"""
Episódio 3 (teste visual): três linguagens de animação novas para o canal.

- enxame:        cada pessoa é um ponto que desliza no eixo da opinião
- distribuicao:  a forma da opinião pública mudando, com preenchimento em gradiente
- rede:          a mesma regra numa rede social; a cor de cada nó é a opinião
- teste:         junta abertura + os três clipes num vídeo só (ffmpeg concat)

Uso:
    python gerar_clipes.py                 # tudo
    python gerar_clipes.py enxame rede     # só alguns
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

from comum.estilo import (BG, FG, MUTED, GRID, VERDE, TERRACOTA, PALETA, FPS, marca, logo, ease, ramp,
                          num, nova_fig, salvar_video)
from modelo import simular_dois_lados, simular_rede

SAIDA = Path(__file__).resolve().parent / "saida"
EPS = 0.30


def interpolar(h, r):
    """Opiniões no 'tempo' fracionário r (entre rodadas inteiras)."""
    k = min(int(np.floor(r)), len(h) - 2)
    frac = min(r - k, 1.0)
    return h[k] + (h[k + 1] - h[k]) * frac


# ---------- abertura ----------
def abertura():
    fig = nova_fig()
    c = logo(fig, [0.36, 0.64, 0.28, 0.28])
    ep = fig.text(0.5, 0.56, "EPISÓDIO 3 · TESTE", ha="center", color=VERDE, fontsize=26, fontweight="bold")
    t = fig.text(0.5, 0.38, "Teimosos dos dois lados", ha="center", va="center",
                 color=FG, fontsize=68, fontweight="bold")
    def f(i):
        s = i / FPS
        c.set_alpha(ramp(s, 0.2)); ep.set_alpha(ramp(s, 0.5)); t.set_alpha(ramp(s, 0.8, 0.8))
    salvar_video(fig, f, 4.0, SAIDA / "e3_00_abertura.mp4")


# ---------- 1. enxame ----------
def enxame():
    rodadas = 40
    casos = [(5, simular_dois_lados(EPS, 5, rodadas)), (10, simular_dois_lados(EPS, 10, rodadas))]
    rng = np.random.default_rng(7)
    jitter = rng.uniform(-1, 1, 100)
    fig = nova_fig(); marca(fig)
    fig.text(0.5, 0.91, f"Teimosos dos dois lados · ε = {num(EPS)}", ha="center", color=FG,
             fontsize=38, fontweight="bold")
    rod = fig.text(0.96, 0.95, "", ha="right", color=MUTED, fontsize=22)
    objetos = []
    for linha, (k, h) in enumerate(casos):
        ax = fig.add_axes([0.08, 0.52 - linha * 0.40, 0.84, 0.28])
        ax.set_facecolor(BG); ax.set_xlim(-0.06, 1.06); ax.set_ylim(-1.5, 1.5); ax.set_yticks([])
        for s in ["left", "right", "top"]: ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUTED, labelsize=15)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1], ["0", "0,25", "0,5", "0,75", "1"])
        jt = np.linspace(-1.1, 1.1, k)
        ax.scatter(np.zeros(k), jt, marker="s", s=150, color=VERDE, zorder=4)
        ax.scatter(np.ones(k), jt, marker="s", s=150, color=TERRACOTA, zorder=4)
        ax.text(-0.02, 1.42, f"{k} teimosos de cada lado", color=FG, fontsize=22, fontweight="bold", va="bottom")
        pontos = ax.scatter(h[0], jitter, s=110, c=PALETA(h[0]), edgecolor=BG, linewidth=0.6, zorder=3)
        fim = h[-1]
        em0, em1 = (fim < 0.05).mean(), (fim > 0.95).mean()
        texto = (f"→ dois polos: {em0:.0%} e {em1:.0%}, ninguém no meio" if em0 + em1 > 0.99
                 else f"→ consenso em {num(fim.mean())}")
        res = fig.text(0.92, 0.52 - linha * 0.40 + 0.30, texto, ha="right", color=FG, fontsize=24, fontweight="bold")
        objetos.append((pontos, h, res))
    dur_sim = 9.0
    def f(i):
        s = i / FPS
        r = ease((s - 0.8) / dur_sim) * rodadas
        rod.set_text(f"rodada {int(round(r))}")
        for pontos, h, res in objetos:
            x = interpolar(h, r)
            pontos.set_offsets(np.column_stack([x, jitter]))
            pontos.set_color(PALETA(x))
            res.set_alpha(ramp(s, 0.8 + dur_sim + 0.3, 0.8))
    salvar_video(fig, f, 0.8 + dur_sim + 4.0, SAIDA / "e3_01_enxame.mp4")


# ---------- 2. distribuição com gradiente ----------
def distribuicao():
    rodadas = 40
    h = simular_dois_lados(EPS, 10, rodadas)
    grade = np.linspace(-0.05, 1.05, 400)
    banda = 0.035

    def densidade(x):
        d = np.exp(-0.5 * ((grade[:, None] - x[None, :]) / banda) ** 2).sum(1)
        return d / (len(x) * banda * np.sqrt(2 * np.pi))

    altura = densidade(h[-1]).max() * 1.08
    fig = nova_fig(); marca(fig)
    fig.text(0.5, 0.90, "O meio esvazia", ha="center", color=FG, fontsize=44, fontweight="bold")
    fig.text(0.5, 0.84, f"10 teimosos de cada lado · ε = {num(EPS)} · forma da opinião das 100 pessoas",
             ha="center", color=MUTED, fontsize=22)
    ax = fig.add_axes([0.08, 0.16, 0.84, 0.62]); ax.set_facecolor(BG)
    ax.set_xlim(-0.05, 1.05); ax.set_ylim(0, altura); ax.set_yticks([])
    for s in ["left", "right", "top"]: ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID); ax.tick_params(colors=MUTED, labelsize=16)
    ax.set_xticks([0, 0.5, 1], ["0 · teimosos verdes", "0,5", "1 · teimosos terracota"])
    gradiente = ax.imshow(np.linspace(0, 1, 256)[None, :], cmap=PALETA, aspect="auto",
                          extent=[-0.05, 1.05, 0, altura], origin="lower", zorder=1)
    contorno, = ax.plot([], [], color=FG, lw=2.5, zorder=3)
    meio = ax.axvspan(0.1, 0.9, color=FG, alpha=0.05, zorder=0)
    txt_meio = fig.text(0.5, 0.06, "", ha="center", color=FG, fontsize=32, fontweight="bold")
    rod = fig.text(0.96, 0.95, "", ha="right", color=MUTED, fontsize=22)
    dur_sim = 9.0
    def f(i):
        s = i / FPS
        r = ease((s - 0.8) / dur_sim) * rodadas
        x = interpolar(h, r)
        d = np.minimum(densidade(x), altura * 0.995)
        contorno.set_data(grade, d)
        vert = np.vstack([[grade[0], 0], np.column_stack([grade, d]), [grade[-1], 0]])
        poly = plt.Polygon(vert, closed=True, transform=ax.transData)
        gradiente.set_clip_path(poly)
        no_meio = ((x > 0.1) & (x < 0.9)).mean()
        txt_meio.set_text(f"pessoas no meio (entre 0,1 e 0,9): {no_meio:.0%}")
        rod.set_text(f"rodada {int(round(r))}")
    salvar_video(fig, f, 0.8 + dur_sim + 3.5, SAIDA / "e3_02_distribuicao.mp4")


# ---------- 3. rede ----------
def rede():
    import networkx as nx
    rodadas = 80
    g, h, fixo = simular_rede(0.50, 10, rodadas)
    pos = nx.spring_layout(g, seed=11, iterations=200)
    xy = np.array([pos[i] for i in range(g.number_of_nodes())])
    fig = nova_fig(); marca(fig)
    fig.text(0.5, 0.91, "Na rede: cada um só ouve os vizinhos", ha="center", color=FG, fontsize=40, fontweight="bold")
    fig.text(0.5, 0.855, "120 pessoas em rede · quadrados = teimosos · cor = opinião", ha="center",
             color=MUTED, fontsize=22)
    ax = fig.add_axes([0.12, 0.08, 0.76, 0.74]); ax.set_facecolor(BG); ax.axis("off")
    arestas = LineCollection([[xy[a], xy[b]] for a, b in g.edges()], colors=GRID, linewidths=1.0, zorder=1)
    ax.add_collection(arestas)
    comuns = ax.scatter(xy[~fixo, 0], xy[~fixo, 1], s=150, c=PALETA(h[0][~fixo]), edgecolor=BG, linewidth=1, zorder=2)
    ax.scatter(xy[fixo, 0], xy[fixo, 1], s=260, marker="s", c=[VERDE if v < 0.5 else TERRACOTA for v in h[0][fixo]],
               edgecolor=FG, linewidth=1.5, zorder=3)
    ax.set_xlim(xy[:, 0].min() - 0.08, xy[:, 0].max() + 0.08); ax.set_ylim(xy[:, 1].min() - 0.08, xy[:, 1].max() + 0.08)
    rod = fig.text(0.96, 0.95, "", ha="right", color=MUTED, fontsize=22)
    res = fig.text(0.5, 0.035, "→ na rede, é a vizinhança que decide para que lado cada um vai",
                   ha="center", color=FG, fontsize=28, fontweight="bold")
    dur_sim = 12.0
    def f(i):
        s = i / FPS
        r = ease((s - 0.8) / dur_sim) * rodadas
        x = interpolar(h, r)
        comuns.set_color(PALETA(x[~fixo]))
        rod.set_text(f"rodada {int(round(r))}")
        res.set_alpha(ramp(s, 0.8 + dur_sim + 0.3, 0.8))
    salvar_video(fig, f, 0.8 + dur_sim + 4.0, SAIDA / "e3_03_rede.mp4")


# ---------- vídeo de teste completo ----------
def teste():
    partes = ["e3_00_abertura.mp4", "e3_01_enxame.mp4", "e3_02_distribuicao.mp4", "e3_03_rede.mp4"]
    lista = SAIDA / "lista.txt"
    lista.write_text("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                    "-c", "copy", str(SAIDA / "e3_teste_completo.mp4")], check=True)
    lista.unlink()
    print("ok e3_teste_completo.mp4")


CLIPES = {"abertura": abertura, "enxame": enxame, "distribuicao": distribuicao, "rede": rede, "teste": teste}

if __name__ == "__main__":
    pedidos = sys.argv[1:] or list(CLIPES)
    for nome in pedidos:
        if nome not in CLIPES:
            sys.exit(f"clipe desconhecido: {nome}. Opções: {', '.join(CLIPES)}")
        CLIPES[nome]()
