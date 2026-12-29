select product_id
from {{ ref('product_launch_performance') }}
where first_time_buyers_30d > buyers_30d or buyers_30d > launch_orders_30d
    or buyers_30d > active_members_launch_month
