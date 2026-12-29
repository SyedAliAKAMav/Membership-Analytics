select product_id, product_name, category, launch_month, launch_day,
       unit_price, unit_cost
from {{ ref('raw_products') }}
