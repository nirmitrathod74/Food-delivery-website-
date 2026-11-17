# BiteMint — Database Schema & Data Dictionary

All primary keys use UUID4 (`uuid.uuid4`) to prevent ID enumeration attacks across multi-tenant restaurant and customer records.

---

## 1. Domain: Accounts & Locations (`apps/accounts/`)

### 1.1 `accounts_user`
| Column Name | Type | Constraints | Description |
|-------------|------|-------------|-------------|
| `id` | UUID | PK, default=uuid4 | Unique user ID |
| `email` | VARCHAR(255) | UNIQUE, NOT NULL, INDEX | Primary login identifier |
| `phone` | VARCHAR(15) | INDEX | Contact phone (+91 formatted) |
| `first_name` | VARCHAR(150) | NOT NULL | User first name |
| `last_name` | VARCHAR(150) | NOT NULL | User last name |
| `password` | VARCHAR(255) | NOT NULL | PBKDF2 hashed password |
| `is_active` | BOOLEAN | DEFAULT TRUE | Account active status |
| `is_staff` | BOOLEAN | DEFAULT FALSE | Django admin flag |
| `is_superuser` | BOOLEAN | DEFAULT FALSE | Superuser flag |
| `is_email_verified`| BOOLEAN | DEFAULT FALSE | Verified email status |
| `created_at` | TIMESTAMPTZ | AUTO_NOW_ADD | Timestamp of creation |
| `updated_at` | TIMESTAMPTZ | AUTO_NOW | Timestamp of last modification |

### 1.2 `accounts_userrole`
| Column Name | Type | Constraints | Description |
|-------------|------|-------------|-------------|
| `id` | UUID | PK, default=uuid4 | Role mapping ID |
| `user_id` | UUID | FK -> accounts_user.id, CASCADE | User reference |
| `role` | VARCHAR(30) | NOT NULL | `CUSTOMER`, `RESTAURANT_OWNER`, `DELIVERY_PARTNER`, `ADMIN` |
| `created_at` | TIMESTAMPTZ | AUTO_NOW_ADD | Assigned timestamp |
*Unique Together Constraint*: `(user_id, role)`

### 1.3 `accounts_address`
| Column Name | Type | Constraints | Description |
|-------------|------|-------------|-------------|
| `id` | UUID | PK, default=uuid4 | Address record ID |
| `user_id` | UUID | FK -> accounts_user.id, CASCADE | Customer reference |
| `label` | VARCHAR(30) | DEFAULT 'Home' | `Home`, `Work`, `Other` |
| `receiver_name` | VARCHAR(150) | NOT NULL | Contact name at destination |
| `receiver_phone`| VARCHAR(15) | NOT NULL | Indian mobile (+91) |
| `address_line` | TEXT | NOT NULL | Flat, building, street, area |
| `landmark` | VARCHAR(255) | NULLABLE | Nearby landmark |
| `city` | VARCHAR(100) | NOT NULL | City (e.g., Ahmedabad, Mumbai) |
| `state` | VARCHAR(100) | NOT NULL | Indian State/UT |
| `postal_code` | VARCHAR(6) | NOT NULL, INDEX | 6-digit Indian PIN code |
| `latitude` | DECIMAL(9,6) | NULLABLE | Geocoded latitude |
| `longitude` | DECIMAL(9,6) | NULLABLE | Geocoded longitude |
| `is_default` | BOOLEAN | DEFAULT FALSE | Default delivery address |
| `created_at` | TIMESTAMPTZ | AUTO_NOW_ADD | Creation timestamp |

### 1.4 `accounts_serviceablepincode`
| Column Name | Type | Constraints | Description |
|-------------|------|-------------|-------------|
| `id` | UUID | PK, default=uuid4 | Serviceable zone ID |
| `pincode` | VARCHAR(6) | UNIQUE, NOT NULL, INDEX | 6-digit Indian postal code |
| `city` | VARCHAR(100) | NOT NULL | City name |
| `state` | VARCHAR(100) | NOT NULL | State name |
| `is_serviceable` | BOOLEAN | DEFAULT TRUE, INDEX | Admin toggle for deliveries |
| `delivery_fee` | DECIMAL(8,2) | DEFAULT 35.00 | Zone-specific base delivery charge |
| `minimum_order_amount` | DECIMAL(8,2) | DEFAULT 149.00 | Zone minimum order value |
| `estimated_delivery_time`| INT | DEFAULT 30 | Delivery ETA in minutes |
| `created_at` | TIMESTAMPTZ | AUTO_NOW_ADD | Creation timestamp |

---

## 2. Domain: Restaurants & Menus (`apps/restaurants/` & `apps/menu/`)

### 2.1 `restaurants_restaurant`
| Column Name | Type | Constraints | Description |
|-------------|------|-------------|-------------|
| `id` | UUID | PK, default=uuid4 | Restaurant ID |
| `owner_id` | UUID | FK -> accounts_user.id, RESTRICT | Primary owner account |
| `name` | VARCHAR(200) | NOT NULL, INDEX | Restaurant trade name |
| `slug` | VARCHAR(255) | UNIQUE, NOT NULL, INDEX | SEO URL slug |
| `description` | TEXT | NULLABLE | Overview & specialties |
| `logo` | VARCHAR(255) | NULLABLE | Image URL/relative path |
| `cover_image` | VARCHAR(255) | NULLABLE | Header banner image |
| `phone` | VARCHAR(20) | NOT NULL | Business contact phone |
| `email` | VARCHAR(255) | NOT NULL | Business contact email |
| `address` | TEXT | NOT NULL | Physical location address |
| `city` | VARCHAR(100) | NOT NULL, INDEX | Operational city |
| `postal_code` | VARCHAR(6) | NOT NULL, INDEX | PIN code |
| `latitude` | DECIMAL(9,6) | NOT NULL | Map latitude coordinate |
| `longitude` | DECIMAL(9,6) | NOT NULL | Map longitude coordinate |
| `estimated_delivery_time`| INT | DEFAULT 35 | Average preparation + delivery time |
| `minimum_order_amount`| DECIMAL(8,2) | DEFAULT 100.00 | Minimum order threshold |
| `delivery_fee` | DECIMAL(8,2) | DEFAULT 30.00 | Base delivery charge |
| `approval_status` | VARCHAR(20) | DEFAULT 'PENDING' | `PENDING`, `APPROVED`, `REJECTED`, `SUSPENDED` |
| `is_open` | BOOLEAN | DEFAULT TRUE | Manual store open/closed flag |
| `is_accepting_orders`| BOOLEAN | DEFAULT TRUE | Live kitchen throttle flag |
| `rating` | DECIMAL(3,2) | DEFAULT 4.50 | Cached average customer rating |
| `created_at` | TIMESTAMPTZ | AUTO_NOW_ADD | Onboarding application date |

### 2.2 `restaurants_cuisine` & `restaurants_restaurantcuisine`
- `Cuisine`: `id`, `name`, `slug`, `image`
- `RestaurantCuisine`: Mapping between `restaurant_id` and `cuisine_id`.

### 2.3 `menu_menucategory`
| Column Name | Type | Constraints | Description |
|-------------|------|-------------|-------------|
| `id` | UUID | PK, default=uuid4 | Category ID |
| `restaurant_id` | UUID | FK -> restaurants_restaurant.id, CASCADE | Owning restaurant |
| `name` | VARCHAR(100) | NOT NULL | Category name (e.g. Starters, Biryani) |
| `description` | TEXT | NULLABLE | Description |
| `display_order` | INT | DEFAULT 0 | Menu sort order |
| `is_active` | BOOLEAN | DEFAULT TRUE | Active status |

### 2.4 `menu_fooditem`
| Column Name | Type | Constraints | Description |
|-------------|------|-------------|-------------|
| `id` | UUID | PK, default=uuid4 | Food item ID |
| `restaurant_id` | UUID | FK -> restaurants_restaurant.id, CASCADE | Owning restaurant |
| `category_id` | UUID | FK -> menu_menucategory.id, RESTRICT | Must belong to same restaurant |
| `name` | VARCHAR(200) | NOT NULL, INDEX | Dish name |
| `slug` | VARCHAR(255) | NOT NULL | Item slug |
| `description` | TEXT | NULLABLE | Dish description & ingredients |
| `image` | VARCHAR(255) | NULLABLE | Image file path |
| `price` | DECIMAL(8,2) | NOT NULL, CHECK (price >= 0) | Selling price in INR (₹) |
| `is_vegetarian` | BOOLEAN | DEFAULT TRUE | Veg indicator |
| `is_vegan` | BOOLEAN | DEFAULT FALSE | Vegan indicator |
| `is_available` | BOOLEAN | DEFAULT TRUE | In-stock toggle |
| `preparation_time` | INT | DEFAULT 20 | Kitchen prep time in minutes |
| `created_at` | TIMESTAMPTZ | AUTO_NOW_ADD | Creation date |

---

## 3. Domain: Cart (`apps/cart/`)

### 3.1 `cart_cart`
- `id`: UUID (PK)
- `customer_id`: FK -> `accounts_user.id`, CASCADE, UNIQUE (One active cart per user)
- `restaurant_id`: FK -> `restaurants_restaurant.id`, SET_NULL (Enforces single-restaurant rule)
- `created_at`, `updated_at`: TIMESTAMPTZ

### 3.2 `cart_cartitem`
- `id`: UUID (PK)
- `cart_id`: FK -> `cart_cart.id`, CASCADE
- `food_item_id`: FK -> `menu_fooditem.id`, CASCADE
- `quantity`: INT, CHECK (`quantity > 0`)
- `special_instructions`: VARCHAR(255), NULLABLE
*Unique Together*: `(cart_id, food_item_id)`

---

## 4. Domain: Orders & Delivery (`apps/orders/` & `apps/delivery/`)

### 4.1 `orders_order`
| Column Name | Type | Constraints | Description |
|-------------|------|-------------|-------------|
| `id` | UUID | PK, default=uuid4 | Order ID |
| `order_number` | VARCHAR(20) | UNIQUE, NOT NULL, INDEX | Human readable (e.g. `BM-20261113-ABCD`) |
| `customer_id` | UUID | FK -> accounts_user.id, RESTRICT | Customer |
| `restaurant_id` | UUID | FK -> restaurants_restaurant.id, RESTRICT | Restaurant |
| `delivery_address_id`| UUID | FK -> accounts_address.id, NULLABLE | User address reference |
| `address_snapshot` | JSONB | NOT NULL | Immutable address at purchase |
| `status` | VARCHAR(30) | DEFAULT 'PENDING_PAYMENT', INDEX | State machine status |
| `subtotal` | DECIMAL(10,2)| NOT NULL | Sum of item lines |
| `tax_amount` | DECIMAL(10,2)| NOT NULL | GST calculated on subtotal |
| `delivery_fee` | DECIMAL(10,2)| NOT NULL | Delivery fee charged |
| `platform_fee` | DECIMAL(10,2)| DEFAULT 5.00 | Platform fee |
| `discount_amount` | DECIMAL(10,2)| DEFAULT 0.00 | Discount deducted |
| `total_amount` | DECIMAL(10,2)| NOT NULL | Final amount payable |
| `coupon_id` | UUID | FK -> coupons_coupon.id, NULLABLE | Applied coupon |
| `payment_method` | VARCHAR(20) | NOT NULL | `COD`, `MOCK_ONLINE` |
| `payment_status` | VARCHAR(20) | DEFAULT 'PENDING' | `PENDING`, `PAID`, `FAILED`, `REFUNDED` |
| `special_instructions`| TEXT | NULLABLE | Cooking/delivery instructions |
| `cancellation_reason` | TEXT | NULLABLE | Reason if cancelled/rejected |
| `idempotency_key` | VARCHAR(100)| UNIQUE, NULLABLE | Prevents duplicate order placement |
| `placed_at` | TIMESTAMPTZ | AUTO_NOW_ADD, INDEX | Timestamp placed |

### 4.2 `orders_orderitem`
- `id`: UUID (PK)
- `order_id`: FK -> `orders_order.id`, CASCADE
- `food_item_id`: FK -> `menu_fooditem.id`, SET_NULL
- `item_name`: VARCHAR(200) (Snapshot)
- `item_image`: VARCHAR(255) (Snapshot)
- `quantity`: INT, NOT NULL
- `unit_price`: DECIMAL(8,2) (Snapshot at order time)
- `line_total`: DECIMAL(10,2)

### 4.3 `orders_orderstatushistory`
- `id`: UUID (PK)
- `order_id`: FK -> `orders_order.id`, CASCADE
- `from_status`: VARCHAR(30)
- `to_status`: VARCHAR(30)
- `changed_by_id`: FK -> `accounts_user.id`, NULLABLE
- `notes`: TEXT, NULLABLE
- `created_at`: TIMESTAMPTZ

### 4.4 `delivery_deliverypartnerprofile`
- `id`: UUID (PK)
- `user_id`: FK -> `accounts_user.id`, UNIQUE, CASCADE
- `vehicle_type`: VARCHAR(30) (`BICYCLE`, `SCOOTER`, `MOTORCYCLE`)
- `vehicle_number`: VARCHAR(20)
- `verification_status`: VARCHAR(20) DEFAULT `PENDING` (`PENDING`, `VERIFIED`, `REJECTED`)
- `is_available`: BOOLEAN DEFAULT FALSE (Online/Offline)
- `current_latitude`: DECIMAL(9,6) NULLABLE
- `current_longitude`: DECIMAL(9,6) NULLABLE
- `last_location_update`: TIMESTAMPTZ NULLABLE

### 4.5 `delivery_deliveryassignment`
- `id`: UUID (PK)
- `order_id`: FK -> `orders_order.id`, CASCADE
- `delivery_partner_id`: FK -> `delivery_deliverypartnerprofile.id`, CASCADE
- `status`: VARCHAR(20) DEFAULT `OFFERED` (`OFFERED`, `ACCEPTED`, `REJECTED`, `PICKED_UP`, `DELIVERED`, `CANCELLED`)
- `delivery_otp_hash`: VARCHAR(128) (Hashed 4-digit verification code)
- `offered_at`, `accepted_at`, `picked_up_at`, `delivered_at`: TIMESTAMPTZ NULLABLE

---

## 5. Domain: Payments & Refunds (`apps/payments/`)

### 5.1 `payments_paymenttransaction`
- `id`: UUID (PK)
- `order_id`: FK -> `orders_order.id`, RESTRICT
- `provider`: VARCHAR(30) DEFAULT `MOCK_PROVIDER`
- `transaction_reference`: VARCHAR(100) UNIQUE, INDEX
- `amount`: DECIMAL(10,2)
- `currency`: VARCHAR(3) DEFAULT `INR`
- `status`: VARCHAR(20) (`INITIATED`, `SUCCESS`, `FAILED`, `CANCELLED`)
- `response_metadata`: JSONB (Stores simulated payment outcome details)
- `created_at`, `updated_at`: TIMESTAMPTZ

### 5.2 `payments_refund`
- `id`: UUID (PK)
- `payment_id`: FK -> `payments_paymenttransaction.id`, RESTRICT
- `order_id`: FK -> `orders_order.id`, RESTRICT
- `customer_id`: FK -> `accounts_user.id`, RESTRICT
- `reason`: TEXT
- `requested_amount`: DECIMAL(10,2)
- `approved_amount`: DECIMAL(10,2) DEFAULT 0.00
- `status`: VARCHAR(20) DEFAULT `REQUESTED` (`REQUESTED`, `APPROVED`, `REJECTED`, `PROCESSED`, `FAILED`)
- `admin_notes`: TEXT NULLABLE
- `created_at`, `updated_at`: TIMESTAMPTZ

---

## 6. Domain: Governance, Support & Compliance (`apps/core/`, `apps/support/`)
- `core_auditlog`: Immutable log tracking `(actor, action, resource_type, resource_id, metadata, timestamp)`.
- `core_cookieconsent`: User consent state for necessary, functional, analytics, marketing cookies.
- `support_contactenquiry`: Public contact messages for customer service inquiry review.
- `support_supportticket`: Order-linked escalation tickets.

