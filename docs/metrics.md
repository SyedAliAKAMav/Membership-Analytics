# Metric definitions

All amounts are GBP and the observation cutoff is 1 January 2026 (exclusive). A month refers to a calendar month, not a rolling thirty-day period.

| Metric | Grain | Definition / qualification |
|---|---|---|
| Active members | Calendar month | Joined at or before the month and first inactive month is later than the month. New members are included. |
| Opening members | Calendar month | Previous month's active count; unknown for January. |
| Churned members | Calendar month | First inactive month equals reporting month. The dataset treats churn as permanent. |
| Churn rate | Calendar month | Churned members / opening members; null in January, when opening base is not observed. |
| Cohort retention | Join cohort × tenure | Count still active / original cohort size. Month 1 is the join month. Future unobserved months are absent. |
| Product net revenue | Order | Units × unit price less simulated discounts; excludes membership fees. No refunds are modelled. |
| Gross contribution | Member-month | Membership fee + product revenue − product cost. Excludes fulfilment, refunds, overhead, payment fees, VAT and other costs. |
| CAC | Member | Simulated acquisition cost recorded once, at join. |
| Observed value | Member | Contribution collected in the first 3 or 6 calendar months, including zero after churn. Only cohorts with complete windows are eligible. Not forecast lifetime value. |
| Contribution after CAC | Member | First 3 months' gross contribution less CAC once; averaged by acquisition channel. |
| Repeat purchasing | Channel | Share of three-month-eligible members with two or more orders in that window, including members with no orders in the denominator. |
| Launch buyers | Product | Unique customers purchasing within [launch day, launch day + 30). Only mature launches are included. |
| Launch reach | Product | Launch buyers per 100 active members in launch calendar month. All generated launches have 30-day windows contained in their launch calendar month. |
| First-time shopper | Product | A member whose first observed order across the business includes the product within its launch window. Earliest order day then order ID breaks ties. Not acquisition attribution. |
| Early shopping | Channel × behaviour | Order in join calendar month versus no order, among members with full 3-month follow-up. |
| Pooled month-six retention | Across mature cohorts | Sum of members retained in their sixth calendar month divided by sum of eligible initial cohort sizes. |

## Recommended next steps with real data

1. Finance: reconcile charges, refunds, VAT, and fulfilment costs; agree a net contribution definition.
2. Growth: compare acquisition economics by cohort and promo exposure; use holdout or geographical tests to measure incrementality.
3. Product and Supply Chain: link stock availability, discounting, campaign exposure and launch plans; account for category and seasonality.
4. Retention: test onboarding with randomly assigned eligible members; measure intent-to-treat retention and contribution.
5. Data engineering: replace synthetic seeds with governed source tables and implement incremental models and monitoring, including late-arriving events and reactivations.
