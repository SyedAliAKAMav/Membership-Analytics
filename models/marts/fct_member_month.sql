-- One row per active member per calendar month, including zero-order months.
with order_monthly as (
    select member_id, order_month, count(*) as orders,
           sum(net_revenue) as product_revenue, sum(product_margin) as product_margin
    from {{ ref('stg_orders') }}
    group by member_id, order_month
)
select m.member_id, c.month_index, c.month_start, m.join_month,
       c.month_index - m.join_month as tenure_month, m.channel,
       m.monthly_fee as membership_revenue,
       coalesce(o.orders, 0) as orders,
       coalesce(o.product_revenue, 0) as product_revenue,
       coalesce(o.product_margin, 0) as product_margin,
       m.monthly_fee + coalesce(o.product_margin, 0) as gross_contribution
from {{ ref('stg_members') }} m
join {{ ref('raw_months') }} c
  on c.month_index >= m.join_month and c.month_index < m.inactive_month
left join order_monthly o on o.member_id = m.member_id and o.order_month = c.month_index
