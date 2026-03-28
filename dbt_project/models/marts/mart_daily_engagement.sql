{{ config(materialized='table') }}

select
    date(event_timestamp) as event_date,
    country,
    device,
    subscription_type,
    count(*) as total_events,
    count(distinct user_id) as active_users,
    sum(revenue) as total_revenue
from {{ ref('stg_customer_events') }}
group by 1, 2, 3, 4