"""Confere o modelo contra as tabelas publicadas na dissertação."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import caacp as m  # noqa: E402


@pytest.fixture(scope="module")
def cache() -> dict[str, m.Resultado]:
    return m.ancoras()


@pytest.fixture(scope="module")
def todos(cache: dict) -> list[m.Avaliacao]:
    return [m.avaliar(p, cache) for p in m.todos_os_portfolios()]


def _mi(x: float) -> float:
    return round(x / 1e6, 2)


@pytest.mark.parametrize(("ano", "vendas", "aluguel", "por_pax"), [
    (2019, 192.67, 21.14, 29.12), (2022, 157.46, 17.30, 28.10),
    (2023, 183.00, 20.09, 28.52), (2024, 202.19, 22.19, 29.04)])
def test_tabela_3(ano: int, vendas: float, aluguel: float, por_pax: float) -> None:
    r = m.simular(m.REFERENCIA, ano=ano, meses=10)
    mov = sum(m.MOVIMENTOS[ano][:10])
    assert (_mi(r.vendas.sum()), _mi(r.aluguel.sum()), round(r.vendas.sum() / mov, 2)) == (
        vendas, aluguel, por_pax)


def test_probabilidades_somam_um() -> None:
    w = m.pesos(m.ANCORA)
    p = w / (m.OUTSIDE[None, :, None] + w.sum(axis=2, keepdims=True))
    outside = m.OUTSIDE[None, :] / (m.OUTSIDE[None, :] + w.sum(axis=2))
    assert np.allclose(p.sum(axis=2) + outside, 1)


def test_tabela_4_e_viaveis(cache: dict, todos: list) -> None:
    assert len(todos) == 256
    viaveis = sorted((a for a in todos if a.viavel), key=lambda a: -a.objetivo)
    assert [a.premios for a in viaveis] == [("FA", "LA"), ("FC", "LA")]
    assert (_mi(cache["Base"].vendas.sum()), _mi(cache["Base"].aluguel.sum())) == (199.51, 21.92)
    esperado = {
        ("FA", "LA", "DA", "IA"): (216.00, 25.35, 3.43, 53.40, 13.48, -10.28, 3.18, False),
        ("FA", "LA"): (213.70, 24.78, 2.86, 51.19, 10.28, 15.39, 2.64, True),
        ("FC", "LA"): (210.59, 23.95, 2.03, 51.16, 9.66, 15.39, 1.87, True),
    }
    for premios, e in esperado.items():
        a = next(x for x in todos if x.premios == premios)
        obtido = (_mi(a.vendas), _mi(a.aluguel), _mi(a.delta_aluguel["Base"]),
                  round(a.canibalizacao["Base"] * 100, 2), round(a.perda_max * 100, 2),
                  round(a.margem_nova_min["Baixo"] * 100, 2), _mi(a.objetivo), a.viavel)
        assert obtido == e


def test_ponte_de_vendas(todos: list) -> None:
    a = next(x for x in todos if x.premios == ("FA", "LA"))
    assert (_mi(a.vendas_novas), _mi(a.perda_bruta), _mi(a.vendas_novas - a.perda_bruta)) == (
        29.07, 14.88, 14.19)


def test_tabela_6_estresse_selecionado(todos: list) -> None:
    a = next(x for x in todos if x.premios == ("FA", "LA"))
    esperado = {"Base": (2.86, 51.2, 16.1, 11.8), "Baixo": (2.12, 50.9, 15.4, 5.1),
                "Alto": (3.33, 51.4, 16.3, 14.5), "Poucos visitantes": (2.47, 50.3, 15.8, 11.8),
                "Mais substituição": (3.14, 49.6, 16.2, 11.9)}
    for cen, e in esperado.items():
        assert (_mi(a.delta_aluguel[cen]), round(a.canibalizacao[cen] * 100, 1),
                round(a.margem_nova_min[cen] * 100, 1),
                round(a.margem_continua_min[cen] * 100, 1)) == e


def test_tabela_c2_sensibilidade(cache: dict, todos: list) -> None:
    casos = {(0.10, 0.05): (1, ("FC", "LA")), (0.12, 0.05): (2, ("FA", "LA")),
             (0.15, 0.05): (6, ("FA", "LA", "DA", "IC")), (0.12, 0.10): (2, ("FA", "LA")),
             (0.15, 0.0): (6, ("FA", "LA", "DA", "IC"))}
    for (perda, margem), (n, sel) in casos.items():
        lim = dict(m.LIMITES, perda_max=perda, margem_nova_baixo=margem)
        v = sorted((x for x in (m.avaliar(a.premios, cache, lim) for a in todos) if x.viavel),
                   key=lambda a: -a.objetivo)
        assert (len(v), v[0].premios) == (n, sel)
