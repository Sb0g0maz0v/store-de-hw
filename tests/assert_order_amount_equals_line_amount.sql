select
    o.order_id,
    o.order_amount as order_amount_in_fct,
    sum(oi.line_amount) as sum_line_amount
from {{ ref('fct_orders') }} o
left join {{ ref('fct_order_items') }} oi
    on o.order_id = oi.order_id
group by o.order_id, o.order_amount
having abs(o.order_amount - coalesce(sum(oi.line_amount), 0)) > 0.0