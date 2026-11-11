with recursive category_tree as (
    select
        category_id,
        category_name,
        parent_category_id,
        category_name as root_category_name
    from {{ ref('stg_shop__product_categories') }}
    where parent_category_id is null

    union all

    select
        child.category_id,
        child.category_name,
        child.parent_category_id,
        parent.root_category_name
    from {{ ref('stg_shop__product_categories') }} child
    inner join category_tree parent
        on child.parent_category_id = parent.category_id
)

select
    ct.category_id,
    ct.category_name,
    ct.root_category_name,
    parent_ct.category_name as parent_category_name
from category_tree ct
left join {{ ref('stg_shop__product_categories') }} parent_ct
    on ct.parent_category_id = parent_ct.category_id