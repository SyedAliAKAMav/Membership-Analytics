select month_index
from {{ ref('monthly_performance') }}
where active_members <> coalesce(opening_members, 0) + new_members - churned_members
