select v.member_id
from {{ ref('member_value') }} v
cross join {{ ref('raw_config') }} cfg
where (v.join_month + 3 > cfg.observation_months and v.contribution_3m is not null)
   or (v.join_month + 3 <= cfg.observation_months and v.contribution_3m is null)
   or (v.join_month + 6 > cfg.observation_months and v.contribution_6m is not null)
   or (v.join_month + 6 <= cfg.observation_months and v.contribution_6m is null)
