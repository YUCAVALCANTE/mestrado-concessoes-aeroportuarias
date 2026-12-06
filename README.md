# Além da garantia mínima: canibalização no planejamento de concessões comerciais em aeroportos

**Beyond Minimum Guarantees: A Cannibalization-Aware Framework for Airport Commercial Concession Planning**

Dissertação de mestrado · Master of Business Administration in Aviation Management (MBAAM) · ITAérea Aeronautical Business School
*Master's Final Project · Master of Business Administration in Aviation Management*

[![Reprodução](https://github.com/YUCAVALCANTE/mestrado-concessoes-aeroportuarias/actions/workflows/reproducao.yml/badge.svg)](https://github.com/YUCAVALCANTE/mestrado-concessoes-aeroportuarias/actions/workflows/reproducao.yml)

**Página / Page:** [yucavalcante.com/mestrado-concessoes-aeroportuarias](https://yucavalcante.com/mestrado-concessoes-aeroportuarias/)
· **Dissertação (PDF, em inglês):** [`dissertacao/`](dissertacao/dissertacao-mbaam-concessoes-aeroportuarias.pdf)

[Português](#português) · [English](#english)

---

## Português

### O problema

Em aeroportos, cada loja nova costuma ser licitada como uma decisão isolada: vence quem oferece a
maior garantia mínima ou o maior percentual sobre as vendas. Mas lojas e restaurantes disputam as
mesmas ocasiões de consumo, num espaço limitado pela segurança e pelo tempo até o embarque. Se a
loja nova vende principalmente para quem já compraria em outra loja, o aeroporto ganha um aluguel
novo e perde aluguel em outro lugar, e as lojas que já existem podem deixar de ser viáveis.

> Como incorporar um modelo segmentado e espacial do consumo no aeroporto à licitação comercial,
> para limitar a canibalização prejudicial sem perder receita incremental nem serviço ao
> passageiro?

### O que a dissertação propõe: o CAACP

O **Cannibalization-Aware Airport Concession Planning** avalia a licitação como um **portfólio**, não
como uma disputa por garantias mínimas individuais:

1. **Demanda acessível:** passageiros de embarque e desembarque, domésticos e internacionais, em
   viagem solo ou em grupo, além de **visitantes** (quem leva ou busca alguém) e **funcionários**,
   cada grupo com acesso apenas às zonas que pode frequentar.
2. **Escolha com opção de não comprar:** um modelo do tipo logit distribui cada ocasião (refeição,
   lanche, conveniência, presente) entre as lojas acessíveis, com peso para área, preço e apelo.
3. **Economia de cada loja:** aluguel mensal (o maior entre a garantia e o percentual das vendas) e
   contribuição depois do aluguel e dos custos fixos.
4. **Canibalização e incrementalidade:** quanto das vendas novas sai das lojas atuais, a maior perda
   individual e o aluguel incremental para o aeroporto.
5. **Seleção com limites:** só passam os portfólios que respeitam canibalização ≤ 55%, perda máxima
   de uma loja atual ≤ 12% e viabilidade nos cenários de estresse; entre esses, vence o maior ganho
   de aluguel ponderado pelo risco.

### O caso

Aeroporto brasileiro **anônimo** ("Aeroporto A") com quatro zonas comerciais: praça de alimentação
pública com 12 posições, varejo público, área doméstica de embarque e área internacional. Um
contrato da praça vence e há três lotes novos; com três propostas e a opção de não premiar cada
lote, são **256 combinações**. **Todos os números são sintéticos:** nenhum dado confidencial do
aeroporto ou dos concessionários foi usado.

### Resultados

| | Âncora (22 lojas) | Maior aluguel ofertado | **Selecionado (CAACP)** | Alternativa viável |
|---|---:|---:|---:|---:|
| Prêmios | nenhum | FA, LA, DA, IA | **FA, LA** | FC, LA |
| Vendas (R$ mi) | 199,51 | 216,00 | **213,70** | 210,59 |
| Aluguel incremental (R$ mi) | — | 3,43 | **2,86** | 2,03 |
| Canibalização | — | 53,4% | **51,2%** | 51,2% |
| Maior perda de uma loja atual | — | 13,5% | **10,3%** | 9,7% |
| Menor margem de loja nova (cenário baixo) | — | −10,3% | **15,4%** | 15,4% |
| Passa em todos os limites | — | não | **sim** | sim |

- Só **2 dos 192** portfólios com a praça preenchida passam em todos os limites.
- O portfólio de **maior aluguel** rende R$ 0,57 mi a mais, mas a loja mais fraca dele opera no
  prejuízo no cenário baixo e uma loja atual perde 13,5% das vendas.
- Das **R$ 29,07 mi** vendidos pelas lojas novas escolhidas, **R$ 14,88 mi** saem das lojas atuais:
  o ganho real de vendas no terminal é **R$ 14,19 mi**.
- A praça e o varejo públicos ganham; as áreas de embarque perdem um pouco sem receber loja nova,
  porque o passageiro compra antes da segurança.

### Reprodução

O Apêndice C da dissertação especifica o modelo inteiro. Este repositório o implementa e **reproduz
exatamente** as Tabelas 3, 4, 5, 6 e C2, a ponte de vendas, o desvio marginal de cada proposta, as
transações e a concentração (HHI).

```bash
pip install -r requirements.txt
python reproduzir.py          # tabelas em resultados/ e gráficos em docs/img/
python reproduzir.py --en     # gráficos em inglês
pytest -q                     # 9 testes contra os valores publicados
```

### Limites

O caso é sintético e serve para demonstrar o método, não para medir a canibalização de um aeroporto
real. O modelo não representa filas, capacidade de atendimento, distância a pé nem efeitos
positivos de uma loja nova sobre as vizinhas; os limites de risco são escolhas de governança.

---

## English

**The problem.** Airport concessions are usually tendered one unit at a time, to whoever offers the
highest minimum guarantee or turnover rate. But stores compete for a finite set of consumption
occasions; if a new unit mostly takes customers from existing ones, the airport gains new rent while
losing rent elsewhere and weakening incumbents.

**The framework.** CAACP evaluates the tender as a portfolio: accessible demand by segment and zone
(including non-traveling visitors and staff), a logit-type choice with an outside option, outlet
economics with monthly greater-of rent, cannibalization and incrementality metrics, and
feasibility-first selection under explicit risk limits.

**The case.** An anonymized Brazilian airport with four commercial zones, one expiring food-court
lease and three expansion lots: 256 portfolios. All data are synthetic.

**Results.** Only 2 of 192 portfolios meet every limit. The selected one (FA + LA) adds BRL 2.86m
of rent and BRL 14.19m of net sales over ten months, with 51.2% of new-unit sales displaced from
incumbents. The highest-rent portfolio earns BRL 0.57m more but breaches the incumbent-loss and
tenant-viability limits.

**Reproduction.** `python reproduzir.py` reproduces Tables 3, 4, 5, 6 and C2 exactly; `pytest`
checks them against the published values.

Code: MIT License. Dissertation text © Yury Weligton Leitão Cavalcante.
