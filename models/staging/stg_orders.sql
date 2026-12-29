select order_id, member_id, product_id, order_month, order_day,
       units, net_revenue, product_cost,
       net_revenue - product_cost as product_margin
from {{ ref('raw_orders') }}
