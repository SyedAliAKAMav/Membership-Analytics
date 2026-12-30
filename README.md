# Membership Analytics

A commercial insights case study for a fictional direct-to-consumer beauty membership business. The question: **where should the business focus to grow contribution while keeping members engaged?**

This is an AI-assisted portfolio prototype built using entirely synthetic data. It contains no actual company or customer data and makes no claims about any real beauty retailer.

## Read the commercial story

- [Executive review and recommendations](report/commercial_review.md)
- [Standalone HTML dashboard](report/dashboard.html) — download and open in a browser for cohort heatmaps and charts.
- [Metric definitions and caveats](docs/metrics.md)
- [dbt models](models/) and [data tests](tests/)

The dataset covers January–December 2025, with 1,284 synthetic members, 3,940 orders, and eight fictional products. The modelling layer has 10 SQL models and 18 quality checks (the original 16 verified with `dbt build`; two additional lifecycle and retention checks validated against the synthetic data).

## Business questions

| Question | Analytic approach |
|---|---|
| Is the membership base growing sustainably? | Membership bridge, opening-base churn, monthly revenue |
| Where should acquisition spend go? | Comparable three-month contribution after CAC, retention and repeat purchase |
| When do members leave? | Cohort retention grid covering only observed months |
| What is a member worth? | Observed gross contribution across fixed three- and six-month horizons |
| Which launches bring shoppers in? | First 30-day orders, reach, first-time shoppers, net sales and gross margin |
| Does early engagement relate to retention? | Within-channel comparison of join-month shopping and third-month retention |

## Run locally

Python 3.12 was used for the verified build. No accounts, keys or external data required.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/generate_data.py
dbt build --profiles-dir .
python scripts/build_report.py
```

Open `report/dashboard.html`. The deterministic generator creates five dbt CSV seeds locally; the raw data and database are intentionally excluded from version control. Re-run the same commands to reproduce the results.

## Approach

```text
Python synthetic data generator
    ↓ members / orders / products / calendar / config
dbt seeds → staging views → member-month fact
    ↓
monthly performance · cohorts · member value · acquisition
product launch performance · early shopping retention
    ↓
DuckDB → Python reporting → HTML dashboard + decision brief
```

Each model has a defined grain. Active member-months include members with no orders. Channel comparisons use complete observation horizons to avoid penalising newer cohorts. The tests check unique identifiers, eligibility, reconciliation, member movement, cohort bounds, retention monotonicity, membership lifecycle dates and launch counts.

## Analytical decisions

- A channel’s historical acquisition economics should inform a **test**, not an automatic budget move.
- Early shopping and retention are associated in the simulation; an onboarding experiment would test whether that relationship is causal.
- Product launch performance is compared over a common 30-day window and normalised for membership-base size; first-time shoppers are not necessarily newly acquired members.

## Boundaries

This is an illustrative case study, not a production data platform. Membership fees are assumed monthly; no reactivations, inventory constraints, refunds or multi-product baskets are simulated. The data-generating assumptions intentionally create commercial differences. Gross contribution excludes fulfilment, overhead, fees and taxes, and is not profit. Observed member value is not a forecast of lifetime value. No proprietary reporting tool integration or real company experience is claimed.
