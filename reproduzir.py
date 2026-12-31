"""Reproduz as tabelas e figuras da dissertação (modelo CAACP).

Uso: python reproduzir.py
Gera resultados/*.csv e docs/img/*.png. Os dados são sintéticos (Apêndices A e B).
"""

from __future__ import annotations

import csv
import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
import numpy as np  # noqa: E402

RAIZ = Path(__file__).parent
sys.path.insert(0, str(RAIZ / "src"))
import caacp as m  # noqa: E402

RES, IMG = RAIZ / "resultados", RAIZ / "docs" / "img"
RES.mkdir(exist_ok=True)
IMG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({
    # Paleta dos cartazes: fundo transparente, tinta, vermelho e ouro
    "font.family": ["Arial", "DejaVu Sans"], "font.size": 10, "text.color": "#151515",
    "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "axes.edgecolor": "#151515", "axes.linewidth": 1.4, "axes.labelcolor": "#66635c",
    "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True, "grid.color": "#151515",
    "grid.alpha": 0.14, "xtick.color": "#66635c", "ytick.color": "#66635c",
    "xtick.major.size": 0, "ytick.major.size": 0, "figure.dpi": 200, "savefig.bbox": "tight",
    "savefig.transparent": True, "axes.titleweight": "bold", "axes.titlesize": 12,
    "axes.titlelocation": "left", "axes.titlepad": 14, "axes.titlecolor": "#151515",
})
TINTA, AREIA, OURO, VERMELHO = "#151515", "#b9b1a0", "#b8923a", "#cf2a15"
ROSA = "#e6b5a6"
CALOR = LinearSegmentedColormap.from_list("cartaz", ["#cf2a1500", "#cf2a15ff"])


def salvar(nome: str, cab: list[str], linhas: list[list]) -> None:
    with open(RES / nome, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(linhas)


EN = "--en" in sys.argv
TR = {
    "Movimento mensal de passageiros (sintético) · 2020–2021 excluídos":
        "Monthly passenger movements (synthetic) · 2020–2021 excluded",
    "movimentos (mil)": "movements (thousand)",
    "fev": "Feb", "abr": "Apr", "mai": "May", "ago": "Aug", "set": "Sep", "out": "Oct", "dez": "Dec",
    "jan": "Jan", "mar": "Mar", "jun": "Jun", "jul": "Jul", "nov": "Nov",
    "Praça de alimentação": "Food court", "Varejo público": "Public retail",
    "Doméstico": "Domestic airside", "Internacional": "International airside",
    "De onde vêm as vendas de cada proposta (% desviado de cada zona)":
        "Where each bid's sales come from (% diverted from each zone)",
    "192 portfólios com a praça preenchida": "192 portfolios with the food court filled",
    "viáveis (2)": "feasible (2)", "maior aluguel ofertado": "highest posted rent",
    "Canibalização no cenário base (%) · linha = limite de 55%":
        "Base-case cannibalization (%) · line = 55% cap",
    "Ganho de aluguel ponderado (R$ mi)": "Risk-weighted rent uplift (BRL m)",
    "Mais aluguel nem sempre passa nos limites de risco": "More rent does not always pass the risk limits",
    "Vendas das lojas novas": "New-unit sales", "Deslocado das lojas atuais": "Displaced from incumbents",
    "Vendas incrementais": "Incremental sales", "R$ milhões (jan–out/2024)": "BRL million (Jan–Oct 2024)",
    "Metade das vendas novas sai das lojas que já existem":
        "Half of new-unit sales come from existing stores",
    "Selecionado (FA + LA)": "Selected (FA + LA)",
    "Maior aluguel (FA + LA + DA + IA)": "Highest rent (FA + LA + DA + IA)",
    "menor margem de uma loja nova (%)": "lowest new-unit margin (%)",
    "A loja mais fraca do portfólio de maior aluguel não se sustenta":
        "The weakest unit in the highest-rent portfolio is not viable",
    "Base": "Base", "Baixo": "Low", "Alto": "High", "Poucos visitantes": "Visitor low",
    "Mais substituição": "Substitution high",
}


def t(s: str) -> str:
    return TR.get(s, s) if EN else s


def quebra(s: str, largura: int = 40) -> str:
    return textwrap.fill(s, largura)


def fig(nome: str) -> None:
    if EN:
        nome = nome.replace(".png", "_en.png")
    plt.savefig(IMG / nome)
    plt.close()


def mi(x: float) -> float:
    return round(x / 1e6, 2)


def hhi(r: m.Resultado) -> float:
    por_dono: dict[str, float] = {}
    for s, v in zip(r.lojas, r.vendas.sum(axis=0), strict=True):
        por_dono[s.dono] = por_dono.get(s.dono, 0) + v
    tot = sum(por_dono.values())
    return sum((100 * v / tot) ** 2 for v in por_dono.values())


# Tabela 3 · demanda e vendas comparáveis (jan–out) -------------------------------------------
linhas = []
for ano in (2019, 2022, 2023, 2024):
    r = m.simular(m.REFERENCIA, ano=ano, meses=10)
    mov = sum(m.MOVIMENTOS[ano][:10])
    linhas.append([ano, round(mov / 1e6, 3), round(mov / sum(m.MOVIMENTOS[2019][:10]) * 100, 1),
                   mi(r.vendas.sum()), mi(r.aluguel.sum()), round(r.vendas.sum() / mov, 2)])
salvar("t3_demanda.csv", ["ano", "movimentos_mi", "indice_2019", "vendas_brl_mi",
                          "aluguel_brl_mi", "vendas_por_pax"], linhas)
plt.figure(figsize=(7, 3.4))
for ano, cor in zip((2019, 2022, 2023, 2024), (AREIA, OURO, TINTA, VERMELHO), strict=True):
    v = m.MOVIMENTOS[ano]
    plt.plot(range(1, len(v) + 1), np.array(v) / 1e3, marker="o", ms=3, lw=2, color=cor, label=ano)
plt.xticks(range(1, 13), [t(x) for x in ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]])
plt.ylabel(t("movimentos (mil)"))
plt.title(t("Movimento mensal de passageiros (sintético) · 2020–2021 excluídos"))
plt.legend(frameon=False, ncol=4, loc="upper left", bbox_to_anchor=(-0.02, -0.1))
fig("f1_passageiros.png")

# Enumeração dos 256 portfólios ------------------------------------------------------------
cache = m.ancoras()
todos = [m.avaliar(p, cache) for p in m.todos_os_portfolios()]
viaveis = sorted((a for a in todos if a.viavel), key=lambda a: -a.objetivo)
escolhido = viaveis[0]
maior_aluguel = next(a for a in todos if a.premios == ("FA", "LA", "DA", "IA"))
alternativo = viaveis[1]
assert escolhido.premios == ("FA", "LA")

# Figura 3 · desvio por zona de cada proposta isolada ------------------------------------------
base = cache["Base"]
vb = base.vendas.sum(axis=0)
zonas_anc = np.array([m.ZONAS.index(s.zona) for s in m.ANCORA])
matriz, rot = [], []
for cid, cand in m.CANDIDATAS.items():
    r = m.simular(m.ANCORA + [cand])
    perdas = np.maximum(0, vb - r.vendas.sum(axis=0)[:-1])
    g = r.vendas.sum(axis=0)[-1]
    matriz.append([perdas[zonas_anc == z].sum() / g * 100 for z in range(4)])
    rot.append(f"{cid} · {cand.conceito}")
matriz = np.array(matriz)
salvar("t_desvio_por_zona.csv", ["proposta", "FC", "LS", "DA", "IA", "total"],
       [[r, *np.round(x, 1), round(x.sum(), 1)] for r, x in zip(rot, matriz, strict=True)])
plt.figure(figsize=(7, 4.6))
plt.imshow(matriz, cmap=CALOR, aspect="auto")
for i in range(matriz.shape[0]):
    for j in range(4):
        plt.text(j, i, f"{matriz[i, j]:.1f}".replace(".", "." if EN else ","), ha="center", va="center",
                 color="white" if matriz[i, j] > 45 else "#111", fontsize=8)
plt.xticks(range(4), [t(x) for x in ["Praça de alimentação", "Varejo público", "Doméstico", "Internacional"]],
           fontsize=8.5)
plt.yticks(range(len(rot)), rot, fontsize=8)
plt.grid(False)
plt.title(t("De onde vêm as vendas de cada proposta (% desviado de cada zona)"))
fig("f2_desvio.png")

# Tabela 4 e figura 4 · portfólios -------------------------------------------------------------
def linha4(nome: str, a: m.Avaliacao) -> list:
    return [nome, "+".join(a.premios), mi(a.vendas), mi(a.aluguel), mi(a.delta_aluguel["Base"]),
            round(a.canibalizacao["Base"] * 100, 2), round(a.perda_max * 100, 2),
            round(a.margem_nova_min["Baixo"] * 100, 2), mi(a.objetivo),
            "sim" if a.viavel else "não"]


salvar("t4_portfolios.csv", ["portfolio", "premios", "vendas_mi", "aluguel_mi",
                             "aluguel_incremental_mi", "canibalizacao_pct", "perda_max_pct",
                             "menor_margem_nova_baixo_pct", "ganho_ponderado_mi", "viavel"],
       [["Âncora (22 lojas)", "", mi(base.vendas.sum()), mi(base.aluguel.sum()), 0, "", 0, "", 0,
         "não"], linha4("Maior aluguel ofertado", maior_aluguel),
        linha4("Selecionado CAACP", escolhido), linha4("Alternativa viável", alternativo)])
com_fc = [a for a in todos if any(p in m.LOTES[0] for p in a.premios)]
plt.figure(figsize=(7, 3.8))
x = [a.canibalizacao["Base"] * 100 for a in com_fc]
y = [a.objetivo / 1e6 for a in com_fc]
plt.scatter(x, y, s=14, color=AREIA, alpha=0.8, label=t("192 portfólios com a praça preenchida"))
plt.scatter([a.canibalizacao["Base"] * 100 for a in viaveis], [a.objetivo / 1e6 for a in viaveis],
            s=90, color=VERMELHO, label=t("viáveis (2)"), zorder=3)
plt.scatter([maior_aluguel.canibalizacao["Base"] * 100], [maior_aluguel.objetivo / 1e6], s=60,
            color=TINTA, marker="X", label=t("maior aluguel ofertado"), zorder=3)
plt.axvline(55, color="#111", ls="--", lw=1)
plt.annotate("FA + LA", (escolhido.canibalizacao["Base"] * 100, escolhido.objetivo / 1e6),
             xytext=(0, -17), textcoords="offset points", fontsize=9, ha="center", fontweight="bold")
plt.xlabel(t("Canibalização no cenário base (%) · linha = limite de 55%"))
plt.ylabel(t("Ganho de aluguel ponderado (R$ mi)"))
plt.title(t("Mais aluguel nem sempre passa nos limites de risco"))
plt.legend(frameon=False, fontsize=8)
fig("f3_portfolios.png")

# Figura 5 · ponte de vendas incrementais ------------------------------------------------------
novas, perda = escolhido.vendas_novas / 1e6, escolhido.perda_bruta / 1e6
plt.figure(figsize=(4.9, 3.7))
plt.bar(0, novas, color=TINTA)
plt.bar(1, -perda, bottom=novas, color=ROSA)
plt.bar(2, novas - perda, color=VERMELHO)
sep = "." if EN else ","
for i, (v, txt) in enumerate([(novas, novas), (novas, -perda), (novas - perda, novas - perda)]):
    rotulo = f"{txt:+.2f}" if i == 1 else f"{txt:.2f}"
    plt.text(i, v + 0.6, rotulo.replace(".", sep), ha="center", fontsize=9)
plt.ylim(0, novas * 1.15)
plt.xticks([0, 1, 2], [quebra(t(x), 15) for x in ["Vendas das lojas novas", "Deslocado das lojas atuais", "Vendas incrementais"]], fontsize=8.5)
plt.ylabel(t("R$ milhões (jan–out/2024)"))
plt.title(quebra(t("Metade das vendas novas sai das lojas que já existem")))
fig("f4_ponte.png")

# Tabela 5 · por zona --------------------------------------------------------------------------
rj = m.simular(m.ANCORA + [m.CANDIDATAS[p] for p in escolhido.premios])
zonas_j = np.array([m.ZONAS.index(s.zona) for s in rj.lojas])
vj = rj.vendas.sum(axis=0)
aj = rj.aluguel.sum(axis=0)
ab = base.aluguel.sum(axis=0)
t5 = []
for z, nome in enumerate(m.ZONAS):
    ib, ij = zonas_anc == z, zonas_j == z
    perdas = np.maximum(0, vb[ib] - vj[: len(m.ANCORA)][ib]).sum()
    t5.append([nome, mi(vb[ib].sum()), mi(vj[ij].sum()), mi(perdas), mi(aj[ij].sum() - ab[ib].sum())])
salvar("t5_zonas.csv", ["zona", "vendas_ancora_mi", "vendas_portfolio_mi", "perda_lojas_atuais_mi",
                        "variacao_aluguel_mi"], t5)

# Leave-one-out, capacidade e concentração -----------------------------------------------------
loo = []
for p in escolhido.premios:
    outros = [m.CANDIDATAS[x] for x in escolhido.premios if x != p]
    rs = m.simular(m.ANCORA + outros)
    vs = rs.vendas.sum(axis=0)
    perdas = np.maximum(0, vs - vj[: len(vs)]).sum()
    idx = [s.id for s in rj.lojas].index(p)
    loo.append([p, mi(vj[idx]), mi(aj[idx]), round(perdas / vj[idx] * 100, 2),
                round(rj.contribuicao.sum(axis=0)[idx] / vj[idx] * 100, 2),
                round(rj.transacoes.sum(axis=0)[idx])])
salvar("t_candidatas_selecionadas.csv", ["candidata", "vendas_mi", "aluguel_mi",
                                         "desvio_marginal_pct", "margem_pct", "transacoes"], loo)
rmax = m.simular(m.ANCORA + [m.CANDIDATAS[p] for p in maior_aluguel.premios])
salvar("t_concentracao_hhi.csv", ["portfolio", "hhi_vendas"],
       [["Âncora", round(hhi(base))], ["Selecionado", round(hhi(rj))],
        ["Maior aluguel", round(hhi(rmax))]])

# Tabela 6 · estresse --------------------------------------------------------------------------
t6 = []
for cen in m.CENARIOS:
    for nome, a in (("Selecionado", escolhido), ("Só aluguel", maior_aluguel)):
        t6.append([cen, nome, mi(a.delta_aluguel[cen]), round(a.canibalizacao[cen] * 100, 1),
                   round(a.margem_nova_min[cen] * 100, 1), round(a.margem_continua_min[cen] * 100, 1)])
salvar("t6_estresse.csv", ["cenario", "portfolio", "aluguel_incremental_mi", "canibalizacao_pct",
                           "menor_margem_nova_pct", "menor_margem_atual_pct"], t6)
plt.figure(figsize=(4.9, 3.7))
cens = list(m.CENARIOS)
xs = np.arange(len(cens))
plt.bar(xs - 0.2, [escolhido.margem_nova_min[c] * 100 for c in cens], 0.4, color=VERMELHO,
        label=t("Selecionado (FA + LA)"))
plt.bar(xs + 0.2, [maior_aluguel.margem_nova_min[c] * 100 for c in cens], 0.4, color=TINTA,
        label=t("Maior aluguel (FA + LA + DA + IA)"))
plt.axhline(5, color="#111", ls="--", lw=1)
plt.xticks(xs, [quebra(t(c), 10) for c in cens], fontsize=8.5)
plt.ylabel(t("menor margem de uma loja nova (%)"))
plt.title(quebra(t("A loja mais fraca do portfólio de maior aluguel não se sustenta")))
plt.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(-0.02, -0.14))
fig("f5_estresse.png")

# Tabela C2 · sensibilidade dos limites --------------------------------------------------------
tc2 = []
for perda_max, margem in ((0.10, 0.05), (0.12, 0.05), (0.15, 0.05), (0.12, 0.10), (0.15, 0.0)):
    lim = dict(m.LIMITES, perda_max=perda_max, margem_nova_baixo=margem)
    v = sorted((m.avaliar(a.premios, cache, lim) for a in todos), key=lambda a: -a.objetivo)
    v = [a for a in v if a.viavel]
    tc2.append([int(perda_max * 100), int(margem * 100), len(v), "+".join(v[0].premios)])
salvar("tc2_sensibilidade_limites.csv", ["perda_max_pct", "margem_nova_min_pct", "viaveis",
                                         "selecionado"], tc2)
print("Selecionado:", escolhido.premios, "| viáveis:", len(viaveis))
print("Tabelas em", RES, "| figuras em", IMG)
