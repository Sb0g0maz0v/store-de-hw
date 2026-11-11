{{
    config(
        materialized='table',
        distributed_by='product_id',
        orientation='column'
    )
}}

select
    p.product_id,
    p.product_name,
    p.brand,
    ct.category_name,
    ct.parent_category_name,
    ct.root_category_name
from {{ ref('stg_shop__products') }} p
left join {{ ref('int_shop__category_tree') }} ct
    on p.category = ct.category_name