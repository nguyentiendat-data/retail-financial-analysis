"""Tests on SYNTHETIC numbers (not real company data). Run: python -m unittest discover -s tests -v"""
import math
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src import report
from src.metrics import compute_ratios, dupont, dupont_gap, load_financials, validate
from src.run_analysis import main


def make_rows(company: str, years, scale: float = 1.0, profit_rate: float = 0.05) -> list[dict]:
    rows = []
    for i, year in enumerate(years):
        revenue = 1000 * scale * (1 + 0.1 * i)
        cogs = revenue * 0.8
        total_assets = 500 * scale * (1 + 0.08 * i)
        total_liabilities = total_assets * 0.6
        net_profit = revenue * profit_rate
        rows.append(
            dict(
                company=company, year=year, source="synthetic",
                revenue=revenue, cogs=cogs, gross_profit=revenue - cogs,
                net_profit=net_profit, net_profit_parent=net_profit * 0.9,
                operating_cash_flow=net_profit * 1.2,
                inventory=100 * scale * (1 + 0.05 * i), total_assets=total_assets,
                total_liabilities=total_liabilities, total_equity=total_assets - total_liabilities,
                parent_equity=(total_assets - total_liabilities) * 0.9,
                interest_bearing_debt=total_liabilities * 0.5,
                current_assets=total_assets * 0.6, current_liabilities=total_liabilities * 0.7,
            )
        )
    return rows


def frame(*parts) -> pd.DataFrame:
    return pd.DataFrame([r for part in parts for r in part]).sort_values(["company", "year"]).reset_index(drop=True)


class MetricsTests(unittest.TestCase):
    def setUp(self):
        self.df = frame(make_rows("AAA", [2021, 2022, 2023]), make_rows("BBB", [2021, 2022, 2023], 2.0, 0.08))

    def test_roe_uses_average_parent_equity(self):
        r = compute_ratios(self.df, "average")
        a = self.df[self.df.company == "AAA"].reset_index(drop=True)
        expected = a.loc[1, "net_profit_parent"] / ((a.loc[0, "parent_equity"] + a.loc[1, "parent_equity"]) / 2)
        got = r[(r.company == "AAA") & (r.year == 2022)]["roe"].iloc[0]
        self.assertAlmostEqual(got, expected, places=9)

    def test_first_year_is_nan_with_average_basis(self):
        r = compute_ratios(self.df, "average")
        first = r[r.year == 2021]
        self.assertTrue(first["roe"].isna().all())
        self.assertTrue(first["roa"].isna().all())
        self.assertTrue(first["inventory_turnover"].isna().all())
        self.assertFalse(first["gross_margin"].isna().any())  # not an average-based ratio

    def test_missing_year_breaks_the_average(self):
        df = frame(make_rows("AAA", [2021, 2023]))
        r = compute_ratios(df, "average")
        self.assertTrue(r["roe"].isna().all())

    def test_end_basis_uses_closing_balance(self):
        r = compute_ratios(self.df, "end")
        row = self.df[(self.df.company == "AAA") & (self.df.year == 2021)].iloc[0]
        got = r[(r.company == "AAA") & (r.year == 2021)]["roe"].iloc[0]
        self.assertAlmostEqual(got, row["net_profit_parent"] / row["parent_equity"], places=9)

    def test_inventory_turnover_and_days(self):
        r = compute_ratios(self.df, "end")
        row = r[(r.company == "AAA") & (r.year == 2021)].iloc[0]
        self.assertAlmostEqual(row["inventory_turnover"], 800 / 100)
        self.assertAlmostEqual(row["days_inventory"], 365 / 8)

    def test_leverage_and_liquidity(self):
        r = compute_ratios(self.df)
        row = r[(r.company == "AAA") & (r.year == 2021)].iloc[0]
        self.assertAlmostEqual(row["debt_to_equity_total"], 0.6 / 0.4)
        self.assertAlmostEqual(row["debt_to_equity_interest"], 0.3 / 0.4)
        self.assertAlmostEqual(row["current_ratio"], 0.6 / (0.6 * 0.7))
        self.assertAlmostEqual(row["quick_ratio"], (300 - 100) / 210)

    def test_zero_denominator_gives_nan_not_inf(self):
        df = self.df.copy()
        df.loc[0, "revenue"] = 0
        r = compute_ratios(df, "end")
        self.assertTrue(math.isnan(r.loc[0, "net_margin"]))

    def test_dupont_product_equals_roe_on_every_row(self):
        for basis in ("average", "end"):
            d = dupont(self.df, basis).dropna()
            self.assertFalse(d.empty)
            self.assertLess(d["roe_check_gap"].max(), 1e-12)

    def test_dupont_gap_shares_add_to_one(self):
        d = dupont(self.df, "average")
        gap = dupont_gap(d, "AAA", "BBB", 2023)
        self.assertAlmostEqual(gap["share_of_roe_gap"].sum(), 1.0, places=9)
        a = d[(d.company == "AAA") & (d.year == 2023)]["roe_direct"].iloc[0]
        b = d[(d.company == "BBB") & (d.year == 2023)]["roe_direct"].iloc[0]
        self.assertAlmostEqual(gap["log_diff"].sum(), math.log(a / b), places=9)

    def test_dupont_gap_rejects_first_year(self):
        d = dupont(self.df, "average")
        with self.assertRaises(ValueError):
            dupont_gap(d, "AAA", "BBB", 2021)


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.df = frame(make_rows("AAA", [2021, 2022]))

    def test_clean_data_has_no_issue(self):
        self.assertEqual(validate(self.df), [])

    def test_balance_sheet_mismatch_is_flagged(self):
        self.df.loc[0, "total_equity"] += 50
        msgs = validate(self.df)
        self.assertTrue(any("tài sản" in m for m in msgs), msgs)

    def test_gross_profit_mismatch_is_flagged(self):
        self.df.loc[0, "gross_profit"] = 500
        self.assertTrue(any("lợi nhuận gộp" in m for m in validate(self.df)))

    def test_negative_cogs_is_flagged(self):
        self.df.loc[0, "cogs"] = -800
        self.assertTrue(any("cogs" in m for m in validate(self.df)))

    def test_year_gap_is_flagged(self):
        df = frame(make_rows("AAA", [2021, 2023]))
        self.assertTrue(any("thiếu năm" in m for m in validate(df)))

    def test_empty_cells_do_not_raise_false_alarms(self):
        df = self.df.copy()
        df.loc[:, ["gross_profit", "total_equity"]] = float("nan")
        self.assertEqual(validate(df), [])


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.df = frame(make_rows("AAA", [2021, 2022, 2023]), make_rows("BBB", [2021, 2022, 2023], 2.0, 0.08))
        self.summary = report.build_summary(compute_ratios(self.df), dupont(self.df))

    def test_summary_has_one_row_per_metric_and_company(self):
        self.assertEqual(len(self.summary), len(report.METRICS) * 2)
        self.assertEqual(list(self.summary.index.names), ["Nhóm", "Chỉ số", "Công ty"])

    def test_formatting_uses_percent_multiple_and_dash(self):
        text = report.format_summary(self.summary)
        roe = text.loc[("Sinh lời", "ROE", "AAA")]
        self.assertEqual(roe[2021], "—")            # no opening balance in the first year
        self.assertTrue(roe[2022].endswith("%"))
        turnover = text.loc[("DuPont", "DuPont 2: Vòng quay tổng tài sản", "AAA")]
        self.assertTrue(turnover[2022].endswith("x"))

    def test_excel_keeps_numbers_and_percent_format(self):
        from openpyxl import load_workbook

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ket_qua.xlsx"
            report.write_excel(self.summary, self.df, path)
            ws = load_workbook(path)["Tổng hợp"]
            cell = next(r for r in ws.iter_rows(min_row=2) if r[1].value == "ROE" and r[2].value == "AAA")[4]
            self.assertIsInstance(cell.value, float)
            self.assertEqual(cell.number_format, "0.0%")


class LoadAndCliTests(unittest.TestCase):
    def test_load_rejects_duplicate_company_year(self):
        df = frame(make_rows("AAA", [2021, 2021]))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "f.csv"
            df.to_csv(path, index=False)
            with self.assertRaises(ValueError):
                load_financials(path)

    def test_load_rejects_text_in_numeric_column(self):
        df = frame(make_rows("AAA", [2021])).astype({"revenue": object})
        df.loc[0, "revenue"] = "1,234"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "f.csv"
            df.to_csv(path, index=False)
            with self.assertRaises(ValueError):
                load_financials(path)

    def test_cli_end_to_end_writes_tables_and_charts(self):
        df = frame(make_rows("AAA", [2021, 2022, 2023]), make_rows("BBB", [2021, 2022, 2023], 2.0, 0.08))
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "f.csv", Path(tmp) / "out"
            df.to_csv(src, index=False)
            code = main(["--input", str(src), "--out", str(out), "--gap", "AAA", "BBB", "--year", "2023"])
            self.assertEqual(code, 0)
            for name in ("ratios.csv", "dupont.csv", "ket_qua.xlsx", "roe.png", "dupont_panel.png", "dupont_gap_AAA_BBB_2023.csv"):
                self.assertTrue((out / name).exists(), name)

    def test_cli_missing_input_returns_error_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(main(["--input", str(Path(tmp) / "nope.csv"), "--out", tmp]), 1)

    def test_cli_on_empty_template_does_not_crash(self):
        template = Path(__file__).resolve().parents[1] / "data" / "input" / "financials_template.csv"
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(main(["--input", str(template), "--out", tmp]), 0)


if __name__ == "__main__":
    unittest.main()
