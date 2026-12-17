"""Readable result tables: one row per (group, metric, company), one column per year."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

# (column, label, group, kind, source table)
METRICS = [
    ("roe", "ROE", "Sinh lời", "pct", "ratios"),
    ("roa", "ROA", "Sinh lời", "pct", "ratios"),
    ("gross_margin", "Biên lợi nhuận gộp", "Sinh lời", "pct", "ratios"),
    ("net_margin", "Biên lợi nhuận ròng", "Sinh lời", "pct", "ratios"),
    ("net_margin_parent", "DuPont 1: Biên LN ròng (công ty mẹ)", "DuPont", "pct", "dupont"),
    ("asset_turnover", "DuPont 2: Vòng quay tổng tài sản", "DuPont", "x", "dupont"),
    ("equity_multiplier", "DuPont 3: Đòn bẩy (tài sản / vốn CSH)", "DuPont", "x", "dupont"),
    ("inventory_turnover", "Vòng quay hàng tồn kho (lần)", "Hiệu quả vận hành", "x", "ratios"),
    ("days_inventory", "Số ngày tồn kho", "Hiệu quả vận hành", "days", "ratios"),
    ("debt_to_equity_total", "Nợ phải trả / vốn CSH", "Rủi ro tài chính", "x", "ratios"),
    ("debt_to_equity_interest", "Nợ vay có lãi / vốn CSH", "Rủi ro tài chính", "x", "ratios"),
    ("current_ratio", "Thanh toán hiện hành", "Rủi ro tài chính", "x", "ratios"),
    ("quick_ratio", "Thanh toán nhanh", "Rủi ro tài chính", "x", "ratios"),
    ("cfo_to_net_profit", "Dòng tiền kinh doanh / LNST", "Rủi ro tài chính", "x", "ratios"),
]

NUMBER_FORMATS = {"pct": "0.0%", "x": '0.00"x"', "days": "0"}


def build_summary(ratios: pd.DataFrame, dup: pd.DataFrame) -> pd.DataFrame:
    """Numeric table. Index = (Nhóm, Chỉ số, Công ty); columns = years; empty years are dropped."""
    sources = {"ratios": ratios, "dupont": dup}
    frames = []
    for col, label, group, _kind, src in METRICS:
        pivot = sources[src].pivot(index="company", columns="year", values=col)
        pivot.index = pd.MultiIndex.from_product([[group], [label], pivot.index], names=["Nhóm", "Chỉ số", "Công ty"])
        frames.append(pivot)
    summary = pd.concat(frames)
    summary = summary.dropna(axis=1, how="all")  # drop years with no value at all
    summary.columns.name = None
    return summary


def _kind_of(label: str) -> str:
    return next(kind for _c, lab, _g, kind, _s in METRICS if lab == label)


def _fmt(value: float, kind: str) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "—"
    if kind == "pct":
        return f"{value * 100:.1f}%"
    if kind == "x":
        return f"{value:.2f}x"
    return f"{value:.0f}"


def format_summary(summary: pd.DataFrame) -> pd.DataFrame:
    """Same table as text: 23.3%, 2.56x, 72 ... so it reads like a report."""
    out = summary.copy().astype(object)
    for idx in summary.index:
        kind = _kind_of(idx[1])
        for year in summary.columns:
            out.at[idx, year] = _fmt(summary.at[idx, year], kind)
    return out


def write_excel(summary: pd.DataFrame, inputs: pd.DataFrame, path) -> None:
    """Excel file with real number formats (so cells stay numbers) and two sheets."""
    from openpyxl.styles import Alignment, Font, PatternFill

    path = Path(path)
    flat = summary.reset_index()
    flat.columns = [str(c) for c in flat.columns]
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        flat.to_excel(writer, sheet_name="Tổng hợp", index=False)
        inputs.to_excel(writer, sheet_name="Số liệu đầu vào", index=False)

        ws = writer.sheets["Tổng hợp"]
        head_fill = PatternFill("solid", fgColor="E8EEF7")
        for cell in ws[1]:
            cell.font = Font(bold=True)
            cell.fill = head_fill
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for row in ws.iter_rows(min_row=2):
            kind = _kind_of(row[1].value)
            for cell in row[3:]:
                cell.number_format = NUMBER_FORMATS[kind]
                cell.alignment = Alignment(horizontal="right")
        for letter, width in zip("ABC", (20, 44, 10)):
            ws.column_dimensions[letter].width = width
        for letter in "DEFGHIJ":
            ws.column_dimensions[letter].width = 11
        ws.freeze_panes = "D2"

        wi = writer.sheets["Số liệu đầu vào"]
        for cell in wi[1]:
            cell.font = Font(bold=True)
            cell.fill = head_fill
        wi.freeze_panes = "C2"
        for col in wi.columns:
            wi.column_dimensions[col[0].column_letter].width = 16
        wi.column_dimensions["C"].width = 40
