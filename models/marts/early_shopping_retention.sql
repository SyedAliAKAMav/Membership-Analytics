-- Association only: first-month shopping vs later retention; not a causal effect.
-- Fixed eligibility window and the same channel strata for comparison.
with early as (
    select member_id, orders
    from {{ ref('fct_member_month') }} where tenure_month = 0
)
select v.channel,
       case when e.orders > 0 then 'Shopped in join month' else 'No join-month orders' end as early_behaviour,
       count(*) as members,
       round(100.0 * avg(v.retained_month_3), 2) as retention_month_3_pct
from {{ ref('member_value') }} v
join early e on e.member_id = v.member_id
where v.retained_month_3 is not null
group by v.channel, case when e.orders > 0 then 'Shopped in join month' else 'No join-month orders' end
