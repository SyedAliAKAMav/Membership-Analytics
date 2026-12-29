"""Build a self-contained HTML dashboard and a GitHub-readable decision brief."""
from pathlib import Path
from html import escape
import duckdb

ROOT = Path(__file__).resolve().parents[1]


def table(rows, fields):
    return "| " + " | ".join(fields) + " |\n|" + "|".join(["---"]*len(fields)) + "|\n" + "\n".join(
        "| " + " | ".join(str(r[f]) if r[f] is not None else "—" for f in fields) + " |" for r in rows
    )


def html_table(rows, fields, labels=None):
    headers = "".join(f"<th>{escape(x)}</th>" for x in (labels or fields))
    body = "".join("<tr>"+"".join("<td>"+escape(str(r[f]) if r[f] is not None else "—")+"</td>" for f in fields)+"</tr>" for r in rows)
    return f"<div class='scroll'><table><thead><tr>{headers}</tr></thead><tbody>{body}</tbody></table></div>"


def main():
    con = duckdb.connect(str(ROOT / "membership.duckdb"), read_only=True)
    def query(sql):
        cur = con.execute(sql)
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

    monthly = query("select * from monthly_performance order by month_index")
    channels = query("select * from acquisition_performance order by avg_contribution_after_cac_3m desc")
    launches = query("select * from product_launch_performance order by revenue_30d desc")
    early = query("select * from early_shopping_retention order by channel, early_behaviour")
    cohort = query("select * from cohort_retention order by join_month, tenure_month")
    members = query("select count(*) as n from stg_members")[0]["n"]
    orders = query("select count(*) as n from stg_orders")[0]["n"]
    best, worst = channels[0], channels[-1]
    peak = launches[0]
    top_rate = max(launches, key=lambda x: x["buyers_per_100_active"])
    newest = monthly[-1]
    total_rev = sum(float(m["membership_revenue"])+float(m["product_revenue"]) for m in monthly)
    six = [r for r in cohort if r["tenure_month"] == 5]
    six_ret = 100 * sum(r["retained_members"] for r in six)/sum(r["cohort_size"] for r in six)
    ch_fields = ["channel","mature_members","avg_cac","avg_contribution_3m","avg_contribution_after_cac_3m","retention_month_3_pct","repeat_purchase_3m_pct","mature_6m_members","avg_observed_value_6m"]
    launch_fields = ["product_name","buyers_30d","active_members_launch_month","buyers_per_100_active","first_time_buyers_30d","revenue_30d","margin_30d"]
    early_fields = ["channel","early_behaviour","members","retention_month_3_pct"]
    monthly_fields = ["month_start","active_members","new_members","churned_members","churn_pct","membership_revenue","product_revenue","gross_contribution"]
    recs = [
        f"**Acquisition — test a budget reallocation.** {best['channel']} delivered £{best['avg_contribution_after_cac_3m']:.2f} gross contribution after CAC per mature member over three months, versus £{worst['avg_contribution_after_cac_3m']:.2f} for {worst['channel']}. Run a controlled marginal-spend test; review incremental acquisition cost, three-month retention and contribution before scaling.",
        f"**Retention — improve activation.** December opening-base churn was {newest['churn_pct']:.2f}%; pooled month-six retention among mature cohorts was {six_ret:.1f}%. Early shopping correlates with retention within simulated channels. Trial a first-month onboarding journey; randomise eligible new members and review intent-to-treat retention and contribution.",
        f"**Product — compare launches on reach and margin, not sales alone.** {peak['product_name']} led first-30-day sales (£{peak['revenue_30d']:,.2f}), while {top_rate['product_name']} had the highest buyers per 100 active members ({top_rate['buyers_per_100_active']:.2f}). Align stock planning with both unit margins and reach; review availability, returns and campaign exposure before attributing differences to product appeal."
    ]
    caveat = "This is a fictional business. The generator deliberately varies acquisition costs, churn propensity and purchasing engagement. The patterns illustrate analytical methods, not empirical findings about Beauty Pie. Gross contribution excludes fulfilment, returns, overhead, payment fees and VAT; it is not profit. Observed six-month contribution is not predicted lifetime value. Product first-time buyer counts attribute the first order, not the cause of membership acquisition."
    md = f"""# Commercial review | FY2025

**Decision brief • Synthetic subscription beauty business • GBP**

## Executive summary

- {members:,} members joined; {newest['active_members']:,} were active in December.
- {orders:,} fulfilled orders; £{total_rev:,.2f} combined membership and product revenue.
- {six_ret:.1f}% of mature cohort members remained active in their sixth calendar month.

## Decisions worth testing

"""+"\n\n".join(recs)+"\n\n## Acquisition economics\n\n"+table(channels,ch_fields)+"\n\n## Launch performance\n\n"+table(launches,launch_fields)+"\n\n## Early shopping and retention\n\n"+table(early,early_fields)+"\n\n## Monthly performance\n\n"+table(monthly,monthly_fields)+"\n\n## Limitations\n\n"+caveat+"\n"
    report = ROOT / "report"
    report.mkdir(exist_ok=True)
    (report / "commercial_review.md").write_text(md, encoding="utf-8")
    cells = {(r["join_month"],r["tenure_month"]):r["retention_pct"] for r in cohort}
    cohort_rows = []
    for month in range(12):
        row = f"<tr><th>{monthly[month]['month_start'].strftime('%b')}</th>"
        for tenure in range(12):
            val = cells.get((month,tenure))
            row += "<td class='empty'>—</td>" if val is None else f"<td style='background:rgba(36,110,92,{val/100*.70:.2f})'>{val:.0f}%</td>"
        cohort_rows.append(row+"</tr>")
    heatmap = "<div class='scroll'><table class='heat'><thead><tr><th>Joined</th>"+"".join(f"<th>M{i+1}</th>" for i in range(12))+"</tr></thead><tbody>"+"".join(cohort_rows)+"</tbody></table></div>"
    bars = "".join(f"<div class='bar-row'><span>{m['month_start'].strftime('%b')}</span><div class='track'><div style='width:{m['active_members']/newest['active_members']*100:.2f}%'></div></div><strong>{m['active_members']}</strong></div>" for m in monthly)
    rec_html = "".join("<li>"+escape(r.replace("**",""))+"</li>" for r in recs)
    html = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Membership analytics | Commercial review</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f4f3ef;color:#20332e;font:15px/1.55 system-ui,sans-serif}}main{{max-width:1240px;margin:auto;padding:36px 22px}}h1{{font-size:clamp(28px,4vw,44px);margin:0;letter-spacing:-.04em}}h2{{font-size:21px;margin:0 0 16px}}p{{margin:8px 0 14px}}.context{{color:#65756c}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:22px 0}}.metric,section{{background:#fff;border:1px solid #e1e6df;border-radius:10px;padding:20px;margin-bottom:14px}}.metric strong{{display:block;font-size:30px;letter-spacing:-.04em}}.metric span{{color:#65756c}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:13px;white-space:nowrap}}th,td{{padding:10px;text-align:right;border-bottom:1px solid #edf0eb}}th:first-child,td:first-child{{text-align:left}}th{{font-weight:600;color:#53645a}}.heat td{{font-weight:600;text-align:center;border:3px solid white;border-radius:5px}}.heat .empty{{background:#f2f4f0;color:#8a978d}}.bar-row{{display:grid;grid-template-columns:36px 1fr 42px;align-items:center;gap:12px;margin:8px 0}}.track{{background:#eaf0ec;border-radius:5px;height:15px}}.track div{{background:#367962;border-radius:5px;height:15px}}.bar-row strong{{text-align:right}}li{{margin:10px 0}}.note{{color:#576a60;font-size:13px}}@media(min-width:850px){{.two{{display:grid;grid-template-columns:1fr 1.6fr;gap:14px}}}}
</style><main><header><p class="context">Commercial finance & insights · FY2025 · Synthetic data</p><h1>Membership performance review</h1><p>Understand how members join, shop and stay — and what to test next.</p></header>
<div class="grid"><div class="metric"><span>New members</span><strong>{members:,}</strong></div><div class="metric"><span>December active members</span><strong>{newest['active_members']:,}</strong></div><div class="metric"><span>Combined revenue</span><strong>£{total_rev:,.0f}</strong></div><div class="metric"><span>Month-six cohort retention</span><strong>{six_ret:.1f}%</strong></div></div>
<section><h2>Recommended decisions</h2><ol>{rec_html}</ol></section>
<div class="two"><section><h2>Active membership</h2>{bars}</section><section><h2>Join cohort retention</h2><p class="note">Share of initial members still active, by tenure. Future months omitted.</p>{heatmap}</section></div>
<section><h2>Acquisition economics</h2><p class="note">Three-month eligible cohorts; values per member in GBP. Six-month value uses mature cohorts only.</p>{html_table(channels,ch_fields,["Channel","Members","CAC (£)","3m contribution (£)","3m after CAC (£)","M3 retention %","Repeat purchase %","6m members","6m value (£)"])}</section>
<section><h2>Launch performance</h2><p class="note">First 30 days, within each product's launch month in this simulation. Reach is normalised by active members in that month.</p>{html_table(launches,launch_fields,["Product","Buyers","Active base","Buyers / 100","First-time shoppers","Sales (£)","Margin (£)"])}</section>
<section><h2>Early shopping and retention</h2><p class="note">Observational; not a causal estimate.</p>{html_table(early,early_fields,["Channel","Join-month behaviour","Members","M3 retention %"])}</section>
<section><h2>Monthly metrics</h2>{html_table(monthly,monthly_fields,["Month","Active","Joined","Churned","Churn %","Fees (£)","Product sales (£)","Contribution (£)"])}</section>
<p class="note">{escape(caveat)}</p></main></html>"""
    (report / "dashboard.html").write_text(html, encoding="utf-8")
    print(f"Generated {report / 'commercial_review.md'} and dashboard.html")
    con.close()


if __name__ == "__main__":
    main()
