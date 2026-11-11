with vitrina as (
    select sum(order_amount) as total_revenue
    from {{ ref('fct_orders') }}
    where is_confirmed = true
),
source_data as (
    select sum(o.total_amount) as total_revenue
    from {{ source('shop', 'orders') }} o
    where o.status = 'paid'
    and o.status != 'test'
    and exists (
        select 1
        from {{ source('shop', 'payments') }} p
        where p.order_id = o.order_id
        and p.payment_status = 'success'
        and p.amount > 0
    )
)
select
    v.total_revenue as vitrina_revenue,
    s.total_revenue as source_revenue,
    abs(v.total_revenue - s.total_revenue) as difference
from vitrina v
cross join source_data s
where abs(v.total_revenue - s.total_revenue) > 0.01