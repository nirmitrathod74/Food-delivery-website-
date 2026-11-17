# BiteMint — System Architecture Specification

## 1. Architectural Style: Modular Monolith
BiteMint utilizes a **Modular Monolith** architecture backed by Django REST Framework (DRF) and a high-performance React + TypeScript single-page application (SPA). This design pattern provides strict domain boundary separation without the network latency, operational overhead, and distributed transaction complexities of premature microservices.

```
+-----------------------------------------------------------------------------------+
|                                  CLIENT LAYER                                     |
|  +--------------------+  +--------------------+  +--------------------+  +-----+  |
|  |  Customer Web App  |  |  Restaurant Portal |  |  Delivery Partner  |  |Admin|  |
|  |  (React 18 + Vite) |  |   Dashboard (SPA)  |  |     Mobile PWA     |  |Panel|  |
|  +--------------------+  +--------------------+  +--------------------+  +-----+  |
+------------------------------------------+----------------------------------------+
                                           | HTTPS / WSS
+------------------------------------------v----------------------------------------+
|                               API GATEWAY & ROUTING                               |
|                  Nginx / DRF URL Dispatcher (/api/v1/ & /ws/)                      |
+------------------------------------------+----------------------------------------+
                                           |
+------------------------------------------v----------------------------------------+
|                             DJANGO REST FRAMEWORK BACKEND                         |
|  +-------------------+  +--------------------+  +--------------------+            |
|  |   accounts app    |  |  restaurants app   |  |     menu app       |            |
|  | (Auth, Roles, PIN)|  | (Approval, Hours)  |  | (Dishes, Categories)            |
|  +-------------------+  +--------------------+  +--------------------+            |
|  +-------------------+  +--------------------+  +--------------------+            |
|  |     cart app      |  |    orders app      |  |    payments app    |            |
|  | (Single-Restr.)   |  |  (State Machine)   |  |  (Mock & Refund)   |            |
|  +-------------------+  +--------------------+  +--------------------+            |
|  +-------------------+  +--------------------+  +--------------------+            |
|  |   delivery app    |  |    coupons app     |  | reviews/support    |            |
|  | (Tracking, OTP)   |  | (Validation/Limits)|  | & Audit Logs       |            |
|  +-------------------+  +--------------------+  +--------------------+            |
+----------------------+-----------------------+------------------------------------+
                       |                       |
+----------------------v-------+        +------v------------------------------------+
|       POSTGRESQL 18+         |        |         REDIS & CHANNELS (ASYNC)          |
|  Relational Storage, UUIDs,  |        |    WebSocket Channel Layer, Real-time     |
|  Foreign Keys, B-Tree Indexes|        |    Order Broadcasts, Location Streams     |
+------------------------------+        +-------------------------------------------+
```

---

## 2. Directory & App Modularity
The codebase is structured into clear layers with domain encapsulation:

```
food/
├── backend/
│   ├── config/
│   │   ├── settings/
│   │   │   ├── base.py            # Common configuration
│   │   │   ├── development.py     # Local dev settings
│   │   │   └── production.py      # Production hardening
│   │   ├── urls.py                # Root router /api/v1/
│   │   ├── asgi.py                # Channels WebSocket ASGI
│   │   └── wsgi.py                # WSGI entrypoint
│   ├── apps/
│   │   ├── accounts/              # User, UserRole, Address, ServiceablePincode
│   │   ├── restaurants/           # Restaurant, Cuisines, Hours, Membership
│   │   ├── menu/                  # MenuCategory, FoodItem
│   │   ├── cart/                  # Cart, CartItem (Single restaurant rule)
│   │   ├── orders/                # Order, OrderItem, OrderStatusHistory, State Machine
│   │   ├── payments/              # PaymentTransaction, Refund, MockPaymentProvider
│   │   ├── delivery/              # DeliveryPartnerProfile, DeliveryAssignment, Tracking
│   │   ├── coupons/               # Coupon, CouponRedemption
│   │   ├── reviews/               # Review (Only for delivered orders)
│   │   ├── notifications/         # Notification in-app feed
│   │   ├── support/               # ContactEnquiry, SupportTicket
│   │   ├── analytics/             # Reporting aggregation endpoints
│   │   └── core/                  # AuditLog, CookieConsent, Common Models
│   ├── common/
│   │   ├── permissions.py         # IsCustomer, IsRestaurantOwner, etc.
│   │   ├── pagination.py          # StandardResultsSetPagination
│   │   ├── exceptions.py          # Custom API exception handler
│   │   └── utils.py               # Haversine distance, OTP generation
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                   # Redux store, router definitions
│   │   ├── api/                   # Axios client, interceptors, API endpoints
│   │   ├── features/              # Redux slices per domain
│   │   ├── layouts/               # Customer, Restaurant, Delivery, Admin Layouts
│   │   ├── pages/                 # Route page components
│   │   ├── components/            # Design system, cards, tables, maps, modals
│   │   ├── hooks/                 # useAuth, useGeolocation, useTheme
│   │   ├── types/                 # TypeScript interfaces
│   │   └── styles/                # Tailwind CSS & design tokens
│   ├── index.html
│   ├── package.json
│   └── vite.config.ts
└── docs/                          # Architectural and testing documentation
```

---

## 3. Communication Patterns

### 3.1 REST API (Stateless Client-Server)
- Standard HTTP/JSON APIs on `/api/v1/`.
- Authentication via SimpleJWT headers (`Authorization: Bearer <access_token>`).
- Structured response formats with consistent error envelopes:
```json
{
  "success": false,
  "code": "VALIDATION_ERROR",
  "message": "Cart already contains items from a different restaurant.",
  "errors": {
    "restaurant_id": ["Mismatch with active cart."]
  }
}
```

### 3.2 Real-Time Events (WebSockets via Django Channels)
- WebSocket endpoint: `/ws/orders/<order_id>/` and `/ws/restaurant/<restaurant_id>/live/`.
- Channels group routing:
  - `order_<order_id>`: Broadcasts status changes (`ACCEPTED`, `PREPARING`, `OUT_FOR_DELIVERY`) and driver GPS coordinates to authorized customer and admin.
  - `restaurant_<restaurant_id>`: Broadcasts newly placed orders with sound/visual trigger.
  - `delivery_pool`: Broadcasts unassigned ready orders to online delivery partners within radius.
- **Graceful Fallback**: When WebSockets are unavailable or disconnected, the frontend automatically falls back to smart exponential polling (every 5-15s).

---

## 4. Security & Compliance Architecture

### 4.1 Role-Based Access Control (RBAC)
- Multi-role support via `UserRole` mapping.
- DRF permission hierarchy:
  - `AllowAny`: Public restaurant discovery, menu browsing, public category listings.
  - `IsAuthenticated`: Address management, cart operations, checkout preview.
  - `IsCustomer`: Placing orders, reviewing past completed orders, requesting cancellation.
  - `IsRestaurantOwner`: Only allows mutating restaurants where `user == restaurant.owner` or user holds an active `RestaurantMembership`.
  - `IsDeliveryPartner`: Can only read/update assignments explicitly offered to or accepted by the logged-in partner profile.
  - `IsAdminUser`: Unrestricted oversight, approval queues, refund authorization.

### 4.2 Tamper Resistance
- **No Client-Side Financial Trust**: Prices sent from frontend are completely ignored during order creation; line items are looked up directly from `FoodItem.price` in PostgreSQL.
- **Atomic Checkout**: Order creation, coupon redemption count increment, and cart clearance occur inside an atomic database transaction (`transaction.atomic()`).

---

## 5. Free & Open-Source Geospatial Integration
- **Tiles**: OpenStreetMap raster tiles rendered with Leaflet.
- **Attribution**: Always displayed: `© OpenStreetMap contributors`.
- **Geocoding**: Photon API client with query debouncing (400ms) and local manual coordinate fallback.
- **Routing**: Open Source Routing Machine (OSRM) HTTP API for driving polylines with Haversine mathematical straight-line fallback.
- **Zero Cost Guarantee**: 100% free of Google Maps, Mapbox, or credit card dependencies.

