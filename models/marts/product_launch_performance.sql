-- Only products with a full 30-day observation window are included.
-- First-time shopper attribution uses earliest order_day and order_id as tie breaker.
with ranked as (
    select *, row_number() over (partition by member_id order by order_day, order_id) as member_order_number
    from {{ ref('stg_orders') }}
), eligible as (
    select month_index, count(*) as active_members
    from {{ ref('fct_member_month') }} group by month_index
)
select p.product_id, p.product_name, p.category, p.launch_month,
       e.active_members as active_members_launch_month,
       round(100.0 * count(distinct o.member_id) / nullif(e.active_members, 0), 2) as buyers_per_100_active,
       count(o.order_id) as launch_orders_30d,
       count(distinct o.member_id) as buyers_30d,
       count(distinct case when o.member_order_number = 1 then o.member_id end) as first_time_buyers_30d,
       coalesce(sum(o.units), 0) as units_30d,
       round(coalesce(sum(o.net_revenue), 0), 2) as revenue_30d,
       round(coalesce(sum(o.product_margin), 0), 2) as margin_30d
from {{ ref('stg_products') }} p
cross join {{ ref('raw_config') }} cfg
join eligible e on e.month_index = p.launch_month
left join ranked o on o.product_id = p.product_id and o.order_day >= p.launch_day
                   and o.order_day < p.launch_day + 30
where p.launch_day + 30 <= cfg.cutoff_day
group by p.product_id, p.product_name, p.category, p.launch_month, e.active_members
