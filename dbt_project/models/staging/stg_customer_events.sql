{{ config(materialized='table') }}

select
    event_id,
    user_id,
    event_type,
    event_timestamp,
    session_id,
    device,
    country,
    product_id,
    revenue,
    subscription_type
from raw.customer_events