{{
    config(
        materialized='table',
        distributed_replicated=true,
        orientation='column'
    )
}}

select
    c.customer_id,
    c.registered_at,
    c.registration_date,
    c.city,
    c.acquisition_channel,
    co.first_confirmed_order_id,
    co.first_confirmed_at,
    co.confirmed_orders_count,
    co.confirmed_revenue,
    coalesce(co.is_buyer, false) as is_buyer
from {{ ref('stg_shop__customers') }} c
left join {{ ref('int_customer_orders') }} co
    on c.customer_id = co.customer_id