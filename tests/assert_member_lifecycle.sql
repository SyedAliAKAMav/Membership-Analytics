-- Membership is active from join_month until inactive_month (exclusive).
select m.member_id
from {{ ref('stg_members') }} m
cross join {{ ref('raw_config') }} cfg
where m.join_month is null or m.inactive_month is null
    or m.join_month < 0 or m.join_month >= cfg.observation_months
    or m.inactive_month <= m.join_month
    or m.inactive_month > cfg.observation_months
