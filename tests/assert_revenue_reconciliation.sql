select a.actual_revenue, b.model_revenue
from (select sum(net_revenue) as actual_revenue from {{ ref('stg_orders') }}) a
cross join (select sum(product_revenue) as model_revenue from {{ ref('fct_member_month') }}) b
where abs(a.actual_revenue - b.model_revenue) > .01
