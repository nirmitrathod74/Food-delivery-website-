# BiteMint — Security, Privacy & Compliance Architecture

## 1. Authentication & Session Security
- **JWT Implementation**: `djangorestframework-simplejwt` provides cryptographic token verification.
- **Access Token Expiry**: 30 minutes; tokens are stored in-memory in the React application state to mitigate XSS persistence.
- **Refresh Token Expiry**: 7 days; handled via secure endpoints with token rotation and blacklisting upon logout (`rest_framework_simplejwt.token_blacklist`).
- **Password Policies**: Minimum 8 characters, enforces presence of alphanumeric characters, validated through Django's `UserAttributeSimilarityValidator`, `MinimumLengthValidator`, `CommonPasswordValidator`, and `NumericPasswordValidator`.

---

## 2. Authorization & RBAC Guardrails
- **Role Isolation**: User accounts are tagged with explicit `UserRole` entries (`CUSTOMER`, `RESTAURANT_OWNER`, `DELIVERY_PARTNER`, `ADMIN`).
- **Object-Level Permissions**:
  - `IsCustomer`: Enforces `order.customer == request.user`.
  - `IsRestaurantOwner`: Enforces `restaurant.owner == request.user`.
  - `IsAssignedDeliveryPartner`: Enforces `assignment.delivery_partner.user == request.user`.
- **Privilege Self-Assignment Prohibited**: The public registration endpoint `/api/v1/auth/register/` strictly permits only the `CUSTOMER` role. Privileged restaurant owners and delivery partners must submit applications subject to Super Admin approval.

---

## 3. Financial & Business Invariant Defense
- **Price Tampering Protection**: Frontend requests to `/cart/items/` or `/orders/` never submit or dictate item prices, delivery charges, or taxes. All calculations are executed server-side directly against PostgreSQL records.
- **Idempotency Keys**: Order creation endpoints accept an `idempotency_key` header/field to block duplicate order submissions from double-clicks or unstable connections.
- **Delivery OTP Security**: Handover verification codes are stored using salted cryptographic hashes (`make_password(otp)`) so plaintext codes are never exposed directly in database snapshots.

---

## 4. Rate Limiting (Throttling)
Configured using DRF ScopedRateThrottle:
- `auth`: 5 requests/minute (prevents credential stuffing on login)
- `register`: 3 requests/minute
- `password_reset`: 3 requests/minute
- `checkout`: 10 requests/minute
- `driver_location`: 60 requests/minute (1 per second max for live tracking)

---

## 5. Account Deletion & Right to Erasure
To support the "Delete Account" requirement:
1. User provides password re-authentication.
2. Checks ensure no active open orders exist.
3. Personal Identifiable Information (first name, last name, email, phone, addresses) is anonymized (`deleted_user_<uuid>@anonymized.bitemint.local`).
4. Order records, payment transactions, and invoices are preserved for legal and accounting audits in anonymized form.
5. User account is deactivated (`is_active = False`).

