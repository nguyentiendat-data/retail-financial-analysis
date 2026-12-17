# Financial statement analysis of Vietnamese listed retailers

Compare profitability, operating efficiency and financial risk of three listed retail companies (default: MWG, FRT, PNJ) from their audited consolidated financial statements, and use a DuPont decomposition to explain why their ROE differs.

> **Status:** draft data loaded (2021-2025). Figures come from aggregator sites and broker reports, not yet checked against the audited statements. See `docs/nguon_so_lieu.md` before using any result. Findings below are placeholders until that check is done.

## What it does

1. Reads one CSV of key statement items (billion VND), one row per company-year (`data/input/`).
2. Checks the data: balance sheet identity, gross profit, missing years, sign errors.
3. Computes gross/net margin, ROA, ROE, inventory turnover and days, debt-to-equity (total and interest-bearing), current and quick ratio, operating cash flow vs profit.
4. Three-factor DuPont (net margin x asset turnover x equity multiplier) with a built-in check that the product equals ROE, and a split of the ROE gap between two companies.
5. Prints a readable result table (metrics x years) and writes `outputs/ket_qua.xlsx` (Excel, real number formats), `ratios.csv`, `dupont.csv` and charts to `outputs/`.

## Run

```
pip install -r requirements.txt
python -m src.run_analysis --input data/input/financials.csv --out outputs
python -m src.run_analysis --gap MWG PNJ --year 2025
python -m unittest discover -s tests -v
```

How to fill in the data: see `data/README.md`. Formulas: `docs/cong_thuc.md`. Write-up: `docs/ghi_chu.md`.

## Method notes

- ROE uses profit attributable to the parent's shareholders over the parent's average equity. ROA uses total after-tax profit over average total assets.
- Average-based ratios are empty for a company's first year in the file (no opening balance).
- Leverage and liquidity ratios use closing balances.
- Charts show up to three companies, one fixed colour each.

## Findings

Draft: computed on figures not yet checked against the audited statements (see `docs/nguon_so_lieu.md`). Full write-up in `docs/ghi_chu.md`.

- **ROE:** 2025 ROE is similar across the three companies (FRT 26.1%, MWG 23.3%, PNJ 23.1%). PNJ was the most stable over 2022-2025; MWG and FRT both fell sharply in 2023 and recovered.
- **What drives the ROE gap (DuPont):** PNJ relies on net margin (8.1%) with almost no leverage (1.5x); FRT on leverage (6.5x) and asset turnover (2.6x) with a 1.6% margin; MWG sits between. Similar ROE, different risk profile.
- **Inventory and operating efficiency:** MWG cut days of inventory from 98 to 72 (2022-2025); PNJ's rose from 126 to 193 while its revenue fell in 2025 and profit rose.
- **Financial risk:** FRT has the highest leverage (liabilities/equity 3.6x), the lowest quick ratio (0.53x) and negative operating cash flow in 2021-2023. PNJ's operating cash flow is small relative to profit (0.01x in 2025).

## Limitations

- Three companies with different business models (electronics and grocery, pharmacy and phones, jewellery): ratios such as inventory turnover and D/E are not directly comparable across them.
- Ratios come from annual statements only; no market valuation, no segment data.
- Restated prior-year figures can shift ratios; see the `source` column for what was used.
