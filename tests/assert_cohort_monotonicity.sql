-- With permanent churn and no reactivations, retention cannot increase.
with history as (
    select join_month, tenure_month, retained_members,
           lag(retained_members) over (
               partition by join_month order by tenure_month
           ) as previous_retained
    from {{ ref('cohort_retention') }}
)
select join_month, tenure_month, retained_members, previous_retained
from history
where retained_members > previous_retained
