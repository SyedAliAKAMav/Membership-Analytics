select o.order_id
from {{ ref('stg_orders') }} o
left join {{ ref('stg_members') }} m on o.member_id = m.member_id
left join {{ ref('stg_products') }} p on o.product_id = p.product_id
where m.member_id is null or p.product_id is null or o.order_month < m.join_month
    or o.order_month >= m.inactive_month or o.order_day < p.launch_day
    or o.units <= 0 or o.net_revenue < 0 or o.product_cost < 0
