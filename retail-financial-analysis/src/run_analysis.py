"""Run the full analysis: validate input, compute ratios and DuPont, write tables and charts.

    python -m src.run_analysis --input data/input/financials.csv --out outputs
    python -m src.run_analysis --gap MWG PNJ --year 2025
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import charts, report
from .metrics import compute_ratios, dupont, dupont_gap, load_financials, validate

CHARTS = [
    ("roe", "ROE theo năm", "pct", "roe.png"),
    ("roa", "ROA theo năm", "pct", "roa.png"),
    ("gross_margin", "Biên lợi nhuận gộp", "pct", "gross_margin.png"),
    ("net_margin", "Biên lợi nhuận ròng", "pct", "net_margin.png"),
    ("inventory_turnover", "Vòng quay hàng tồn kho (lần/năm)", "x", "inventory_turnover.png"),
    ("debt_to_equity_total", "Nợ phải trả / vốn chủ sở hữu", "x", "debt_to_equity.png"),
]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--input", default="data/input/financials.csv")
    p.add_argument("--out", default="outputs")
    p.add_argument("--basis", choices=["average", "end"], default="average",
                   help="average: dùng bình quân đầu và cuối kỳ cho ROE/ROA/vòng quay; end: dùng số cuối kỳ")
    p.add_argument("--gap", nargs=2, metavar=("A", "B"), help="phân rã chênh lệch ROE giữa hai công ty")
    p.add_argument("--year", type=int, help="năm dùng cho --gap")
    args = p.parse_args(argv)

    if not Path(args.input).exists():
        print(f"Không thấy file {args.input}. Sao chép data/input/financials_template.csv thành "
              "data/input/financials.csv rồi điền số (xem data/README.md).")
        return 1

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    df = load_financials(args.input)
    issues = validate(df)
    for msg in issues:
        print(f"CẢNH BÁO: {msg}")
    if not issues:
        print("Kiểm tra dữ liệu: không thấy lỗi.")

    ratios = compute_ratios(df, args.basis)
    dup = dupont(df, args.basis)
    ratios.round(6).to_csv(out / "ratios.csv", index=False)
    dup.round(6).to_csv(out / "dupont.csv", index=False)
    print(f"Đã ghi {out / 'ratios.csv'} và {out / 'dupont.csv'}")

    summary = report.build_summary(ratios, dup)
    if summary.empty:
        print("Chưa có chỉ số nào để hiển thị.")
    else:
        print("\nBẢNG KẾT QUẢ (hàng: chỉ số và công ty, cột: năm)")
        with pd.option_context("display.width", 200, "display.max_rows", None, "display.max_columns", None):
            print(report.format_summary(summary).to_string())
        try:
            report.write_excel(summary, df, out / "ket_qua.xlsx")
            print(f"\nĐã ghi {out / 'ket_qua.xlsx'} (mở bằng Excel)")
        except ImportError:
            print("\nChưa cài openpyxl nên chưa tạo file Excel: python -m pip install openpyxl")

    worst = dup["roe_check_gap"].max()
    if worst == worst and worst > 1e-9:  # NaN-safe
        print(f"CẢNH BÁO: DuPont không khớp ROE (lệch tối đa {worst:.2e})")

    if dup["roe_direct"].isna().all():
        print("Chưa có ROE nào tính được: kiểm tra đã nhập dữ liệu và có năm liền trước để lấy bình quân chưa "
              "(hoặc chạy với --basis end).")

    made = []
    for metric, title, kind, name in CHARTS:
        if charts.line_chart(ratios, metric, title, out / name, kind):
            made.append(name)
    if charts.dupont_panel(dup, out / "dupont_panel.png"):
        made.append("dupont_panel.png")
    print("Biểu đồ: " + (", ".join(made) if made else "không có (chưa có dữ liệu)"))

    if args.gap:
        if args.year is None:
            p.error("--gap cần đi kèm --year")
        gap = dupont_gap(dup, args.gap[0], args.gap[1], args.year)
        gap.round(4).to_csv(out / f"dupont_gap_{args.gap[0]}_{args.gap[1]}_{args.year}.csv", index=False)
        print(f"\nPhân rã chênh lệch ROE {args.gap[0]} vs {args.gap[1]} năm {args.year}:")
        print(gap.round(4).to_string(index=False))
        if abs(gap["log_diff"].sum()) < 0.05:
            print("Lưu ý: ROE của hai công ty gần bằng nhau nên cột share_of_roe_gap không ổn định "
                  "(có thể rất lớn hoặc âm). Đọc cột log_diff: dấu âm nghĩa là công ty A thấp hơn B ở nhân tố đó, "
                  "dấu dương là cao hơn. Các nhân tố bù trừ nhau nên ROE bằng nhau.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
