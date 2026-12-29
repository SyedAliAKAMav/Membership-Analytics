-- Compare channels on the same mature first-three-calendar-month horizon.
select channel, count(*) as mature_members,
       round(avg(acquisition_cost), 2) as avg_cac,
       round(avg(contribution_3m), 2) as avg_contribution_3m,
       round(avg(contribution_3m - acquisition_cost), 2) as avg_contribution_after_cac_3m,
       round(100.0 * avg(retained_month_3), 2) as retention_month_3_pct,
       round(100.0 * avg(case when orders_3m >= 2 then 1.0 else 0.0 end), 2) as repeat_purchase_3m_pct,
       count(contribution_6m) as mature_6m_members,
       round(avg(contribution_6m), 2) as avg_observed_value_6m
from {{ ref('member_value') }}
where contribution_3m is not null
group by channel
