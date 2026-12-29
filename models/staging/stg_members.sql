select member_id, join_month, inactive_month, channel,
       acquisition_cost, monthly_fee
from {{ ref('raw_members') }}
