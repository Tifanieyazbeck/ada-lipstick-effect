"""Shared functions for the Lipstick Effect project.

Every notebook imports from this file, so the same definitions
(stock groups, weekly returns, downturn variable, regression) are used everywhere.
Written with the help of Claude (Anthropic); see the paper's appendix.
"""

import numbers

import pandas as pd
import statsmodels.api as sm

# ---------------------------------------------------------------- the stocks
BEAUTY = ["OR.PA", "EL", "BEI.DE", "4911.T", "COTY"]
OTHERS = ["MC.PA", "VOW3.DE", "NESN.SW", "NKE"]
MARKET = "^GSPC"        # S&P 500: main market index
EUROPE = "^STOXX50E"    # Euro Stoxx 50: robustness check (starts March 2007)

NAMES = {
    "OR.PA": "L'Oréal", "EL": "Estée Lauder", "BEI.DE": "Beiersdorf",
    "4911.T": "Shiseido", "COTY": "Coty",
    "MC.PA": "LVMH", "VOW3.DE": "Volkswagen", "NESN.SW": "Nestlé", "NKE": "Nike",
    "BEAUTY": "Beauty portfolio", "OTHERS": "Other consumer portfolio",
    "DIFF": "Beauty minus others",
}

# Colours for figures (validated categorical palette, slots 1 and 2)
COLOR_BEAUTY = "#257de0"
COLOR_OTHERS = "#f47230"
COLOR_MARKET = "#191919"
COLOR_GRID = "#d9d9d9"


# ---------------------------------------------------------------- data steps
def load_prices(path="data/prices_daily.csv"):
    """Daily adjusted closing prices saved by notebook 01."""
    return pd.read_csv(path, index_col=0, parse_dates=True)


def to_weekly(prices):
    """Last available price of each week (week ending Friday).

    Using weekly data removes the closing-time mismatch between Tokyo, Europe
    and New York and most holiday gaps.
    """
    return prices.resample("W-FRI").last()


def weekly_returns(weekly_prices):
    """Simple weekly returns, e.g. 0.02 = +2%."""
    return weekly_prices.pct_change(fill_method=None)


def past_return(weekly_index, window=4):
    """Index return over the previous `window` weeks, shifted by one week so
    that week t only uses information available before week t starts."""
    return weekly_index.pct_change(window, fill_method=None).shift(1)


def downturn_indicator(weekly_index, threshold=0.05, window=4):
    """1 if the index fell by more than `threshold` over the previous
    `window` weeks, 0 otherwise, empty when there is not enough history."""
    past = past_return(weekly_index, window)
    return (past < -threshold).astype(float).where(past.notna())


def add_portfolios(returns):
    """Equal-weighted group returns: BEAUTY, OTHERS and their difference DIFF.
    A group's return is the average of the stocks available that week."""
    out = returns.copy()
    out["BEAUTY"] = returns[BEAUTY].mean(axis=1)
    out["OTHERS"] = returns[OTHERS].mean(axis=1)
    out["DIFF"] = out["BEAUTY"] - out["OTHERS"]
    return out


# ---------------------------------------------------------------- regression
def design(stock, market, downturn, lag_market=False):
    """Table with the target y and the features m, D, D*m (and optionally m_lag)."""
    d = pd.concat({"y": stock, "m": market, "D": downturn}, axis=1)
    if lag_market:
        d["m_lag"] = market.shift(1)
    d = d.dropna()
    d["Dm"] = d["D"] * d["m"]
    return d


def fit_interaction(stock, market, downturn, lag_market=False, hac_lags=4):
    """OLS of  y = w0 + w1*m + w2*D + w3*(D*m) [+ w4*m_lag] + error.

    w1      = sensitivity to the market in normal weeks
    w1 + w3 = sensitivity in downturn weeks
    w3 < 0  = lower sensitivity specifically in downturns (lipstick effect)

    Standard errors are Newey-West (HAC), robust to changing volatility and
    to correlation between neighbouring weeks.
    """
    d = design(stock, market, downturn, lag_market)
    cols = ["m", "D", "Dm"] + (["m_lag"] if lag_market else [])
    X = sm.add_constant(d[cols])
    return sm.OLS(d["y"], X).fit(cov_type="HAC", cov_kwds={"maxlags": hac_lags})


def latex_table(df, path, caption, label, digits=2):
    """Write a DataFrame as a LaTeX table (booktabs style) for the paper.
    Numbers are rounded to `digits`; text is copied as it is."""
    def fmt(x):
        if isinstance(x, numbers.Integral) and not isinstance(x, bool):
            return f"{x:,}".replace(",", "{,}")
        if isinstance(x, float):
            return "" if pd.isna(x) else f"{x:.{digits}f}".replace("-", "$-$")
        return str(x).replace("&", r"\&").replace("%", r"\%").replace("^", r"\^{}")
    cols = [str(c).replace("&", r"\&").replace("%", r"\%") for c in df.columns]
    lines = [r"\begin{table}[htbp]", r"\centering", r"\small",
             rf"\caption{{{caption}}}", rf"\label{{{label}}}",
             r"\begin{adjustbox}{max width=\linewidth}",
             r"\begin{tabular}{l" + "r" * len(cols) + "}", r"\toprule",
             " & ".join([""] + cols) + r" \\", r"\midrule"]
    for idx, row in zip(df.index, df.itertuples(index=False)):
        lines.append(" & ".join([fmt(idx)] + [fmt(v) for v in row]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{adjustbox}", r"\end{table}"]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def summarise(res, label):
    """One row of results: the numbers reported in the paper."""
    return {
        "series": label,
        "beta_normal (w1)": res.params["m"],
        "beta_downturn (w1+w3)": res.params["m"] + res.params["Dm"],
        "w3": res.params["Dm"],
        "w3_se": res.bse["Dm"],
        "w3_pvalue": res.pvalues["Dm"],
        "R2": res.rsquared,
        "weeks": int(res.nobs),
    }
