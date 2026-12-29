-- Observed value, not predicted lifetime value. Comparable first 6 calendar months.
with activity as (
    select member_id, sum(orders) as lifetime_orders,
           sum(gross_contribution) as observed_contribution,
           sum(case when tenure_month < 6 then gross_contribution else 0 end) as contribution_6m,
           sum(case when tenure_month < 3 then gross_contribution else 0 end) as contribution_3m,
           sum(case when tenure_month < 3 then orders else 0 end) as orders_3m
    from {{ ref('fct_member_month') }} group by member_id
)
select m.member_id, m.channel, m.join_month, m.acquisition_cost,
       a.lifetime_orders, round(a.observed_contribution, 2) as observed_contribution,
       case when m.join_month + 6 <= cfg.observation_months then round(a.contribution_6m, 2) end as contribution_6m,
       case when m.join_month + 3 <= cfg.observation_months then round(a.contribution_3m, 2) end as contribution_3m,
       case when m.join_month + 3 <= cfg.observation_months then a.orders_3m end as orders_3m,
       case when m.join_month + 3 <= cfg.observation_months
            then case when m.inactive_month > m.join_month + 2 then 1 else 0 end end as retained_month_3
from {{ ref('stg_members') }} m
join activity a on a.member_id = m.member_id
cross join {{ ref('raw_config') }} cfg
