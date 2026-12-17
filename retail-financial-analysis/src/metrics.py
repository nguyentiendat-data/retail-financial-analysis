"""Financial ratios and DuPont decomposition for listed retail companies.

Input: one row per company-year, amounts in billion VND (ty dong), taken from
audited consolidated financial statements. Ratios are returned as fractions
(0.12 = 12%), turnover and leverage as plain multiples.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

ID_COLS = ["company", "year"]
FLOW_COLS = ["revenue", "cogs", "gross_profit", "net_profit", "net_profit_parent", "operating_cash_flow"]
BALANCE_COLS = [
    "inventory",
    "total_assets",
    "total_liabilities",
    "total_equity",
    "parent_equity",
    "interest_bearing_debt",
    "current_assets",
    "current_liabilities",
]
NUMERIC_COLS = FLOW_COLS + BALANCE_COLS

# Values that must not be negative when present (equity is left out on purpose).
NON_NEGATIVE = [
    "revenue",
    "cogs",
    "inventory",
    "total_assets",
    "total_liabilities",
    "current_assets",
    "current_liabilities",
    "interest_bearing_debt",
]

DUPONT_FACTORS = ["net_margin_parent", "asset_turnover", "equity_multiplier"]


def load_financials(path) -> pd.DataFrame:
    """Read the input CSV, check columns and types, return it sorted by company and year."""
    df = pd.read_csv(path)
    missing = [c for c in ID_COLS + NUMERIC_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Thiếu cột trong file đầu vào: {missing}")
    for col in NUMERIC_COLS:
        try:
            df[col] = pd.to_numeric(df[col])
        except (ValueError, TypeError) as exc:
            raise ValueError(
                f"Cột '{col}' có giá trị không phải số (kiểm tra dấu phẩy ngăn cách hàng nghìn): {exc}"
            ) from exc
    df["year"] = df["year"].astype(int)
    if df.duplicated(ID_COLS).any():
        dup = df[df.duplicated(ID_COLS, keep=False)][ID_COLS].drop_duplicates().to_dict("records")
        raise ValueError(f"Trùng cặp (company, year): {dup}")
    return df.sort_values(ID_COLS).reset_index(drop=True)


def validate(df: pd.DataFrame, rel_tol: float = 0.001) -> list[str]:
    """Return human-readable problems found in the data (empty list = no problem found).

    Checks only rows where the needed fields are filled in, so a partly empty
    file produces no false alarms.
    """
    issues: list[str] = []

    def tag(row) -> str:
        return f"{row['company']} {int(row['year'])}"

    for _, r in df.iterrows():
        ta, tl, te = r["total_assets"], r["total_liabilities"], r["total_equity"]
        if pd.notna(ta) and pd.notna(tl) and pd.notna(te) and ta != 0:
            gap = abs(ta - (tl + te)) / abs(ta)
            if gap > rel_tol:
                issues.append(
                    f"{tag(r)}: tài sản ({ta:,.0f}) khác nợ phải trả + vốn chủ sở hữu ({tl + te:,.0f}), lệch {gap:.2%}"
                )
        rev, cogs, gp = r["revenue"], r["cogs"], r["gross_profit"]
        if pd.notna(rev) and pd.notna(cogs) and pd.notna(gp) and rev != 0:
            gap = abs((rev - cogs) - gp) / abs(rev)
            if gap > rel_tol:
                issues.append(
                    f"{tag(r)}: doanh thu − giá vốn ({rev - cogs:,.0f}) khác lợi nhuận gộp ({gp:,.0f}); "
                    "kiểm tra giá vốn nhập số dương"
                )
        pe, te2 = r["parent_equity"], r["total_equity"]
        if pd.notna(pe) and pd.notna(te2) and te2 != 0 and pe > te2 * (1 + rel_tol):
            issues.append(f"{tag(r)}: vốn chủ sở hữu của công ty mẹ ({pe:,.0f}) lớn hơn tổng vốn chủ sở hữu ({te2:,.0f})")
        for col in NON_NEGATIVE:
            if pd.notna(r[col]) and r[col] < 0:
                issues.append(f"{tag(r)}: '{col}' âm ({r[col]:,.0f}); nhập số dương")

    for company, g in df.groupby("company"):
        years = sorted(g["year"])
        gaps = [(a, b) for a, b in zip(years, years[1:]) if b - a != 1]
        if gaps:
            issues.append(f"{company}: thiếu năm giữa {gaps}; chỉ số tính theo bình quân sẽ bỏ trống ở các năm đó")
    return issues


def _div(num: pd.Series, den: pd.Series) -> pd.Series:
    """Division that gives NaN instead of inf when the denominator is 0."""
    return num / den.where(den != 0)


def _average(d: pd.DataFrame, col: str) -> pd.Series:
    """Mean of this year's and last year's balance; NaN when last year is not in the data."""
    prev = d.groupby("company")[col].shift(1)
    prev_year = d.groupby("company")["year"].shift(1)
    avg = (d[col] + prev) / 2
    return avg.where(prev_year == d["year"] - 1)


def _balance(d: pd.DataFrame, col: str, basis: str) -> pd.Series:
    return _average(d, col) if basis == "average" else d[col]


def _check_basis(basis: str) -> None:
    if basis not in {"average", "end"}:
        raise ValueError("basis phải là 'average' hoặc 'end'")


def compute_ratios(df: pd.DataFrame, basis: str = "average") -> pd.DataFrame:
    """Profitability, efficiency, leverage and liquidity ratios per company-year.

    basis='average': ROE, ROA and inventory turnover use the mean of opening and
    closing balances, so the first year of each company is NaN.
    basis='end': they use closing balances only.
    Leverage and liquidity ratios always use closing balances.
    """
    _check_basis(basis)
    d = df.sort_values(ID_COLS).reset_index(drop=True)
    out = d[ID_COLS].copy()

    out["gross_margin"] = _div(d["gross_profit"], d["revenue"])
    out["net_margin"] = _div(d["net_profit"], d["revenue"])
    out["net_margin_parent"] = _div(d["net_profit_parent"], d["revenue"])
    out["roa"] = _div(d["net_profit"], _balance(d, "total_assets", basis))
    out["roe"] = _div(d["net_profit_parent"], _balance(d, "parent_equity", basis))
    out["inventory_turnover"] = _div(d["cogs"], _balance(d, "inventory", basis))
    out["days_inventory"] = _div(pd.Series(365.0, index=d.index), out["inventory_turnover"])

    out["debt_to_equity_total"] = _div(d["total_liabilities"], d["total_equity"])
    out["debt_to_equity_interest"] = _div(d["interest_bearing_debt"], d["total_equity"])
    out["current_ratio"] = _div(d["current_assets"], d["current_liabilities"])
    out["quick_ratio"] = _div(d["current_assets"] - d["inventory"], d["current_liabilities"])
    out["cfo_to_net_profit"] = _div(d["operating_cash_flow"], d["net_profit"])
    return out


def dupont(df: pd.DataFrame, basis: str = "average") -> pd.DataFrame:
    """Three-factor DuPont: ROE = net margin x asset turnover x equity multiplier.

    Uses profit attributable to the parent's shareholders and the parent's equity,
    so the product equals ROE exactly. `roe_check_gap` should be ~0 on every row.
    """
    _check_basis(basis)
    d = df.sort_values(ID_COLS).reset_index(drop=True)
    assets = _balance(d, "total_assets", basis)
    equity = _balance(d, "parent_equity", basis)

    out = d[ID_COLS].copy()
    out["net_margin_parent"] = _div(d["net_profit_parent"], d["revenue"])
    out["asset_turnover"] = _div(d["revenue"], assets)
    out["equity_multiplier"] = _div(assets, equity)
    out["roe_dupont"] = out["net_margin_parent"] * out["asset_turnover"] * out["equity_multiplier"]
    out["roe_direct"] = _div(d["net_profit_parent"], equity)
    out["roe_check_gap"] = (out["roe_dupont"] - out["roe_direct"]).abs()
    return out


def dupont_gap(dup: pd.DataFrame, company_a: str, company_b: str, year: int) -> pd.DataFrame:
    """Split the ROE gap between two companies into the three DuPont factors.

    ROE is a product, so ln(ROE_a / ROE_b) = sum of ln(factor_a / factor_b).
    `share_of_roe_gap` is each factor's part of that sum. Shares add to 100% but a
    single share can be negative or above 100% when factors push in opposite
    directions. Needs all factors > 0.
    """
    rows = dup[(dup["year"] == year) & (dup["company"].isin([company_a, company_b]))].set_index("company")
    if company_a not in rows.index or company_b not in rows.index:
        raise ValueError(f"Thiếu dữ liệu năm {year} cho {company_a} hoặc {company_b}")
    fa = rows.loc[company_a, DUPONT_FACTORS].astype(float)
    fb = rows.loc[company_b, DUPONT_FACTORS].astype(float)
    if fa.isna().any() or fb.isna().any():
        raise ValueError("Thiếu số liệu trong các nhân tố DuPont (năm đầu tiên không có bình quân?)")
    if (fa <= 0).any() or (fb <= 0).any():
        raise ValueError("Phân rã theo logarit cần mọi nhân tố > 0 (lợi nhuận âm thì không dùng được)")

    log_diff = np.log(fa / fb)
    total = log_diff.sum()
    share = log_diff / total if abs(total) > 1e-12 else pd.Series(np.nan, index=DUPONT_FACTORS)
    return pd.DataFrame(
        {
            "factor": DUPONT_FACTORS,
            company_a: fa.values,
            company_b: fb.values,
            "log_diff": log_diff.values,
            "share_of_roe_gap": share.values,
        }
    )
