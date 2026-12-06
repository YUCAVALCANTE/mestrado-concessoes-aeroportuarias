"""Reprodução do modelo CAACP (Cannibalization-Aware Airport Concession Planning).

Dissertação do MBA em Gestão da Aviação (MBAAM), ITAérea Aeronautical Business School.
Segue o Apêndice C da dissertação com os parâmetros sintéticos dos Apêndices A e B.
Todos os dados são sintéticos: nenhum número representa um aeroporto real.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np

# ------------------------------------------------------------------ Apêndice A
MOVIMENTOS_2024 = [767_590, 647_047, 711_219, 673_841, 605_919, 670_683, 814_194, 685_205,
                   670_962, 715_090]  # janeiro a outubro de 2024
MOVIMENTOS = {
    2019: [744_076, 626_883, 678_177, 630_073, 600_045, 607_544, 791_292, 670_047, 621_844,
           645_882, 671_070, 741_991],
    2022: [641_275, 539_999, 539_242, 526_111, 503_487, 548_606, 632_096, 570_362, 549_042,
           553_388, 560_055, 640_241],
    2023: [712_658, 604_268, 662_781, 593_235, 604_432, 601_895, 744_149, 652_916, 607_043,
           633_109, 626_660, 714_783],
    2024: MOVIMENTOS_2024,
}
COMPOSICAO = {2019: (0.090, 0.35), 2022: (0.065, 0.29), 2023: (0.085, 0.32), 2024: (0.100, 0.35)}
STAFF = 48_000

# ------------------------------------------------------------------ Apêndice B
CATEGORIAS = ("M", "S", "C", "G")  # refeição, lanche/café, conveniência, presente
ZONAS = ("FC", "LS", "DA", "IA")
PRECO_REF = {"M": 42, "S": 26, "C": 35, "G": 75}
OUTSIDE = np.array([2.0, 2.4, 3.5, 4.0])
SEGMENTOS = ("Doméstico solo", "Doméstico grupo", "Internacional solo", "Internacional grupo",
             "Desembarque", "Visitante", "Funcionário")
ACESSO = np.array([  # FC, LS, DA, IA
    [0.55, 0.70, 1.00, 0.00], [1.00, 0.85, 0.82, 0.00], [0.50, 0.55, 0.00, 1.00],
    [0.95, 0.75, 0.00, 1.00], [0.60, 0.75, 0.00, 0.00], [1.00, 1.00, 0.00, 0.00],
    [0.90, 0.80, 0.00, 0.00]])
SENS_PRECO = np.array([0.85, 1.10, 0.65, 0.85, 1.00, 1.25, 1.60])
OCASIOES = np.array([  # refeição, lanche, conveniência, presente
    [0.280, 0.470, 0.190, 0.100], [0.440, 0.440, 0.170, 0.150], [0.340, 0.520, 0.150, 0.150],
    [0.470, 0.490, 0.140, 0.190], [0.190, 0.290, 0.150, 0.100], [0.350, 0.380, 0.120, 0.080],
    [0.320, 0.400, 0.120, 0.025]])


@dataclass(frozen=True)
class Loja:
    id: str
    zona: str
    cat: str
    conceito: str
    m2: float
    ticket: float
    apelo: float
    aluguel: float  # % do faturamento
    piso: float  # garantia mínima mensal (BRL)
    margem: float  # margem antes do aluguel
    fixo: float  # custo fixo mensal (BRL)
    dono: str


_REF = """F01 FC M Regional meals 110 43 1.25 .105 9000 .48 46200 O01
F02 FC M Burgers 85 36 1.12 .105 9000 .48 46200 O02
F03 FC M Pizza 78 39 1.02 .105 9000 .48 46200 O03
F04 FC M Brazilian buffet 140 48 1.26 .105 9000 .48 46200 O04
F05 FC S Coffee and bakery 65 22 1.35 .105 6000 .48 27300 O05
F06 FC S Ice cream 44 18 0.83 .105 6000 .48 27300 O06
F07 FC S Sandwiches 58 25 1.12 .105 6000 .48 27300 O07
F08 FC M Asian bowls 70 45 0.89 .105 9000 .48 46200 O08
F09 FC M Grilled meals 95 46 1.00 .105 9000 .48 46200 O09
F10 FC S Juice bar 48 21 0.94 .105 6000 .48 27300 O10
F11 FC S Pastries 52 19 0.98 .105 6000 .48 27300 O11
F12 FC M Fast-food counter 82 35 1.05 .105 9000 .48 46200 O12
L01 LS C Pharmacy & essentials 65 35 1.30 .12 4500 .32 16800 O13
L02 LS G Local gifts 75 70 1.10 .12 4000 .34 14700 O14
L03 LS C News & travel items 52 29 1.00 .12 3500 .33 13650 O15
D01 DA S Coffee 65 27 1.30 .12 8500 .49 39900 O16
D02 DA S Bakery 65 28 1.15 .12 7000 .48 35700 O17
D03 DA M Quick meals 90 49 1.20 .115 9000 .48 48300 O18
D04 DA G Regional gifts 72 84 1.10 .13 6000 .34 23100 O14
D05 DA C Travel essentials 60 41 1.20 .12 5500 .34 21000 O15
D06 DA G Fashion accessories 78 110 0.90 .13 5500 .36 21000 O19
I01 IA S Coffee and snacks 70 33 1.30 .12 4500 .50 23100 O20
I02 IA M Light meals 88 57 1.10 .12 4000 .49 25200 O21"""

_CAND = """FA FC M Burger chain 82 38 1.40 .15 14000 .48 52500 O02
FB FC M Affordable regional kitchen 82 32 1.25 .105 9000 .49 39900 O22
FC FC S Specialty bakery 82 24 1.20 .13 9500 .48 34650 O23
LA LS G Premium gifts 58 98 1.25 .16 9000 .34 23100 O24
LB LS C Affordable convenience 58 25 1.22 .11 4500 .36 13650 O25
LC LS G Local artisan essentials 58 52 1.15 .12 4000 .38 13650 O26
DA DA S Branded coffee 76 33 1.50 .16 16000 .49 46200 O16
DB DA M Express regional meals 76 40 1.25 .11 8000 .50 39900 O27
DC DA S Value grab-and-go 76 22 1.30 .11 7000 .50 27300 O28
IA IA S Premium café 65 40 1.50 .16 9500 .49 31500 O29
IB IA M Quick hot meals 65 45 1.20 .11 4000 .49 18900 O30
IC IA S Affordable snacks 65 25 1.15 .11 3500 .50 16800 O31"""


def _ler(txt: str) -> list[Loja]:
    out = []
    for linha in txt.splitlines():
        p = linha.split()
        conceito = " ".join(p[3:-8])
        n = p[-8:]
        out.append(Loja(p[0], p[1], p[2], conceito, float(n[0]), float(n[1]), float(n[2]),
                        float(n[3]), float(n[4]), float(n[5]), float(n[6]), n[7]))
    return out


REFERENCIA = _ler(_REF)
CANDIDATAS = {c.id: c for c in _ler(_CAND)}
ANCORA = [s for s in REFERENCIA if s.id != "F12"]  # 22 lojas que continuam
LOTES = (("FA", "FB", "FC"), ("LA", "LB", "LC"), ("DA", "DB", "DC"), ("IA", "IB", "IC"))

# ------------------------------------------------------------------ Apêndice C
CENARIOS = {  # tráfego, visitantes, cesta, encaixe entre categorias
    "Base": (1.00, 1.00, 1.00, 1.0), "Baixo": (0.85, 0.75, 0.93, 1.0),
    "Alto": (1.10, 1.15, 1.02, 1.0), "Poucos visitantes": (1.00, 0.50, 1.00, 1.0),
    "Mais substituição": (1.00, 1.00, 1.00, 1.8),
}


def _encaixe(fator: float) -> np.ndarray:
    f = np.eye(4)
    f[0, 1] = f[1, 0] = 0.22 * fator  # refeição × lanche
    f[2, 3] = f[3, 2] = 0.10 * fator  # conveniência × presente
    return f


def populacao(ano: int, cenario: str = "Base", meses: int | None = None) -> np.ndarray:
    """(meses, 7 segmentos) — passo 2 do Apêndice C."""
    trafego, visit, _, _ = CENARIOS[cenario]
    intl, taxa_visit = COMPOSICAO[ano]
    mov = np.array(MOVIMENTOS[ano][: meses or len(MOVIMENTOS[ano])], dtype=float) * trafego
    D, K = 0.5 * mov * (1 - intl), 0.5 * mov * intl
    return np.stack([0.65 * D, 0.35 * D, 0.75 * K, 0.25 * K, 0.5 * mov,
                     mov * taxa_visit * visit, np.full_like(mov, STAFF)], axis=1)


def pesos(lojas: list[Loja], fator: float = 1.0) -> np.ndarray:
    """Equação 1: (7 segmentos, 4 ocasiões, n lojas)."""
    enc = _encaixe(fator)
    w = np.zeros((7, 4, len(lojas)))
    for j, s in enumerate(lojas):
        z, c = ZONAS.index(s.zona), CATEGORIAS.index(s.cat)
        preco = np.exp(-SENS_PRECO * (s.ticket / PRECO_REF[s.cat] - 1))
        w[:, :, j] = (ACESSO[:, z][:, None] * enc[:, c][None, :] * s.apelo
                      * (s.m2 / 75) ** 0.3 * preco[:, None])
    return w


@dataclass
class Resultado:
    lojas: list[Loja]
    vendas: np.ndarray  # (meses, n)
    aluguel: np.ndarray  # (meses, n)
    contribuicao: np.ndarray  # (meses, n)
    transacoes: np.ndarray = field(repr=False)

    def total(self, campo: str) -> dict[str, float]:
        return dict(zip((s.id for s in self.lojas), getattr(self, campo).sum(axis=0), strict=True))


def simular(lojas: list[Loja], ano: int = 2024, cenario: str = "Base",
            meses: int | None = 10) -> Resultado:
    """Equações 2 a 6, loja a loja e mês a mês."""
    _, _, cesta, fator = CENARIOS[cenario]
    w = pesos(lojas, fator)
    prob = w / (OUTSIDE[None, :, None] + w.sum(axis=2, keepdims=True))
    pop = populacao(ano, cenario, meses)
    ocas = pop[:, :, None] * OCASIOES[None, :, :]  # (m, 7, 4)
    trans = np.einsum("msk,skj->mj", ocas, prob)
    ticket = np.array([s.ticket for s in lojas])
    vendas = trans * ticket * cesta
    taxa = np.array([s.aluguel for s in lojas])
    piso = np.array([s.piso for s in lojas])
    aluguel = np.maximum(piso, taxa * vendas)
    margem = np.array([s.margem for s in lojas])
    fixo = np.array([s.fixo for s in lojas])
    return Resultado(lojas, vendas, aluguel, margem * vendas - aluguel - fixo, trans)


# ------------------------------------------------------------------ portfólios
@dataclass
class Avaliacao:
    premios: tuple[str, ...]
    vendas: float
    aluguel: float
    delta_aluguel: dict[str, float]
    canibalizacao: dict[str, float]
    perda_max: float
    margem_nova_min: dict[str, float]
    margem_continua_min: dict[str, float]
    vendas_novas: float
    perda_bruta: float
    viavel: bool = False
    objetivo: float = 0.0


LIMITES = {"canib_base": 0.55, "perda_max": 0.12, "margem_nova_baixo": 0.05,
           "canib_subst": 0.63}


def avaliar(premios: tuple[str, ...], ancora_cache: dict[str, Resultado],
            limites: dict[str, float] = LIMITES) -> Avaliacao:
    novas = [CANDIDATAS[p] for p in premios]
    dados = {}
    for cen in CENARIOS:
        r = simular(ANCORA + novas, cenario=cen)
        b = ancora_cache[cen]
        n0 = len(ANCORA)
        vb, vj = b.vendas.sum(axis=0), r.vendas.sum(axis=0)
        perdas = np.maximum(0, vb - vj[:n0])
        g = vj[n0:].sum()
        cont = r.contribuicao.sum(axis=0)
        marg = cont / vj
        dados[cen] = {
            "dR": r.aluguel.sum() - b.aluguel.sum(),
            "C": perdas.sum() / g if g > 0 else 0.0,
            "M": float(((vb - vj[:n0]) / vb).max()),
            "mn": float(marg[n0:].min()) if novas else 1.0,
            "mc": float(marg[:n0].min()),
            "vendas": float(vj.sum()), "aluguel": float(r.aluguel.sum()),
            "g": float(g), "L": float(perdas.sum()),
        }
    base = dados["Base"]
    av = Avaliacao(
        premios, base["vendas"], base["aluguel"], {c: d["dR"] for c, d in dados.items()},
        {c: d["C"] for c, d in dados.items()}, base["M"],
        {c: d["mn"] for c, d in dados.items()}, {c: d["mc"] for c, d in dados.items()},
        base["g"], base["L"])
    tem_fc = any(p in LOTES[0] for p in premios)
    av.viavel = bool(
        tem_fc
        and dados["Base"]["C"] <= limites["canib_base"]
        and dados["Base"]["M"] <= limites["perda_max"]
        and dados["Baixo"]["mn"] >= limites["margem_nova_baixo"]
        and dados["Baixo"]["mc"] >= 0
        and dados["Poucos visitantes"]["mn"] >= 0 and dados["Poucos visitantes"]["mc"] >= 0
        and dados["Baixo"]["dR"] >= 0
        and dados["Mais substituição"]["C"] <= limites["canib_subst"]
    )
    av.objetivo = 0.70 * dados["Base"]["dR"] + 0.30 * dados["Baixo"]["dR"]
    return av


def ancoras() -> dict[str, Resultado]:
    return {c: simular(ANCORA, cenario=c) for c in CENARIOS}


def todos_os_portfolios() -> list[tuple[str, ...]]:
    return [tuple(x for x in combo if x) for combo in
            itertools.product(*[(None, *lote) for lote in LOTES])]


def enumerar(limites: dict[str, float] = LIMITES) -> list[Avaliacao]:
    cache = ancoras()
    return [avaliar(p, cache, limites) for p in todos_os_portfolios()]
