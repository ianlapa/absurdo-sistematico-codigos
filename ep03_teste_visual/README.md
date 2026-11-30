# Episódio 3 (teste visual) — Teimosos dos dois lados

Um teste de três linguagens de animação novas para o canal, usando o gancho do episódio 2: o que acontece quando há teimosos puxando para os dois extremos ao mesmo tempo?

## Os modelos

1. **Todos ouvem todos** (como nos episódios 1 e 2): 100 pessoas, k teimosos parados em 0 e k teimosos parados em 1. Cada pessoa escuta quem está a até ε e vai para a média.
2. **Em rede:** 120 pessoas numa rede de "mundo pequeno" (Watts-Strogatz, cada uma ligada a 6 vizinhos), 20 delas teimosas (10 em 0, 10 em 1). Cada pessoa só escuta os vizinhos na rede que estão a até ε.

## Resultados

| Cenário | Resultado |
| --- | --- |
| ε = 0,30, 5 teimosos de cada lado | consenso em 0,51 |
| ε = 0,30, 10 teimosos de cada lado | dois polos: 42% em 0 e 58% em 1, ninguém no meio |
| Rede, ε = 0,50, 10 de cada lado, 80 rodadas | 60% perto de um dos extremos; cada vizinhança vai para o lado do teimoso mais próximo |

```bash
python modelo.py    # reproduz a tabela (a versão em rede usa networkx)
```

## Clipes

`python gerar_clipes.py` gera tudo em `saida/`:

| Arquivo | Linguagem visual |
| --- | --- |
| `e3_00_abertura.mp4` | Título com o logo |
| `e3_01_enxame.mp4` | **Enxame:** cada pessoa é um ponto que desliza no eixo da opinião e muda de cor; teimosos são quadrados nas pontas |
| `e3_02_distribuicao.mp4` | **Distribuição:** a forma da opinião pública mudando, preenchida com o gradiente da marca, com contador de quem está no meio |
| `e3_03_rede.mp4` | **Rede:** a regra aplicada numa rede social; a cor de cada nó é a opinião |
| `e3_teste_completo.mp4` | Os quatro acima juntos (ffmpeg concat) |

Para a rede, instale também o `networkx` (já está no `requirements.txt`).
