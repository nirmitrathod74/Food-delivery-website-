# BiteMint — REST API Specification (`/api/v1/`)

All API routes are prefixed with `/api/v1/`. Requests requiring authentication require the header:
`Authorization: Bearer <jwt_access_token>`

---

## 1. Authentication & User Profile (`/auth/`)

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| `POST` | `/auth/register/` | Public | Create Customer account with email, phone, name, password |
| `POST` | `/auth/login/` | Public | Authenticate user; returns JWT access/refresh tokens and user roles |
| `POST` | `/auth/logout/` | Auth | Blacklist refresh token and invalidate session |
| `POST` | `/auth/token/refresh/` | Public | Exchange refresh token for fresh access token |
| `GET`  | `/auth/me/` | Auth | Retrieve authenticated profile, active roles, and default address |
| `PATCH`| `/auth/me/` | Auth | Update name, phone, notification preferences |
| `POST` | `/auth/password/reset/` | Public | Trigger password reset email link |
| `POST` | `/auth/password/reset/confirm/` | Public | Confirm reset with token and new password |
| `POST` | `/auth/email/verify/` | Auth | Verify email with code |
| `POST` | `/auth/delete-account/` | Auth | Request account deletion with password verification & anonymization |

---

## 2. Addresses & Serviceability (`/addresses/`, `/serviceability/`)

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| `GET`  | `/addresses/` | Auth | List saved addresses of current user |
| `POST` | `/addresses/` | Auth | Create address with PIN code serviceability check |
| `GET`  | `/addresses/{id}/` | Auth | Get specific address |
| `PATCH`| `/addresses/{id}/` | Auth | Update address details |
| `DELETE`| `/addresses/{id}/` | Auth | Delete address |
| `POST` | `/addresses/{id}/set-default/` | Auth | Set address as default delivery destination |
| `GET`  | `/serviceability/check/?pincode=380001` | Public | Check if PIN code is serviceable and retrieve delivery fee & ETA |

---

## 3. Public Discovery & Catalog (`/restaurants/`, `/products/`, `/categories/`, `/cuisines/`)

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| `GET`  | `/restaurants/` | Public | List approved restaurants (filters: cuisine, rating, is_open, search) |
| `GET`  | `/restaurants/{slug_or_id}/` | Public | Restaurant details, operating hours, active menu |
| `GET`  | `/restaurants/{id}/menu/` | Public | Categorized food menu items |
| `GET`  | `/restaurants/{id}/reviews/` | Public | Reviews and average ratings |
| `GET`  | `/products/` | Public | Food items listing with veg/vegan, price range, cuisine filters |
| `GET`  | `/products/{slug_or_id}/` | Public | Food item details and related dishes |
| `GET`  | `/categories/` | Public | Menu category list |
| `GET`  | `/cuisines/` | Public | All supported cuisines with icons/images |
| `GET`  | `/search/?q={query}` | Public | Global search grouped into Restaurants and Food Items |

---

## 4. Cart & Checkout (`/cart/`, `/checkout/`, `/orders/`)

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| `GET`  | `/cart/` | Auth | Get user's active cart, items, and backend-calculated pricing summary |
| `POST` | `/cart/items/` | Auth | Add item to cart. If restaurant differs, returns conflict asking for confirmation |
| `POST` | `/cart/items/force/` | Auth | Clear existing cart from another restaurant and add item |
| `PATCH`| `/cart/items/{id}/` | Auth | Update item quantity or instructions |
| `DELETE`| `/cart/items/{id}/` | Auth | Remove specific item |
| `DELETE`| `/cart/clear/` | Auth | Empty cart completely |
| `POST` | `/checkout/preview/` | Auth | Calculate subtotal, delivery fee, GST, coupon discount for address |
| `POST` | `/orders/` | Auth | Place new order with idempotency key; creates order and initiates payment |
| `GET`  | `/orders/` | Auth | Customer order history with status and items |
| `GET`  | `/orders/{id}/` | Auth | Order detail, current status, delivery partner info |
| `POST` | `/orders/{id}/cancel/` | Auth | Cancel order (eligible only before PREPARING status) |
| `GET`  | `/orders/{id}/tracking/` | Auth | Live tracking coordinates, route polyline, and partner ETA |
| `GET`  | `/orders/{id}/timeline/` | Auth | Audit timeline of state machine transitions |

---

## 5. Payments & Refunds (`/payments/`)

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| `POST` | `/payments/orders/{order_id}/initiate/` | Auth | Create simulated payment session |
| `POST` | `/payments/mock/complete/` | Auth | Complete mock transaction (`SUCCESS`, `FAILED`, `CANCELLED`) |
| `GET`  | `/payments/{id}/` | Auth | Payment transaction status |
| `POST` | `/payments/{id}/refund-request/` | Auth | Submit refund claim for failed/cancelled order |

---

## 6. Restaurant Portal (`/restaurant/`)

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| `POST` | `/restaurant/applications/` | Auth | Submit new restaurant registration application |
| `GET`  | `/restaurant/my-restaurants/` | Restaurant Owner | List restaurants managed by authenticated owner |
| `GET`  | `/restaurant/restaurants/{id}/` | Restaurant Owner | Restaurant details and configuration |
| `PATCH`| `/restaurant/restaurants/{id}/` | Restaurant Owner | Update phone, hours, open toggle, accepting_orders |
| `GET`  | `/restaurant/orders/` | Restaurant Owner | Live orders feed (filterable by status) |
| `POST` | `/restaurant/orders/{id}/accept/` | Restaurant Owner | Accept order with prep time |
| `POST` | `/restaurant/orders/{id}/reject/` | Restaurant Owner | Reject order with reason |
| `POST` | `/restaurant/orders/{id}/preparing/`| Restaurant Owner | Move order to PREPARING |
| `POST` | `/restaurant/orders/{id}/ready/` | Restaurant Owner | Move order to READY_FOR_PICKUP |
| `CRUD` | `/restaurant/menu-categories/` | Restaurant Owner | Manage menu categories |
| `CRUD` | `/restaurant/menu-items/` | Restaurant Owner | Manage food items with image uploads |
| `POST` | `/restaurant/menu-items/{id}/availability/` | Restaurant Owner | Instant stock availability toggle |
| `GET`  | `/restaurant/analytics/` | Restaurant Owner | Sales reports, revenue, best-sellers |

---

## 7. Delivery Partner Portal (`/delivery/`)

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| `POST` | `/delivery/applications/` | Auth | Apply as delivery partner with vehicle info |
| `GET`  | `/delivery/profile/` | Delivery Partner | Delivery profile, rating, vehicle details |
| `PATCH`| `/delivery/profile/` | Delivery Partner | Update profile |
| `POST` | `/delivery/availability/` | Delivery Partner | Toggle online/offline status |
| `GET`  | `/delivery/assignments/available/` | Delivery Partner | Sequential dispatch offers waiting for accept |
| `GET`  | `/delivery/assignments/active/` | Delivery Partner | Currently active in-flight delivery |
| `POST` | `/delivery/assignments/{id}/accept/` | Delivery Partner | Accept delivery assignment |
| `POST` | `/delivery/assignments/{id}/reject/` | Delivery Partner | Reject delivery assignment |
| `POST` | `/delivery/assignments/{id}/arrived/`| Delivery Partner | Mark arrived at restaurant |
| `POST` | `/delivery/assignments/{id}/pickup/` | Delivery Partner | Confirm package picked up from restaurant |
| `POST` | `/delivery/assignments/{id}/location/` | Delivery Partner | Submit live GPS lat/long updates |
| `POST` | `/delivery/assignments/{id}/deliver/`| Delivery Partner | Complete delivery with customer 4-digit OTP |
| `GET`  | `/delivery/history/` | Delivery Partner | Past completed trips and payouts |
| `GET`  | `/delivery/earnings/` | Delivery Partner | Daily and weekly earnings summary |

---

## 8. Admin Portal (`/admin/`)

| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| `GET`  | `/admin/dashboard/` | Super Admin | Platform KPIs, GOV, revenue, active counts |
| `GET`  | `/admin/users/` | Super Admin | User management with role filtering |
| `PATCH`| `/admin/users/{id}/status/` | Super Admin | Suspend or activate user |
| `GET`  | `/admin/restaurants/` | Super Admin | All restaurants and onboarding applications |
| `POST` | `/admin/restaurants/{id}/approve/` | Super Admin | Approve restaurant for public listing |
| `POST` | `/admin/restaurants/{id}/reject/` | Super Admin | Reject restaurant application |
| `GET`  | `/admin/delivery-partners/` | Super Admin | Driver roster & documents |
| `POST` | `/admin/delivery-partners/{id}/verify/`| Super Admin | Verify or suspend driver profile |
| `GET`  | `/admin/orders/` | Super Admin | Platform-wide order monitor |
| `GET`  | `/admin/payments/` | Super Admin | Mock transactions audit log |
| `GET`  | `/admin/refunds/` | Super Admin | Pending refund claims |
| `POST` | `/admin/refunds/{id}/approve/` | Super Admin | Approve refund & simulate return |
| `POST` | `/admin/refunds/{id}/reject/` | Super Admin | Reject refund claim |
| `CRUD` | `/admin/coupons/` | Super Admin | Manage platform promo codes |
| `CRUD` | `/admin/serviceable-pincodes/` | Super Admin | Manage delivery PIN codes |
| `GET`  | `/admin/audit-logs/` | Super Admin | View security & administrative audit trails |

