"""Build the web slide deck and the one-pager / dashboard canvas from the live demo model.

    python design/build_design.py        (from the repository root)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "design"))

import corp_kit as K  # noqa: E402

from financials.company import demo_assumptions  # noqa: E402
from risk.assessment import breakeven_entry_multiple  # noqa: E402
from scenarios.scenarios import run_scenarios, scenario_summary  # noqa: E402
from scenarios.sensitivity import sensitivity_1d  # noqa: E402
from transaction.model import run_lbo  # noqa: E402

a = demo_assumptions()
r = run_lbo(a)
su, op, ds, ex, rt, at = r.sources_uses, r.operating, r.debt, r.exit, r.returns, r.attribution
sc = scenario_summary(run_scenarios(a))
be = breakeven_entry_multiple(a, 0.20)
years = ["Close"] + [f"Year {i}" for i in range(1, ex.exit_year + 1)]
n = ex.exit_year + 1
senior = [ds.senior_leverage[i] * op.ebitda[i] for i in range(n)]
other = [ds.total_debt[i] - senior[i] for i in range(n)]
f1 = lambda v: f"{v:,.1f}"
FOOT = "Synthetic demonstration company · every figure computed by the model · not investment advice"
total_src = su.senior_debt + su.sub_debt + su.revolver_draw + su.rollover_equity + su.sponsor_equity + su.existing_cash_used


def oneway(param, label):
    t = sensitivity_1d(a, param)
    lo, hi = t["IRR"].iloc[0], t["IRR"].iloc[-1]
    return label, f"{t.index[0]} to {t.index[-1]}", lo, hi


ways = [oneway("entry_multiple", "Entry multiple"), oneway("exit_multiple", "Exit multiple"), oneway("margin", "EBITDA margin"),
        oneway("growth", "EBITDA growth"), oneway("leverage", "Leverage at close"), oneway("rates", "Interest rates")]
ways.sort(key=lambda w: -abs(w[3] - w[2]))
ent = sensitivity_1d(a, "entry_multiple")

slides = [
    {"type": "cover", "id": "cover", "eyebrow": "LBO model · synthetic demonstration deal",
     "title": ["Meridian Flow Controls", "Leveraged buyout"], "lede": f"Entry at {a.transaction.entry_multiple:.1f}x EBITDA · {ds.leverage[0]:.1f}x leverage · year-{ex.exit_year} exit",
     "tag": "Synthetic company for demonstration · not a real business or transaction"},
    {"type": "kpi", "id": "summary", "eyebrow": "Executive summary",
     "title": f"{rt.irr:.1%} IRR and {rt.moic:.2f}x MOIC: below the 20% hurdle, so renegotiate the price",
     "cards": [("Enterprise value", f1(r.entry.enterprise_value), f"{a.transaction.entry_multiple:.1f}x LTM EBITDA of {op.ebitda[0]:.1f}"),
               ("Debt at close", f1(ds.total_debt[0]), f"{ds.leverage[0]:.1f}x EBITDA"),
               ("Sponsor equity", f1(su.sponsor_equity), f"{su.sponsor_equity / total_src:.0%} of sources"),
               ("Gross IRR / MOIC", f"{rt.irr:.1%}", f"{rt.moic:.2f}x · target 20% / 2.0x")],
     "points": [f"The deal clears 20% only at an entry multiple of {be:.2f}x or below.",
                f"Leverage adds {(rt.irr - rt.unlevered_irr) * 100:.1f} points: the business alone earns {rt.unlevered_irr:.1%} unlevered.",
                f"The bear case returns {sc.loc['MOIC (x)', 'Bear']:.2f}x ({sc.loc['Gross IRR', 'Bear']:.1%}) with {int(sc.loc['Critical risk flags', 'Bear'])} critical covenant flags."]},
    {"type": "split", "id": "sources", "eyebrow": "Sources and uses", "title": f"{f1(total_src)} funded {su.sponsor_equity / total_src:.0%} by sponsor equity",
     "header": ["Sources", "Amount", "% of total"], "widths": [56, 22, 22], "hl": 5,
     "rows": [["Senior term loan", f1(su.senior_debt), f"{su.senior_debt / total_src:.1%}"],
              ["Subordinated debt", f1(su.sub_debt), f"{su.sub_debt / total_src:.1%}"],
              ["Revolver", f1(su.revolver_draw), f"{su.revolver_draw / total_src:.1%}"],
              ["Existing cash used", f1(total_src - su.senior_debt - su.sub_debt - su.revolver_draw - su.rollover_equity - su.sponsor_equity), ""],
              ["Sponsor equity", f1(su.sponsor_equity), f"{su.sponsor_equity / total_src:.1%}"],
              ["Total sources", f1(total_src), "100.0%"]],
     "side_cards": [("Purchase enterprise value", f1(r.entry.enterprise_value)), ("Senior / total leverage", f"{ds.senior_leverage[0]:.1f}x / {ds.leverage[0]:.1f}x"),
                    ("Senior / subordinated rate", "8.5% / 12.0%")]},
    {"type": "bars", "id": "operations", "eyebrow": "Operating model", "title": f"EBITDA grows from {op.ebitda[0]:.0f} to {op.ebitda[ex.exit_year]:.1f} by year {ex.exit_year}",
     "rows": [(years[i] if i else "LTM", op.ebitda[i], f"{op.ebitda[i]:.1f} · {op.margin[i]:.1%} margin", "navy" if i == ex.exit_year else "blue") for i in range(n)],
     "note": "Revenue growth steps down from 8% to 5%; margin expands from 20.0% to 22.0%. Synthetic driver inputs."},
    {"type": "bars", "id": "debt", "eyebrow": "Debt paydown", "title": f"The cash sweep repays {rt.debt_repaid:.1f}: leverage falls from {ds.leverage[0]:.1f}x to {ds.leverage[ex.exit_year]:.1f}x",
     "rows": [(years[i], ds.total_debt[i], f"{ds.total_debt[i]:.1f} · {ds.leverage[i]:.1f}x", "navy") for i in range(n)],
     "note": f"Total debt by year. Minimum DSCR {min(ds.dscr[1:n]):.2f}x; interest coverage rises from {ds.interest_coverage[1]:.2f}x to {ds.interest_coverage[ex.exit_year]:.2f}x."},
    {"type": "bars", "id": "returns", "eyebrow": "Sponsor returns", "title": f"Leverage lifts {rt.unlevered_irr:.1%} to {rt.irr:.1%}, still short of 20%",
     "rows": [("Unlevered IRR", rt.unlevered_irr, f"{rt.unlevered_irr:.1%}", "blue"), ("Gross sponsor IRR", rt.irr, f"{rt.irr:.1%}", "navy"),
              ("Fund hurdle", 0.20, "20.0% hurdle", "amber")],
     "cards": [("Exit enterprise value", f1(ex.enterprise_value), f"{ex.exit_multiple:.1f}x {ex.exit_ebitda:.1f} EBITDA"),
               ("Exit net debt", f1(ex.net_debt), f"{ds.leverage[ex.exit_year]:.1f}x EBITDA"),
               ("Sponsor proceeds", f1(rt.total_proceeds), f"on {f1(rt.equity_invested)} invested"),
               ("Profit", f1(rt.profit), f"{rt.moic:.2f}x MOIC")]},
    {"type": "bars", "id": "attribution", "eyebrow": "Value creation", "title": f"EBITDA growth drives {at.ebitda_growth / at.total_value_creation:.0%} of the {at.total_value_creation:.1f} created",
     "rows": [("EBITDA growth", at.ebitda_growth, f1(at.ebitda_growth), "navy"), ("Debt paydown", at.deleveraging, f1(at.deleveraging), "blue"),
              ("Multiple expansion", at.multiple_expansion, f1(at.multiple_expansion), "blue"), ("Fees and costs", at.fees, f1(at.fees), "amber")],
     "note": "Exit multiple equals entry multiple, so none of the return depends on multiple expansion."},
    {"type": "table", "id": "entry", "eyebrow": "Price sensitivity", "title": "Each half-turn of entry multiple moves IRR by about 2.5 points",
     "header": ["Entry EV / EBITDA", "Sponsor equity", "MOIC", "Gross IRR"], "widths": [34, 22, 22, 22], "hl": list(ent.index).index("10.0x"),
     "rows": [[i, f1(row["Sponsor equity"]), f"{row['MOIC']:.2f}x", f"{row['IRR']:.1%}"] for i, row in ent.iterrows()],
     "points": [f"Break-even entry multiple for a 20% IRR: {be:.2f}x (solved on the full model).", "Exit multiple held at 10.0x in every row."]},
    {"type": "bars", "id": "drivers", "kind": "trows", "eyebrow": "Risk ranking", "title": "Price and exit multiple move returns most; rates barely matter",
     "rows": [(f"{lab} ({rng})", abs(hi - lo), f"{lo:.1%} to {hi:.1%}", "navy") for lab, rng, lo, hi in ways],
     "note": "Gross IRR across each one-way range, all other inputs at base."},
    {"type": "table", "id": "scenarios", "eyebrow": "Scenarios", "title": "The bear case loses capital and breaches covenants",
     "header": ["", "Bull", "Base", "Bear"], "widths": [40, 20, 20, 20], "hl": 1,
     "rows": [["Exit EBITDA (year 5)"] + [f1(sc.loc["Exit EBITDA (Year 5)", c]) for c in ("Bull", "Base", "Bear")],
              ["Gross IRR"] + [f"{sc.loc['Gross IRR', c]:.1%}" for c in ("Bull", "Base", "Bear")],
              ["MOIC"] + [f"{sc.loc['MOIC (x)', c]:.2f}x" for c in ("Bull", "Base", "Bear")],
              ["Exit leverage"] + [f"{sc.loc['Exit leverage (x)', c]:.1f}x" for c in ("Bull", "Base", "Bear")],
              ["Minimum DSCR"] + [f"{sc.loc['Minimum DSCR (x)', c]:.2f}x" for c in ("Bull", "Base", "Bear")],
              ["Critical risk flags"] + [f"{int(sc.loc['Critical risk flags', c])}" for c in ("Bull", "Base", "Bear")]],
     "points": ["Bear: growth −4 pts, margin −2.5 pts, exit multiple −1.5 turns and rates +1.5 pts, among other changes."]},
    {"type": "recs", "id": "recommendation", "eyebrow": "Recommendation", "title": "Marginal: renegotiate the price before approval",
     "boxes": [("Price and structure", [f"Bid at or below {be:.2f}x EBITDA to reach a 20% IRR.", "Keep leverage at 5.5x; more debt raises IRR but adds covenant risk.",
                                        "Hold the exit multiple at entry; do not underwrite expansion."]),
               ("Protection", ["Widen the interest-coverage covenant for the bear case.", "Confirm the margin plan: each point of margin is worth about 2 points of IRR.",
                               "Test the downside with the lenders before signing."])]},
    {"type": "points", "id": "method", "dark": True, "eyebrow": "Methodology", "title": "One Python engine behind every number",
     "points": ["Annual three-statement LBO: operating model, tranche-level debt schedule with cash sweep, exit and sponsor returns.",
                "Entry valuation, Sources and Uses and fees; sponsor equity is the residual source.",
                "Every sensitivity cell and scenario is a full rerun of the model.",
                "A 13-sheet formula-driven Excel model ties to the engine to six decimals.",
                "The company and every input are synthetic."]},
]
K.deck(ROOT / "design" / "slides", "LeverEdge - Meridian Flow Controls LBO (synthetic)", slides, FOOT,
       [("Deal and structure", "cover"), ("Operations, debt and returns", "operations"), ("Sensitivity and scenarios", "entry"), ("Recommendation", "recommendation")])

kp_one = [("Enterprise value", f1(r.entry.enterprise_value), f"{a.transaction.entry_multiple:.1f}x EBITDA"), ("Debt at close", f1(ds.total_debt[0]), f"{ds.leverage[0]:.1f}x EBITDA"),
          ("Sponsor equity", f1(su.sponsor_equity), f"{su.sponsor_equity / total_src:.0%} of sources"), ("Gross IRR", f"{rt.irr:.1%}", "vs 20% hurdle"),
          ("MOIC", f"{rt.moic:.2f}x", "vs 2.0x target")]
stack = [("Senior", su.senior_debt / total_src * 100, K.NAVY), ("Sub", su.sub_debt / total_src * 100, K.BLUE), ("Equity", su.sponsor_equity / total_src * 100, "{{accent}}")]
scen_tbl = (["Case", "IRR", "MOIC", "Exit lev.", "Flags"], [[c, f"{sc.loc['Gross IRR', c]:.1%}", f"{sc.loc['MOIC (x)', c]:.2f}x", f"{sc.loc['Exit leverage (x)', c]:.1f}x",
                                                         f"{int(sc.loc['Critical risk flags', c])}"] for c in ("Bull", "Base", "Bear")])
debt_tbl = (["Year", "Total debt", "Leverage", "DSCR"], [[years[i], f1(ds.total_debt[i]), f"{ds.leverage[i]:.1f}x", "" if i == 0 else f"{ds.dscr[i]:.2f}x"] for i in range(n)])
onepager = {"page_title": "LeverEdge deal summary", "h": 1280, "board": "IC one-pager", "eyebrow": "LeverEdge · Investment committee summary",
            "title": "Meridian Flow Controls: buyout at 10.0x with 5.5x leverage", "subline": "Synthetic industrial flow-control company · 5-year hold · exit at entry multiple",
            "rec_title": "Verdict", "rec_lines": [("Marginal:", "renegotiate terms"), ("Clears 20%", f"at {be:.2f}x entry or below")],
            "kpis": kp_one,
            "left": [{"title": "Sources and uses", "stack": stack, "table": (["Source", "Amount", "%"], [["Senior term loan", f1(su.senior_debt), f"{su.senior_debt / total_src:.1%}"],
                      ["Subordinated debt", f1(su.sub_debt), f"{su.sub_debt / total_src:.1%}"], ["Sponsor equity", f1(su.sponsor_equity), f"{su.sponsor_equity / total_src:.1%}"],
                      ["Total sources (incl. cash used)", f1(total_src), "100.0%"]]), "total": True},
                     {"title": "Debt paydown", "table": debt_tbl}],
            "right": [{"title": "Returns", "table": (["Measure", "Value"], [["Exit EV", f1(ex.enterprise_value)], ["Exit net debt", f1(ex.net_debt)], ["Sponsor proceeds", f1(rt.total_proceeds)],
                                                                         ["Unlevered IRR", f"{rt.unlevered_irr:.1%}"], ["Gross IRR / MOIC", f"{rt.irr:.1%} / {rt.moic:.2f}x"]])},
                      {"title": "Value creation", "bars": [("EBITDA growth", at.ebitda_growth, f1(at.ebitda_growth)), ("Debt paydown", at.deleveraging, f1(at.deleveraging)),
                                                           ("Fees and costs", at.fees, f1(at.fees))]},
                      {"title": "Scenarios", "table": scen_tbl}],
            "risks_title": "What moves IRR most (one-way ranges)", "risks": [(f"{lab}", f"{lo:.1%} to {hi:.1%}", rng) for lab, rng, lo, hi in ways[:4]],
            "boxes": [("Conditions", f"Price at or below {be:.2f}x · exit underwritten at entry multiple · margin plan confirmed"),
                      ("Covenants", "Widen interest-coverage headroom: the bear case breaches 1.75x in years 1 to 3")],
            "foot": FOOT}
dash = {"page_title": "LeverEdge dashboard redesign", "h": 1320, "brand": "LeverEdge · LBO platform", "tag": "Synthetic demo",
        "toggles": ["Base", "Bull", "Bear"], "toggle_label": "Scenario",
        "nav": ["Overview", "Entry and S&U", "Operating model", "Debt", "Exit and returns", "Sensitivity", "Scenarios", "Advanced", "Risk and checks", "Export"],
        "side_note": ("Model checks", f"{sum(ok for ok, _ in r.checks().values())} of {len(r.checks())} passing", "Sources equal uses, debt schedule ties, IRR equals XIRR"),
        "title": "Overview", "subline": "Meridian Flow Controls (synthetic) · entry 10.0x · 5.5x leverage · year-5 exit",
        "alert": ("Marginal: renegotiate terms.", f"Gross IRR {rt.irr:.1%} is below the 20% hurdle; break-even entry {be:.2f}x."),
        "kpis": [("Enterprise value", f1(r.entry.enterprise_value), "10.0x EBITDA"), ("Debt at close", f1(ds.total_debt[0]), "5.5x EBITDA"),
                 ("Sponsor equity", f1(su.sponsor_equity), f"{su.sponsor_equity / total_src:.0%} of sources"), ("Sponsor proceeds", f1(rt.total_proceeds), "year-5 exit"),
                 ("MOIC", f"{rt.moic:.2f}x", "target 2.0x"), ("Gross IRR", f"{rt.irr:.1%}", "target 20%")],
        "chart": {"title": "Debt balance by tranche", "sub": f"Leverage falls from {ds.leverage[0]:.1f}x to {ds.leverage[ex.exit_year]:.1f}x",
                  "labels": years, "ticks": years, "series": [("Senior term loan", senior, K.NAVY), ("Subordinated debt", other, K.STEEL)]},
        "rows": [[{"title": "Scenarios", "table": scen_tbl}, {"title": "What moves IRR most", "bars": [(lab, abs(hi - lo), f"{lo:.0%}–{hi:.0%}") for lab, _, lo, hi in ways]}],
                 [{"title": "Sources and uses", "stack": stack, "table": (["Source", "Amount", "%"], [["Senior", f1(su.senior_debt), f"{su.senior_debt / total_src:.1%}"],
                   ["Subordinated", f1(su.sub_debt), f"{su.sub_debt / total_src:.1%}"], ["Sponsor equity", f1(su.sponsor_equity), f"{su.sponsor_equity / total_src:.1%}"]])},
                  {"title": "Value creation", "bars": [("EBITDA growth", at.ebitda_growth, f1(at.ebitda_growth)), ("Debt paydown", at.deleveraging, f1(at.deleveraging)),
                                                       ("Fees and costs", at.fees, f1(at.fees))]}]],
        "foot": FOOT}
K.canvas(ROOT / "design" / "canvas", "LeverEdge - IC One-Pager and Dashboard Design", onepager, dash)
print("built")
