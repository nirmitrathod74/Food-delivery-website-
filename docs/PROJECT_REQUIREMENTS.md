# BiteMint — Project Requirements Document (PRD)

## 1. Executive Summary
**BiteMint** is a modern, full-stack, multi-restaurant food delivery platform inspired by the operational rigor of Swiggy and Zomato, built with zero-cost open-source technologies (Django REST Framework + React + TypeScript + PostgreSQL + OpenStreetMap/Leaflet).

The platform serves four distinct user roles:
1. **Customer**: Discover approved restaurants, browse curated menus, add items to cart (single-restaurant restriction), select verified Indian delivery addresses, simulate payments / opt for COD, and track delivery progress via interactive Leaflet maps with real-time updates.
2. **Restaurant Owner**: Onboard restaurant profile, manage operating hours, categorize menu items, maintain food availability and pricing, receive incoming live orders, update preparation state machine, and analyze sales reports.
3. **Delivery Partner**: Complete KYC onboarding, toggle availability, receive sequential delivery offers, accept/reject assignments, navigate to restaurant and customer locations, update live GPS coordinates, and confirm handover via 4-digit Delivery OTP.
4. **Super Administrator**: Complete governance over platform operations, approval of restaurant and driver applications, order oversight, financial reconciliation (Gross Order Value vs Platform commission vs Restaurant payout), dispute resolution, refund approvals, coupon creation, PIN-code serviceability management, and security audit logs.

---

## 2. Strict Business Rules & Domain Invariants

### 2.1 Single Restaurant Cart Invariant
- A customer cart can contain items from **only one restaurant** at any given time.
- If a customer attempts to add an item from Restaurant B while their cart contains items from Restaurant A, the system prompts a confirmation modal: *"Your cart already contains items from [Restaurant A]. Replace cart items with fresh choices from [Restaurant B]?"*.
- Upon confirmation, the existing cart items are atomically cleared, and the new item is added.

### 2.2 Pricing & Calculation Integrity
- **All financial amounts are strictly calculated and validated on the backend**:
  - `Subtotal` = $\sum (\text{unit\_price} \times \text{quantity})$
  - `Tax` = 5% GST on food subtotal (customizable in Platform Settings)
  - `Delivery Fee` = Based on customer delivery PIN code serviceability table (default ₹35 - ₹50)
  - `Platform Fee` = Fixed platform fee (default ₹5)
  - `Discount Amount` = Validated against active, non-expired coupon rules with minimum order threshold and per-user limits
  - `Total Amount` = $\max(0, \text{Subtotal} + \text{Tax} + \text{Delivery Fee} + \text{Platform Fee} - \text{Discount Amount})$
- Historical orders preserve product name, unit price, tax, and delivery fee snapshot to maintain audit consistency despite future menu price changes.

### 2.3 Order Lifecycle State Machine
Orders transition strictly through verified actor-restricted states:
1. `PENDING_PAYMENT` (Initial state for simulated online orders)
2. `PLACED` (Paid or COD order waiting for restaurant acceptance)
3. `ACCEPTED` (Restaurant accepts order)
4. `PREPARING` (Kitchen actively preparing food)
5. `READY_FOR_PICKUP` (Dispatched to delivery queue)
6. `PICKED_UP` (Assigned driver has picked up package from restaurant)
7. `OUT_FOR_DELIVERY` (Driver is en route to customer location)
8. `DELIVERED` (Handover completed and verified with OTP; COD payment collected)
- Terminal/Exception states: `REJECTED` (by Restaurant), `CANCELLED` (by Customer before preparation, or by Admin).

### 2.4 India-Only Delivery & PIN Code Serviceability
- Delivery is strictly confined to India (+91 phone prefix, valid 6-digit Indian PIN codes, Indian States and Union Territories).
- Customers cannot checkout to a PIN code unless an active record exists in `ServiceablePincode` with `is_serviceable=True`.
- Addresses outside serviceable zones trigger informative user guidance.

### 2.5 Zero-Cost Architecture Policy
- **No paid API subscriptions or billing gates**:
  - Maps & Geocoding: OpenStreetMap tiles (`tile.openstreetmap.org`), Leaflet, React-Leaflet, Photon geocoder API, OSRM routing API, with robust local fallback and Haversine distance computations.
  - Payment: Local mock payment gateway simulating success, failure, cancellation, verification, and refunds. Optional Razorpay test mode adapter provided for production transition without changing checkout business logic.
  - Storage: Local Django media storage adapter with fallback images.
  - Emails: Django console backend during local development with pluggable SMTP abstraction.

---

## 3. Actor-Specific Functional Requirements

### 3.1 Customer Website
- **Discovery**: Homepage with category carousels, cuisine filters, top-rated restaurants, search bar with debounce, and promotion banners.
- **Product & Restaurant Pages**: High-resolution food cards, dietary flags (Veg / Non-Veg / Vegan), preparation times, restaurant operating status (Open/Closed, Accepting Orders).
- **Cart & Checkout**: Real-time server-side price preview, coupon application with instant validation, delivery address selection or pin-on-map creation, payment selection (COD vs Simulated Online Gateway).
- **Order Tracking**: Visual status timeline, live delivery driver coordinates on Leaflet map, delivery ETA, driver contact details, and OTP display.
- **Order History & Cancellation**: View past orders, download order summary, cancel active orders (allowed only before PREPARING status), and submit refund requests with photo attachment.
- **Reviews**: Leave ratings and reviews only on completed orders.

### 3.2 Restaurant Dashboard
- **Onboarding**: Apply with restaurant name, cuisines, address, map coordinate picker, contact details, opening/closing hours.
- **Menu Management**: Categorize dishes (Appetizers, Mains, Desserts, Beverages), add/edit/delete dishes, toggle item availability in 1 click, upload dish photos.
- **Live Order Feed**: Instant audio-visual alerts on new orders, accept with prep-time estimate, reject with reason, mark PREPARING, mark READY FOR PICKUP.
- **Analytics**: Daily revenue, order volume, best-selling dishes, average preparation time.

### 3.3 Delivery Partner Dashboard
- **Profile & Onboarding**: Vehicle type (Bicycle, Scooter, Motorcycle), vehicle registration number, driving license submission, admin verification status.
- **Status Toggle**: Online (Available for dispatch) / Offline.
- **Assignment Handling**: Receive sequential delivery offers with pickup restaurant address, customer destination, and estimated payout. Accept or reject.
- **Execution Workflow**: Navigate to restaurant -> "Mark Arrived" -> "Confirm Pickup" -> "Mark Out For Delivery" -> Enter 4-digit customer OTP upon arrival -> "Complete Delivery". COD cash collection confirmation.
- **Earnings & History**: Breakdown of daily/weekly trips, base pay, and completed trip log.

### 3.4 Super Admin Dashboard
- **Executive KPI Dashboard**: Total customers, active restaurants, active delivery partners, gross order value (GOV), net platform fee revenue, active orders.
- **Verification Queues**: Review pending restaurant applications (approve/reject/suspend), review delivery driver documentation.
- **Order Intervention**: Real-time table of all orders, state override for customer disputes, cancellation auditing.
- **Financial & Refund Control**: Review refund claims, approve/reject refund simulations, view simulated transaction logs.
- **Platform Configuration**: Configure GST tax %, base delivery fee, minimum order threshold, serviceable PIN codes, platform-wide discount coupons.
- **Security Audit Logs**: Chronological immutable log of actor actions (status changes, approvals, refunds).

---

## 4. Non-Functional Requirements
- **Performance**: Sub-100ms API response time for cached discovery routes; database indexes on foreign keys, order statuses, and location coordinates.
- **Security**: JWT authentication with refresh token cookies, PBKDF2 password hashing, strict Django permission classes (`IsCustomer`, `IsRestaurantOwner`, `IsDeliveryPartner`, `IsAdminUser`), rate limiting on authentication and checkout endpoints (DRF ScopedRateThrottle).
- **Accessibility & UX**: Clean editorial UI conforming to Sauce Labs-inspired design system: pale mint (#EAF8F2) backgrounds, deep forest (#102A26) typography, vibrant green (#3DDC91) CTAs, warm yellow (#FFD95A) highlights. Full responsive coverage from 360px mobile viewport to 4K desktop screens.
- **Reliability & Offline-Readiness**: Graceful degradation when external map tiles or routing services are slow or unreachable.

