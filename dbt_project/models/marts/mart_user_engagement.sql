select
    user_id,
    country,
    device,
    subscription_type,
    count(*) as total_events,
    count(distinct cast(event_timestamp as date)) as active_days,
    sum(case when event_type = 'purchase' then revenue else 0 end) as total_revenue,
    sum(case when event_type = 'purchase' then 1 else 0 end) as total_purchases
from {{ ref('stg_customer_events') }}
group by 1, 2, 3, 4