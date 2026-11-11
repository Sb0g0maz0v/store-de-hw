{{
    config(
        materialized='table',
        distributed_by='order_id',
        orientation='column'
    )
}}

select
    oi.order_item_id,
    oi.order_id,
    oi.product_id,
    fo.customer_id,
    fo.order_date,
    oi.quantity,
    oi.unit_price,
    oi.discount_amount,
    oi.line_amount,
    fo.is_confirmed
from {{ ref('stg_shop__order_items') }} oi
inner join {{ ref('fct_orders') }} fo
    on oi.order_id = fo.order_id