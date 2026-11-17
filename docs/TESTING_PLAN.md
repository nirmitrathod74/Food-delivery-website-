# BiteMint — Comprehensive Testing Strategy

Testing is an integral component of BiteMint. All test flows (A through L) are documented here with automated test scenarios.

---

## 1. Automated Test Frameworks
- **Backend Testing**: `pytest`, `pytest-django`, Django REST Framework `APIClient`.
- **Frontend Unit/Integration**: Vitest, React Testing Library, MSW (Mock Service Worker).
- **End-to-End Testing**: Playwright cross-browser tests (Chromium, Firefox, Mobile Viewport).

---

## 2. Test Flows Specification (Flows A — L)

### Test Flow A: Registration & Authentication
1. `test_customer_registration_success`: Valid payload returns 201 Created and `CUSTOMER` role.
2. `test_registration_validation_errors`: Empty email, invalid email format, duplicate email returns 400 Bad Request.
3. `test_password_strength_enforcement`: Rejection of passwords < 8 characters or trivial sequences.
4. `test_login_success_and_jwt_tokens`: Returns access and refresh tokens, user profile, and assigned roles.
5. `test_login_invalid_credentials`: Returns 401 Unauthorized with sanitized error message.
6. `test_token_refresh`: Valid refresh token yields fresh access token.
7. `test_protected_routes_unauthenticated`: Requesting `/api/v1/auth/me/` without token returns 401.

### Test Flow B: Restaurant Onboarding & Menu Management
1. `test_restaurant_application_submission`: Restaurant owner submits application -> status `PENDING`.
2. `test_admin_approves_restaurant`: Admin triggers approve endpoint -> status becomes `APPROVED`, public listing visible.
3. `test_owner_menu_crud`: Owner creates menu categories, adds food items, updates prices, toggles stock availability.
4. `test_owner_isolation`: Owner A cannot edit Restaurant B's menu or view its orders.

### Test Flow C: Customer Ordering & Single-Restaurant Rule
1. `test_add_items_to_cart_success`: Customer adds 2 items from Restaurant A.
2. `test_single_restaurant_cart_conflict`: Adding item from Restaurant B returns 409 Conflict with warning details.
3. `test_force_replace_cart`: Confirming replacement clears Restaurant A items and adds Restaurant B item.
4. `test_quantity_update_and_removal`: Increasing/decreasing quantities and removing items.
5. `test_serviceable_pincode_validation`: Checkout to unsupported PIN code is rejected with descriptive error.
6. `test_backend_price_calculation`: Tampered price from client is ignored; backend computes subtotal, GST (5%), platform fee, and delivery fee.
7. `test_valid_coupon_discount`: Applying active coupon deducts valid discount; expired coupon returns 400.

### Test Flow D: Cash on Delivery (COD) Workflow
1. Customer selects `COD` payment method.
2. Order created in `PLACED` state with `payment_status="PENDING"`.
3. Restaurant moves order: `ACCEPTED` -> `PREPARING` -> `READY_FOR_PICKUP`.
4. Delivery partner accepts assignment: `PICKED_UP` -> `OUT_FOR_DELIVERY`.
5. Delivery partner verifies 4-digit customer OTP and records cash collection.
6. Order transitions to `DELIVERED` and `payment_status` updates to `PAID`.

### Test Flow E: Complete Simulated Online Payment Flow
1. Customer chooses `MOCK_ONLINE` payment method.
2. Backend creates `PaymentTransaction` in `INITIATED` status.
3. User selects simulation outcome in mock gateway modal:
   - Case 1: `SUCCESS` -> Payment status `PAID`, Order status `PLACED`.
   - Case 2: `FAILED` -> Payment status `FAILED`, Order remains `PENDING_PAYMENT`, user can retry.
   - Case 3: `CANCELLED` -> Payment status `CANCELLED`.
4. Tampering test: Direct POST to payment endpoint without valid internal signature or order ownership returns 403 Forbidden.

### Test Flow F: Delivery Partner Assignment & Execution
1. Delivery partner onboarding and admin verification.
2. Available assignment query: Online verified driver receives sequential dispatch offers.
3. Driver accepts assignment: order assigned, status updated.
4. Driver sends GPS coordinates -> saved in `DeliveryLocation` history and broadcasted.
5. Pickup confirmation -> `PICKED_UP`.
6. OTP-based handover verification: Entering invalid OTP rejects completion; valid OTP marks `DELIVERED`.
7. Isolation: Driver A cannot view or update Driver B's active assignments.

### Test Flow G: Cancellation & Refund Processing
1. Customer requests cancellation while order is `PLACED` or `ACCEPTED`: succeeds.
2. Customer requests cancellation while order is `PREPARING` or `OUT_FOR_DELIVERY`: fails with 400.
3. Customer submits refund claim for cancelled paid order.
4. Admin reviews refund claim -> approves -> mock refund marks `PROCESSED`.

### Test Flow H: Maps, Geocoding & Routing
1. Map renders with OpenStreetMap attribution.
2. Photon geocoder client converts address string to coordinates with fallback.
3. OSRM routing endpoint calculates driving route and duration.
4. Haversine distance formula acts as mathematical fallback if OSRM is offline.
5. Partner live tracking updates coordinates without memory leaks or race conditions.

### Test Flow I: Super Admin Operations
1. Admin dashboard aggregates accurate real-time metrics (GOV, platform fees, active counts).
2. Approval / rejection of pending restaurants and drivers.
3. Management of serviceable PIN codes and platform discount coupons.
4. Audit log captures sensitive administrative actions.

### Test Flow J: Security, Rate Limiting & Tamper Resistance
1. Unauthenticated requests to role-protected endpoints are blocked.
2. Privileged role self-assignment during registration is strictly prohibited.
3. Rapid requests to `/api/v1/auth/login/` trigger HTTP 429 Too Many Requests (Rate Throttle).
4. SQL injection attempts on search queries and input fields are neutralized by ORM parameterization.
5. User deletion anonymizes PII while preserving legal financial transaction history.

### Test Flow K: Cookie Consent & Privacy
1. Essential cookies enabled by default; functional/analytics/marketing default to disabled.
2. Saving preferences persists choices in `localStorage` and `CookieConsent` table.
3. Preferences can be re-opened and updated at any time.

### Test Flow L: Responsive UI & Accessibility
1. Viewport verification on 360px (mobile), 768px (tablet), 1280px (laptop), 1920px (desktop).
2. No clipped text, broken layouts, or horizontal scrolling.
3. Keyboard accessibility on search, forms, and dialogs.

