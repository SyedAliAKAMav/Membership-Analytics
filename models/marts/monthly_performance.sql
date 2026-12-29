with active as (
    select month_index, count(*) as active_members,
           sum(case when tenure_month = 0 then 1 else 0 end) as new_members,
           sum(membership_revenue) as membership_revenue,
           sum(product_revenue) as product_revenue,
           sum(gross_contribution) as gross_contribution,
           sum(orders) as orders
    from {{ ref('fct_member_month') }} group by month_index
), churn as (
    select inactive_month as month_index, count(*) as churned_members
    from {{ ref('stg_members') }} group by inactive_month
)
select c.month_index, c.month_start, a.active_members, a.new_members,
       coalesce(churn.churned_members, 0) as churned_members,
       prev.active_members as opening_members,
       round(100.0 * coalesce(churn.churned_members, 0) / nullif(prev.active_members, 0), 2) as churn_pct,
       a.orders, round(a.membership_revenue, 2) as membership_revenue,
       round(a.product_revenue, 2) as product_revenue,
       round(a.gross_contribution, 2) as gross_contribution
from {{ ref('raw_months') }} c
join active a on a.month_index = c.month_index
left join active prev on prev.month_index = c.month_index - 1
left join churn on churn.month_index = c.month_index
