-- A full observation grid, including zero retained members and excluding future months.
with cohort as (
    select join_month, count(*) as cohort_size
    from {{ ref('stg_members') }} group by join_month
), retained as (
    select join_month, tenure_month, count(*) as retained_members
    from {{ ref('fct_member_month') }} group by join_month, tenure_month
)
select cohort.join_month, c.month_index - cohort.join_month as tenure_month,
       cohort.cohort_size, coalesce(r.retained_members, 0) as retained_members,
       round(100.0 * coalesce(r.retained_members, 0) / cohort.cohort_size, 2) as retention_pct
from cohort
join {{ ref('raw_months') }} c on c.month_index >= cohort.join_month
left join retained r on r.join_month = cohort.join_month
    and r.tenure_month = c.month_index - cohort.join_month
