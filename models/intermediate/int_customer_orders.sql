with orders_with_payments as (
    select
        o.order_id,
        o.customer_id,
        o.ordered_at,
        o.order_amount,
        o.order_status,
        count(p.payment_id) filter (where p.payment_status = 'success' and p.amount > 0) as successful_payments_count
    from {{ ref('stg_shop__orders') }} o
    left join {{ ref('stg_shop__payments') }} p
        on o.order_id = p.order_id
    where o.order_status != 'test'
    group by o.order_id, o.customer_id, o.ordered_at, o.order_amount, o.order_status
),
confirmed as (
    select
        *,
        (order_status = 'paid' and successful_payments_count > 0) as is_confirmed
    from orders_with_payments
)

select
    customer_id,
    min(order_id) filter (where is_confirmed) as first_confirmed_order_id,
    min(ordered_at) filter (where is_confirmed) as first_confirmed_at,
    coalesce(count(*) filter (where is_confirmed), 0) as confirmed_orders_count,
    coalesce(sum(order_amount) filter (where is_confirmed), 0) as confirmed_revenue,
    coalesce(count(*) filter (where is_confirmed), 0) > 0 as is_buyer
from confirmed
group by customer_id