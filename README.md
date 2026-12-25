# The Lipstick Effect in Equity Markets

Semester project, Advanced Data Analytics (UNIL / HEC Lausanne), autumn 2026.
Author: Tifanie Yazbeck.

**Question.** The "lipstick effect" says that in bad times consumers keep buying small affordable luxuries such as cosmetics. If so, beauty stocks should be *less* sensitive to the market in downturns than in normal times, and more likely to beat the market in downturn weeks. This project tests both claims on weekly returns of five beauty stocks and four other consumer stocks, 2005–2026.

**Answer in one line.** Beauty stocks are defensive (they move less than the market) at all times, but their sensitivity does not fall in downturns and they do not beat the market more often then: the lipstick effect is not visible in stock returns.

## Contents

| Path | What it is |
|---|---|
| `paper/paper.pdf` | The research paper (SIAM style) |
| `paper/` | LaTeX source of the paper (`main.tex`, `references.bib`) |
| `01_get_data.ipynb` | Downloads daily prices from Yahoo Finance → `data/prices_daily.csv` |
| `02_prepare_data.ipynb` | Weekly prices and returns, downturn variable → `data/*.csv`, Table 1 |
| `03_regression.ipynb` | Interaction regressions, robustness checks, out-of-sample test → Tables 2–5 |
| `04_classification.ipynb` | Logistic regression and random forest: does a stock beat the market this week? → Tables 6–7 |
| `05_figures.ipynb` | All figures of the paper → `results/figures/` |
| `src/lipstick.py` | Shared functions used by every notebook (stock lists, weekly returns, downturn variable, regression) |
| `data/` | Raw daily prices and the prepared weekly data |
| `results/tables/`, `results/figures/` | Every table and figure in the paper, produced by the notebooks |
| `requirements.txt` | Python packages needed |
| Video | See the link below |

## How to run

Run the notebooks in order (01 → 05), each from top to bottom in a fresh kernel, from the repository's top folder.

```bash
pip install -r requirements.txt
```

- **Notebook 01 needs internet access** (Yahoo Finance). The file it produces, `data/prices_daily.csv`, is included, so notebooks 02–05 run without internet. The download end date is fixed (19 December 2026); Yahoo Finance may revise past adjusted prices, so a fresh download can differ very slightly.
- **Running time:** under 2 minutes for all five notebooks in the provided Nuvolos workspace (1 vCPU, 4 GB). No other resources are needed.

## Data

Daily adjusted closing prices (adjusted for splits and dividends) from Yahoo Finance, downloaded with the `yfinance` package on 22 December 2026:

- Beauty: L'Oréal (OR.PA), Estée Lauder (EL), Beiersdorf (BEI.DE), Shiseido (4911.T), Coty (COTY, listed since June 2013)
- Other consumer: LVMH (MC.PA), Volkswagen (VOW3.DE), Nestlé (NESN.SW), Nike (NKE)
- Indices: S&P 500 (^GSPC); Euro Stoxx 50 (^STOXX50E, available on Yahoo Finance from March 2007)

**Licence.** The data belong to their providers and are redistributed here only for non-commercial academic reproduction, under Yahoo Finance's terms of use. To obtain them yourself, run `01_get_data.ipynb`.

## Video

15-minute presentation: **[link to be added]**

## Use of AI tools

Claude (Anthropic) was used to write the code and draft the paper; see the appendix of the paper for details. All other code is the author's own or uses published libraries as intended.
