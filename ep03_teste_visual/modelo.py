"""
Episódio 3 (teste) — Teimosos dos dois lados.

Duas versões do modelo de confiança limitada (Hegselmann & Krause):

1. `simular_dois_lados`: todos podem ouvir todos (como nos episódios 1 e 2),
   com k teimosos parados em 0 e k teimosos parados em 1.
2. `simular_rede`: cada pessoa só ouve os vizinhos numa rede social
   (rede de "mundo pequeno" de Watts-Strogatz), e só os que estão a até ε.

Uso:
    python modelo.py
"""
import numpy as np


def simular_dois_lados(epsilon, k, rodadas=40, n=100, seed=3):
    """Histórico das n pessoas comuns, com k teimosos em 0 e k teimosos em 1."""
    x = np.random.default_rng(seed).uniform(0, 1, n)
    teimosos = np.concatenate([np.zeros(k), np.ones(k)])
    historico = [x.copy()]
    for _ in range(rodadas):
        todos = np.concatenate([x, teimosos])
        escuta = np.abs(x[:, None] - todos[None, :]) <= epsilon
        x = (escuta * todos[None, :]).sum(1) / escuta.sum(1)
        historico.append(x.copy())
    return np.array(historico)


def simular_rede(epsilon, k, rodadas=80, n=100, seed=3, grau=6, religacao=0.1):
    """
    Rede de Watts-Strogatz com n + 2k nós; 2k deles são teimosos (k em 0, k em 1).
    Devolve (rede, histórico de todos os nós, máscara dos teimosos).
    """
    import networkx as nx

    total = n + 2 * k
    rng = np.random.default_rng(seed)
    rede = nx.watts_strogatz_graph(total, grau, religacao, seed=seed)
    teimosos = rng.choice(total, 2 * k, replace=False)
    x = rng.uniform(0, 1, total)
    x[teimosos[:k]] = 0.0
    x[teimosos[k:]] = 1.0
    fixo = np.zeros(total, bool)
    fixo[teimosos] = True
    vizinhos = nx.to_numpy_array(rede) + np.eye(total)   # cada um também se ouve
    historico = [x.copy()]
    for _ in range(rodadas):
        escuta = (vizinhos > 0) & (np.abs(x[:, None] - x[None, :]) <= epsilon)
        novo = (escuta * x[None, :]).sum(1) / escuta.sum(1)
        x = np.where(fixo, x, novo)
        historico.append(x.copy())
    return rede, np.array(historico), fixo


if __name__ == "__main__":
    for k in (5, 10):
        h = simular_dois_lados(0.30, k)
        fim = h[-1]
        em0, em1 = (fim < 0.05).mean(), (fim > 0.95).mean()
        if em0 + em1 > 0.99:
            print(f"ε = 0,30, {k} teimosos de cada lado → dois polos: {em0:.0%} em 0, {em1:.0%} em 1, ninguém no meio")
        else:
            print(f"ε = 0,30, {k} teimosos de cada lado → consenso em {fim.mean():.2f}".replace(".", ","))
    rede, h, fixo = simular_rede(0.50, 10)
    fim = h[-1][~fixo]
    perto = ((fim < 0.1) | (fim > 0.9)).mean()
    print(f"Rede (ε = 0,50, 10 de cada lado, 80 rodadas) → {perto:.0%} perto de um dos extremos; cada vizinhança puxa para um lado")
