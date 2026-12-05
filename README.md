# LeverEdge | LBO modeling platform

[![tests](https://github.com/KartikPawar1411/leveredge/actions/workflows/tests.yml/badge.svg)](https://github.com/KartikPawar1411/leveredge/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.12%2B-0A2540)
![demo deal](https://img.shields.io/badge/demo_deal-18.1%25_IRR_%7C_2.30x_MOIC-1F5AA6)
![tests](https://img.shields.io/badge/pytest-80_tests-0A2540)
![Lint](https://img.shields.io/badge/lint-ruff-2a78d6)
![License](https://img.shields.io/badge/license-MIT-898781)

**A leveraged buyout model in Python, from purchase price to sponsor IRR, with every number traceable. It ships as a Streamlit dashboard, a 13-sheet formula-driven Excel model and an auto-written Investment Committee memo.**

**Result.** The demo deal buys a synthetic industrial company at **10.0x EBITDA** (EV 1,000.0) with **5.5x leverage**, and exits in year 5 at the same multiple. It returns **18.1% IRR and 2.30x MOIC against a 20% hurdle**, so the model's own verdict is *"Marginal – renegotiate terms"*:
- It clears the hurdle at an entry multiple of **9.62x**, solved by root-finding on the full model.
- Leverage adds **4.1 points** of IRR: the business alone earns 14.0% unlevered.
- The bear case loses capital (**0.86x, −2.9%**) and breaches its interest-coverage covenant in years 1 to 3.

[![LeverEdge dashboard: overview](docs/img/hero.png)](docs/img/overview.png)
<sub>The dashboard's Overview tab for the demo deal. Click for the full screen.</sub>

| Open | What it is |
|---|---|
| [**Dashboard**](#quick-start) | Streamlit app with ten tabs: overview, entry and Sources and Uses, operating model, debt, exit and returns, sensitivity, scenarios, advanced structures, risk and checks, export |
| [**Excel model**](docs/samples/LeverEdge_LBO_Model_demo.xlsx) | 13 sheets with live formulas and banking colour conventions; ties to the Python engine to six decimals |
| [**IC memo**](docs/samples/LeverEdge_IC_Report_demo.pdf) | Eight-page Investment Committee memorandum whose recommendation is computed from the model outputs |
| [**Formulas**](docs/FORMULAS.md) | Every formula in calculation order, plus a fully hand-calculated reference deal |
| [**Interview Q&A**](docs/INTERVIEW_QA.md) | 25 technical LBO interview questions answered with this model |
| [**Slide deck and one-pager**](design/) | 12-slide web deck, IC one-pager and a dashboard redesign, rebuilt from the model by `design/build_design.py` |

> **The demo company is synthetic.** "Meridian Flow Controls (SYNTHETIC DEMO)" is invented. No figure in this project describes a real company, and nothing here is investment advice.

## The deal in 30 seconds

| | |
|---|---:|
| Entry: EV / LTM EBITDA | **1,000.0** / 100.0 = **10.0x** |
| Debt at close (senior 4.0x at 8.5%, subordinated 1.5x at 12.0%) | **550.0** (5.5x EBITDA) |
| Sponsor equity | **493.8** (47% of sources) |
| Exit (year 5, 10.0x on 148.6 EBITDA) | EV 1,485.5, net debt 329.9 |
| Sponsor proceeds | **1,133.4** |
| MOIC / gross IRR | **2.30x / 18.1%** (target 2.0x / 20%) |
| Unlevered company IRR / uplift from leverage | 14.0% / **+4.1 pts** |
| Debt repaid from operating cash flow | 210.1 (leverage 5.5x → 2.3x) |
| Break-even entry multiple for a 20% IRR | **9.62x** |
| Bull / bear IRR (MOIC) | 26.4% (3.22x) / −2.9% (0.86x) |

## What the model shows

All of these are computed by the engine for the demo inputs. None of them is fixed text.

**1. The price is the problem, not the business.** About 76% of the 639.6 of equity value created comes from EBITDA growth (485.5), with no multiple expansion. Every heatmap cell is a full rerun of the model: at 10.0x in and out the deal earns 18.1%, and it takes a cheaper entry or a higher exit multiple to reach 20%.

![IRR sensitivity heatmaps](docs/img/finding_sensitivity.png)

**2. Leverage works here, but only just.** Debt funds 53% of the capitalisation at 8.5% to 12.0% pre-tax, against a 14.0% unlevered return, so leverage lifts the sponsor IRR by 4.1 points. The cash sweep repays 210.1 of debt over five years and takes leverage from 5.5x to 2.3x.

![Debt paydown](docs/img/finding_debt.png)

**3. The downside breaks the structure.** Among other changes, the bear case cuts growth by 4 points, margins by 2.5 points and the exit multiple by 1.5 turns, and adds 1.5 points to rates. Leverage then rises to 5.9x instead of falling, and interest coverage breaches its 1.75x covenant in years 1 to 3. The memo's conditions are a price near 9.62x and more covenant headroom.

![Scenario comparison](docs/img/finding_scenarios.png)

**4. Every step from enterprise value to cash back is visible.** The exit bridge runs from 1,485.5 of enterprise value, less 339.9 of debt and 22.3 of exit costs, plus 10.0 of cash, to 1,133.4 for the sponsor.

![Exit bridge](docs/img/finding_exit_bridge.png)

<details>
<summary><b>Gallery: the full dashboard, the Excel model and the IC memo</b></summary>

**Dashboard**

| Overview | Sources and Uses |
|---|---|
| ![Overview](docs/img/overview.png) | ![Sources and Uses](docs/img/sources_uses.png) |

| Debt schedule | Exit and returns |
|---|---|
| ![Debt](docs/img/debt.png) | ![Returns](docs/img/returns.png) |

| Sensitivity | Scenarios |
|---|---|
| ![Sensitivity](docs/img/sensitivity.png) | ![Scenarios](docs/img/scenarios.png) |

**Excel model** (rendered from desktop Excel after a full recalculation)

![Excel: Transaction Overview](docs/img/excel_overview.png)
![Excel: Debt Schedule](docs/img/excel_debt_schedule.png)
![Excel: Sponsor Returns](docs/img/excel_sponsor_returns.png)
![Excel: Model Checks](docs/img/excel_model_checks.png)

**Investment Committee memo**

| Page 1 | Page 5 |
|---|---|
| ![IC memo page 1](docs/img/ic_report_p1.png) | ![IC memo page 5](docs/img/ic_report_p5.png) |

</details>

## Built to be checked

| | |
|---|---|
| **The model tells you when a deal does not work.** | The verdict, the conditions and the break-even multiple are computed from returns, downside resilience and flags. Change the inputs and they change. |
| **Every sensitivity cell is a full rerun.** | Each heatmap cell rebuilds Sources and Uses, the debt schedule and the exit. Nothing is scaled from the base IRR. A full model run takes about 1.5 ms. |
| **The Excel export is a real model.** | Thirteen sheets, live formulas, banking colour conventions. Recalculated in desktop Excel, its IRR, MOIC and net debt match the Python engine to six decimals. |
| **Problems are flagged, not absorbed.** | Liquidity shortfalls, unfunded maturities, covenant breaches and equity wipe-outs raise explicit flags. Infeasible structures return an error or `n/a`. |
| **Leverage is explained, not assumed.** | The unlevered company-level IRR is reported beside the sponsor IRR, so the contribution of debt is a number (here +4.1 points). |
| **Ten reconciliation checks on every run.** | Sources equal uses, both valuation bridges tie, no negative debt, revolver within commitment, minimum cash held, attribution adds up. The Excel Model Checks sheet repeats them with live formulas. |

## Presentation design

`design/` adds a presentation layer in the same navy and blue palette as the dashboard, Excel model and IC memo.
`python design/build_design.py` regenerates all of it from the live demo model:

- `design/slides/project/`: a 12-slide web deck (one HTML file per slide plus a shared `deck.css`)
- `design/canvas/project/`: an investment committee one-pager (`Main.dc.html`) and a dashboard redesign (`Dashboard.dc.html`)

| One-pager | Deck |
|---|---|
| ![IC one-pager](design/preview/one_pager.png) | ![Deck slides](design/preview/deck_slides_1.png) |

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

On macOS or Linux use `.venv/bin/python`. The app opens at `http://localhost:8501`. Requires Python 3.12 or later.

| Task | Command |
|---|---|
| Run the tests | `python -m pytest` |
| Lint | `python -m ruff check .` |
| Build the demo Excel model and PDF without the UI | `python scripts/generate_outputs.py` |
| Build from a saved assumption set | `python scripts/generate_outputs.py my_deal.json` |
| Recalculate an exported workbook in desktop Excel and print its checks (Windows) | `.\scripts\verify_excel.ps1 output\LeverEdge_LBO_Model_demo.xlsx` |
| Regenerate the dashboard screenshots | `python scripts/capture_screenshots.py` |

Deep links: `http://localhost:8501/?tab=sensitivity` opens a tab directly.

## What the model does

| Area | Implementation |
|---|---|
| Entry valuation | EV = multiple × LTM EBITDA; equity purchase price = EV − existing debt + existing cash |
| Sources and Uses | Sponsor equity is the residual; sources always equal uses; target cash is a source (excess) or a use (top-up), never both |
| Operating forecast | Driver-based (growth, margin) or detailed statement (COGS, SG&A, fixed costs); D&A, capex, NWC, cash taxes |
| Debt | Revolver, senior term loan, subordinated debt; mandatory amortisation, maturities, prioritised cash sweep, minimum cash, commitment cap |
| Interest | Default: opening balance × rate (non-circular). Optional: average balance solved by fixed-point iteration |
| Exit | Exit multiple × exit-year EBITDA, less net debt and exit costs; exit in years 3 to 7 |
| Returns | MOIC, gross IRR (annual periods), dated XIRR, unlevered company-level IRR, return attribution; net IRR only when fund fees and carry are switched on |
| Sensitivities | Seven one-dimensional tables and three heatmaps |
| Scenarios | Bull / Base / Bear with editable adjustments; liquidity, debt-service, maturity and covenant flags |
| Advanced (off by default) | Dividend recap, management rollover, management incentive pool, exit timing comparison, covenants, gross-to-net |
| Assessment | Rule-based verdict from returns, downside resilience and flags, plus the break-even entry multiple |

Every formula is documented in [docs/FORMULAS.md](docs/FORMULAS.md), including a fully hand-calculated reference deal.

## Architecture

```
financials/         typed, validated assumptions; company data loading; errors
transaction/        entry valuation; model.py orchestrates the full run (run_lbo)
capital_structure/  Sources and Uses, closing capital structure
operating_model/    pre-financing forecast
debt/               debt schedule, cash taxes, cash waterfall
returns/            exit valuation, IRR / XIRR solvers, sponsor returns, attribution
scenarios/          Bull/Base/Bear engine, sensitivity engine, exit timing
risk/               risk flags, covenant tests, investment assessment
exporters/          Excel workbook (XlsxWriter), IC report (ReportLab)
app/                Streamlit UI and Plotly charts (presentation only)
tests/              80 pytest tests
docs/               FORMULAS.md, INTERVIEW_QA.md, RESUME.md, samples/ (Excel, PDF), img/ (README images)
```

The engine has no UI imports. One function takes immutable, validated assumptions and returns an immutable result; the dashboard, exporters, scenarios and sensitivities all call it, so there is a single source of truth.

```python
from financials.company import demo_assumptions
from transaction.model import run_lbo

r = run_lbo(demo_assumptions())
print(f"{r.returns.moic:.2f}x  {r.returns.irr:.1%}")   # 2.30x  18.1%
print(all(ok for ok, _ in r.checks().values()))        # True: ten reconciliation checks
```

**Stack:** Python, pandas, NumPy, SciPy (Brent root-finding for IRR/XIRR and break-even price), Streamlit, Plotly, XlsxWriter, ReportLab, pytest, ruff, GitHub Actions.

## Testing and verification

| Item | Status |
|---|---|
| Engine | 80 automated tests pass, including a hand-calculated three-year deal with exact expected balances, taxes, MOIC and IRR, and a sweep over 81 parameter combinations asserting no negative debt and that minimum cash is either held or flagged |
| Directional checks | A higher purchase price lowers returns; higher rates reduce debt repayment; exit equity moves one-for-one with remaining net debt |
| Excel formulas | Recalculated in desktop Excel 16 for the demo and three stress cases (recap, rollover and MIP together; a distressed deal with an unfunded maturity; low leverage). Six outputs matched the engine to six decimals; zero formula-error cells |
| Dashboard | Exercised in a browser; a headless test covers the default render and the infeasible-input path |
| CI | GitHub Actions workflow runs lint, tests and the export build on Ubuntu and Windows, Python 3.12 and 3.13, on every push |

## Excel model

Sheets: Transaction Overview, Assumptions, Historical Financials, Sources and Uses, Operating Model, Debt Schedule, Cash Flow, Exit Valuation, Sponsor Returns, IRR Sensitivity, MOIC Sensitivity, Scenarios, Model Checks.

- Assumptions through Sponsor Returns are live formulas: change a blue input and the model recalculates, including `IRR()`.
- Colour code: blue on yellow = input, black = formula, green = cross-sheet link, purple italic = static engine output.
- Model Checks tests sources = uses, both valuation bridges, non-negative debt, revolver within commitment, minimum cash and attribution, and ties the key outputs to the Python engine.

## Known limitations

- **Excel sensitivity and scenario sheets are static values**, each computed by a full rerun of the Python engine. XlsxWriter cannot author Excel data tables, so these cells do not move when workbook inputs are edited. A live tie-out cell shows when the workbook has diverged from the exported base case.
- **The workbook always uses beginning-balance interest**, including when the app is set to average-balance interest.
- In detailed operating mode the workbook is driven by the implied EBITDA margins, not by COGS and SG&A lines.
- Existing debt is always refinanced at close (no assumed debt).
- Taxes: flat rate on EBIT less cash interest, floored at zero. No NOLs, no interest-deductibility cap, no tax shield from financing-fee amortisation.
- No interest income on cash, no PIK interest, fixed rates, annual periods with a year-end close.
- A liquidity shortfall is flagged, not resolved: the model does not simulate default, waivers or equity cures.
- Net IRR is a deal-level approximation (annual fee on invested equity, carry with full catch-up above a hurdle), not a fund waterfall.
- Developed on Windows with Python 3.15. CI runs the tests and export build on Ubuntu and Windows (Python 3.12 and 3.13); the dashboard has only been used interactively on Windows, macOS is untested, and the workbook has not been opened in LibreOffice or Google Sheets.

## Documentation

- [docs/FORMULAS.md](docs/FORMULAS.md): every formula, in calculation order
- [docs/INTERVIEW_QA.md](docs/INTERVIEW_QA.md): 25 technical interview questions and answers
- [docs/RESUME.md](docs/RESUME.md): resume bullets and talking points

## License

MIT. See [LICENSE](LICENSE).
