select join_month, tenure_month
from {{ ref('cohort_retention') }}
where retained_members > cohort_size or retained_members < 0
    or (tenure_month = 0 and retained_members <> cohort_size)
