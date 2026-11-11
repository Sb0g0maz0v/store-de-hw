# Аналитический слой интернет-магазина

Проект построен по схеме «звезда» (Star Schema) в хранилище Greenplum с использованием dbt.


## Запуск

```bash
docker compose up -d
docker compose run --rm dbt build
```

### ER-диаграмма

```mermaid
erDiagram
    dim_customers ||--o{ fct_orders : "customer_id"
    dim_products ||--o{ fct_order_items : "product_id"
    dim_dates ||--o{ fct_orders : "order_date"
    dim_dates ||--o{ fct_order_items : "order_date"
    fct_orders ||--|{ fct_order_items : "order_id"
```
### Граф зависимостей

![Lineage graph](docs/lineage.png)

### Витрины

| Витрина | Зернистость | Бизнес-вопрос |
|---|---|---|
| `fct_orders` | Один заказ | Выручка, средний чек|
| `fct_order_items` | Одна позиция в заказе | Выручка по товарам, категориям и брендам |
| `dim_customers` | Один клиент | Доля покупателей по каналам привлечения и городам |
| `dim_products` | Один товар | Иерархия категорий, топ брендов |
| `dim_dates` | Один день | Выручка по месяцам, кварталам и дням недели |


## Найденные проблемы в данных

Тест `assert_no_overcharge` нашёл заказ 113 с двойным списанием - две успешные оплаты по 200 рублей при сумме заказа 200 рублей. `paid_amount = 400`, `order_amount = 200`. 

## Дополнительное задание

Использован пакет `dbt_utils` для генерации календаря через функцию `date_spine`. Даты начиная со: `start_date = '2026-03-01'`, и заканчивая  `end_date = '2026-07-12'` - покрывают все даты заказов.