select member_id, month_index
from {{ ref('fct_member_month') }}
group by member_id, month_index
having count(*) <> 1
