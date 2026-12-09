# Source and cleaned columns

Source fields enter as strings. The tables below show the original name, cleaned storage, raw missing count and definition. Clean dates are stored as ISO text in SQLite.

## customers

Declared key is `customer_id`.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `customer_id` | `customer_id` · string | 0 | Order-specific customer identifier |
| `customer_unique_id` | `customer_unique_id` · string | 0 | Stable anonymized buyer identifier |
| `customer_zip_code_prefix` | `customer_zip_code_prefix` · string | 0 | Postal code prefix, stored as text (customer) |
| `customer_city` | `customer_city` · string | 0 | City label (customer) |
| `customer_state` | `customer_state` · string | 0 | Two-letter state code (customer) |

## geolocation

Repeated identifiers or coordinates are possible in this table.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `geolocation_zip_code_prefix` | `geolocation_zip_code_prefix` · string | 0 | Postal code prefix, stored as text (geolocation) |
| `geolocation_lat` | `geolocation_lat` · Float64 | 0 | Latitude in degrees |
| `geolocation_lng` | `geolocation_lng` · Float64 | 0 | Longitude in degrees |
| `geolocation_city` | `geolocation_city` · string | 0 | City label (geolocation) |
| `geolocation_state` | `geolocation_state` · string | 0 | Two-letter state code (geolocation) |

## items

Declared key is `order_id`, `order_item_id`.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `order_id` | `order_id` · string | 0 | Order identifier → orders.order_id |
| `order_item_id` | `order_item_id` · Int64 | 0 | Sequence of the item within the order |
| `product_id` | `product_id` · string | 0 | Product identifier → products.product_id |
| `seller_id` | `seller_id` · string | 0 | Seller identifier → sellers.seller_id |
| `shipping_limit_date` | `shipping_limit_date` · datetime64[ns] | 0 | Shipping limit date |
| `price` | `price_cents` · int64 | 0 | Merchandise price in BRL |
| `freight_value` | `freight_cents` · int64 | 0 | Item freight in BRL |

## payments

Declared key is `order_id`, `payment_sequential`.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `order_id` | `order_id` · string | 0 | Order identifier → orders.order_id |
| `payment_sequential` | `payment_sequential` · Int64 | 0 | Sequence of the tender record within the order |
| `payment_type` | `payment_type` · string | 0 | Recorded tender type |
| `payment_installments` | `payment_installments` · Int64 | 0 | Recorded installment count |
| `payment_value` | `payment_cents` · int64 | 0 | Tender value in BRL |

## reviews

Repeated identifiers or coordinates are possible in this table.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `review_id` | `review_id` · string | 0 | Review identifier, which can repeat |
| `order_id` | `order_id` · string | 0 | Order identifier → orders.order_id |
| `review_score` | `review_score` · Int64 | 0 | Recorded review score |
| `review_comment_title` | `review_comment_title` · string | 87,656 | Review comment title |
| `review_comment_message` | `review_comment_message` · string | 58,247 | Review comment message |
| `review_creation_date` | `review_creation_date` · datetime64[ns] | 0 | Review creation date |
| `review_answer_timestamp` | `review_answer_timestamp` · datetime64[ns] | 0 | Review answer timestamp |

## orders

Declared key is `order_id`.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `order_id` | `order_id` · string | 0 | Order identifier |
| `customer_id` | `customer_id` · string | 0 | Order-specific customer identifier → customers.customer_id |
| `order_status` | `order_status` · string | 0 | Order lifecycle state |
| `order_purchase_timestamp` | `order_purchase_timestamp` · datetime64[ns] | 0 | Order purchase timestamp |
| `order_approved_at` | `order_approved_at` · datetime64[ns] | 160 | Order approved at |
| `order_delivered_carrier_date` | `order_delivered_carrier_date` · datetime64[ns] | 1,783 | Order delivered carrier date |
| `order_delivered_customer_date` | `order_delivered_customer_date` · datetime64[ns] | 2,965 | Order delivered customer date |
| `order_estimated_delivery_date` | `order_estimated_delivery_date` · datetime64[ns] | 0 | Order estimated delivery date |

## products

Declared key is `product_id`.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `product_id` | `product_id` · string | 0 | Product identifier |
| `product_category_name` | `product_category_name` · string | 610 | Portuguese category token |
| `product_name_lenght` | `product_name_lenght` · Int64 | 610 | Product name character count (source spelling) |
| `product_description_lenght` | `product_description_lenght` · Int64 | 610 | Description character count (source spelling) |
| `product_photos_qty` | `product_photos_qty` · Int64 | 610 | Product photo count |
| `product_weight_g` | `product_weight_g` · Int64 | 2 | Grams (product weight) |
| `product_length_cm` | `product_length_cm` · Int64 | 2 | Centimeters (product length) |
| `product_height_cm` | `product_height_cm` · Int64 | 2 | Centimeters (product height) |
| `product_width_cm` | `product_width_cm` · Int64 | 2 | Centimeters (product width) |

## sellers

Declared key is `seller_id`.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `seller_id` | `seller_id` · string | 0 | Seller identifier |
| `seller_zip_code_prefix` | `seller_zip_code_prefix` · string | 0 | Postal code prefix, stored as text (seller) |
| `seller_city` | `seller_city` · string | 0 | City label (seller) |
| `seller_state` | `seller_state` · string | 0 | Two-letter state code (seller) |

## translation

Declared key is `product_category_name`.

| Raw column | Clean type or renamed field | Raw nulls | Meaning |
|---|---|---:|---|
| `product_category_name` | `product_category_name` · string | 0 | Portuguese category token |
| `product_category_name_english` | `product_category_name_english` · string | 0 | English category token |
