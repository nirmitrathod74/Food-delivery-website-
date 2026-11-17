# BiteMint — Enterprise Multi-Restaurant Food Delivery Platform

[![Zero-Cost Development](https://img.shields.io/badge/Cost-Zero--Cost%20Open%20Source-3DDC91?style=for-the-badge)](https://github.com/nirmitrathod74/Food-delivery-website-)
[![Stack](https://img.shields.io/badge/Stack-React%20%7C%20Django%20REST%20%7C%20PostgreSQL-102A26?style=for-the-badge)](https://github.com/nirmitrathod74/Food-delivery-website-)
[![Maps](https://img.shields.io/badge/Maps-OpenStreetMap%20%7C%20Leaflet-FFD95A?style=for-the-badge)](https://www.openstreetmap.org/)

BiteMint is an original, production-ready, full-stack multi-restaurant food delivery platform inspired by the operational rigor of Swiggy and Zomato and the clean, editorial visual identity of modern SaaS applications.

Built under a **Strict Zero-Cost Technology Policy**, BiteMint requires zero paid API keys, zero mandatory cloud billing accounts, and zero paid mapping or payment SDK subscriptions.

---

## 🌟 Key Features

### 1. Four Functional Role-Based Interfaces
1. **Customer Website**:
   - Editorial homepage with curated cuisine carousels, dish search, and promotion banners.
   - Restaurant discovery with ratings, delivery ETAs, and dietary filters (Veg / Non-Veg / Vegan).
   - Strict **Single-Restaurant Cart Invariant**: prompts replacement confirmation modal if adding items from another kitchen.
   - India-only delivery address management with 6-digit PIN code serviceability validation.
   - Interactive Leaflet map with OpenStreetMap tiles for address selection and live order tracking.
   - Branded **Payment Simulation Modal** (Cards, UPI, NetBanking simulation) alongside Cash on Delivery (COD).
   - Real-time order progress timeline, 4-digit Delivery Verification OTP, and dispute/refund claims.
2. **Restaurant Owner Dashboard**:
   - Menu catalog CRUD with 1-click in-stock / out-of-stock toggle switches.
   - Live incoming kitchen order feed with sound alerts: Accept with prep time, Reject with reason, Mark Preparing, and Mark Ready for Pickup.
   - Weekly revenue trends and sales analytics powered by Recharts.
3. **Delivery Partner Dashboard**:
   - Driver profile onboarding with vehicle category selection and admin verification.
   - Online / Offline availability toggle.
   - Available dispatch offers queue with pickup and dropoff navigation.
   - Real-time GPS location updates and 4-digit OTP delivery handover confirmation.
   - Earnings calculation (₹40 guaranteed base fare per completed trip) and trip history.
4. **Super Admin Dashboard**:
   - Real-time database-backed executive KPIs: Gross Order Value (GOV), Platform Net Revenue, Customer counts, and Order volume.
   - Restaurant onboarding application review queue (1-click Approve / Reject).
   - Delivery partner driver license & plate verification queue.
   - Platform-wide order monitor and simulated mock transaction audit log.
   - Customer refund claims adjudication.
   - India PIN code serviceability manager (activate/deactivate zones, configure base fees).
   - Immutable security and administrative audit trails.

---

## 🎨 UI/UX Design System
- **Design Inspiration**: Sauce Labs-inspired minimal editorial aesthetic with generous whitespace, strong typography hierarchy, and smooth interactions.
- **Color Palette Tokens**:
  - Primary Green: `#3DDC91` (Vibrant CTA buttons, active accents)
  - Pale Mint: `#EAF8F2` (Hero compositions, pill badges, card highlights)
  - Deep Forest: `#102A26` (Editorial headings, dark buttons, multi-column footer)
  - Warm Yellow: `#FFD95A` (Headline word highlights, rating stars, alert badges)
  - Soft Coral: `#FF8B76` (Heart icons, promotional accents)
  - Clean Background: `#FAFCFA` (Light mode) / `#0C1816` (Dark mode)
- **Dark Mode**: Fully persistent 3-mode theme system (Light, Dark, System) with zero flash on initial render.
- **Typography**: Manrope for bold headings and Inter for readable body text.

---

## 🧱 Zero-Cost Technology Policy

| Domain | Zero-Cost Technology | Replaces Paid Alternative |
|--------|----------------------|---------------------------|
| Backend API | Python 3.13, Django 5.2, Django REST Framework | Proprietary BaaS |
| Relational Storage | PostgreSQL 18+ (with SQLite fallback for instant zero-dependency testing) | Paid Cloud DB |
| Map Rendering | Leaflet + React-Leaflet | Google Maps Javascript API |
| Map Tiles | OpenStreetMap (`tile.openstreetmap.org`) | Mapbox / Google Maps Tiles |
| Geocoding | Photon API / Leaflet Draggable Pin Fallback | Google Geocoding API |
| Driving Routes | OSRM API + Haversine Mathematical Fallback | Google Directions API |
| Payments | Local Mock Payment Gateway Simulation | Live Stripe / Razorpay Billing Accounts |
| Real-time Events | Django Channels, Redis Layer, Smart Polling Fallback | Pusher / Ably Paid Sockets |
| Asset Storage | Local Django Media Storage Adapter | Cloudinary / AWS S3 |
| Emails | Django Console Email Backend | SendGrid / Resend Paid Accounts |

---

## 📁 Repository Structure

```
food/
├── backend/
│   ├── apps/
│   │   ├── accounts/         # Custom User, UserRole, Address, ServiceablePincode
│   │   ├── restaurants/      # Restaurant, Cuisine, Hours, Memberships
│   │   ├── menu/             # MenuCategory, FoodItem (Veg/Vegan flags)
│   │   ├── cart/             # Cart, CartItem (Single-restaurant invariant)
│   │   ├── orders/           # Order, OrderItem, StatusHistory, State Machine
│   │   ├── payments/         # PaymentTransaction, Refund, MockPaymentProvider
│   │   ├── delivery/         # DriverProfile, DeliveryAssignment, Tracking
│   │   ├── coupons/          # Coupon, CouponRedemption
│   │   ├── reviews/          # Order-verified customer reviews
│   │   ├── notifications/    # In-app notifications feed
│   │   ├── support/          # ContactEnquiry, SupportTicket
│   │   ├── analytics/        # Reporting aggregation endpoints
│   │   └── core/             # AuditLog, CookieConsent, Admin Management APIs
│   ├── config/
│   │   ├── settings/         # base.py, development.py, production.py
│   │   ├── urls.py           # Root router /api/v1/
│   │   ├── asgi.py           # Channels WebSocket ASGI
│   │   └── wsgi.py
│   ├── common/               # Permissions, Pagination, Exceptions, Utils
│   ├── tests/                # Automated pytest API and domain test flows
│   ├── seed_data.py          # Rich development data seeder
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/              # Axios instance with JWT interceptors
│   │   ├── app/              # Redux store, router definitions
│   │   ├── components/       # Design system, cards, tables, maps, modals
│   │   ├── features/         # authSlice, cartSlice
│   │   ├── layouts/          # Customer, Restaurant, Delivery, Admin Layouts
│   │   ├── pages/            # Role-specific route pages
│   │   └── types/            # TypeScript interfaces
│   ├── public/               # robots.txt, sitemap.xml, llms.txt, favicon.svg
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.ts
├── docs/                     # Comprehensive architectural & testing specifications
├── docker-compose.yml        # Docker Compose configuration
└── .env.example              # Sample environment configuration
```

---

## 🚀 Quickstart & Local Installation

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- PostgreSQL (or use instant development fallback mode)

### 1. Backend Setup
```bash
# Navigate to backend
cd backend

# Install dependencies
pip install -r requirements.txt

# Run database migrations
python manage.py migrate

# Seed database with rich sample data (Admin, Owners, Drivers, Cuisines, Dishes)
python seed_data.py

# Start Django development server
python manage.py runserver
```
Backend will be available at `http://localhost:8000/`. OpenAPI Swagger docs at `http://localhost:8000/api/docs/`.

### 2. Frontend Setup
```bash
# Navigate to frontend
cd frontend

# Install npm packages
npm install

# Start Vite React development server
npm run dev
```
Frontend will be available at `http://localhost:5173/`.

### 3. Docker Compose Setup (Optional)
To run everything (Django, React, PostgreSQL 18, and Redis) in containers:
```bash
docker compose up --build
```

---

## 🔑 Demo Login Accounts

Pre-seeded accounts are ready for testing with 1-click login buttons on the `/login` page:

| Role | Email | Password | Responsibilities |
|------|-------|----------|------------------|
| **Super Admin** | `admin@bitemint.local` | `AdminPass123!` | Executive KPIs, Restaurant approvals, Driver verification, Refund claims, PIN codes |
| **Restaurant Owner** | `owner.spice@bitemint.local` | `OwnerPass123!` | Live kitchen order queue, Menu catalog management, In-stock toggle, Sales stats |
| **Delivery Partner** | `driver.raj@bitemint.local` | `DriverPass123!` | Active GPS trip, Pickup confirmation, 4-digit OTP handover, Payout tracking |
| **Customer** | `customer.priya@bitemint.local` | `CustomerPass123!` | Food discovery, Cart with single-restaurant rule, Address book, Mock checkout |

*Tip: For quick delivery completion testing, enter OTP `0000` or the customer's active code.*

---

## 🧪 Automated Testing

Execute the comprehensive automated test suite across all business flows:
```bash
# Run backend pytest suite
python -m pytest backend/tests/
```
All tests verify:
- Registration & JWT Authentication (Flow A)
- Approved Restaurant Discovery & Cuisines (Flow B)
- Single Restaurant Cart Invariant & Conflict Replacement (Flow C)
- Cash on Delivery & Order Lifecycle (Flow D)
- Complete Mock Online Payment Simulation & State Transition (Flow E)
- Delivery Partner Assignment, GPS Location, and OTP Handover (Flow F)
- Cancellation & Refund Adjudication (Flow G)
- Super Admin Dashboard Metrics & Approvals (Flow I)

---

## 📜 Legal & Compliance
- Standard `robots.txt` and compatibility `robot.txt`
- `sitemap.xml` with indexable public routes
- `llms.txt` and `llm.txt` for AI crawler documentation
- Custom Cookie Consent Banner with granular controls (Necessary, Functional, Analytics, Marketing)
- Privacy Policy, Terms & Conditions, and Refund Guidelines
- Right to Erasure / Delete Account workflow with re-authentication and audit preservation.

---

## Assumptions & Architecture Notes
- **Frontend Framework**: The frontend is built with pure, modern React 19 in plain JavaScript (`.jsx` and `.js`), completely free of TypeScript compilation overhead and Redux global state complexity.
- **State Management**: Uses native React context and hooks (`AuthContext`, `CartContext`) with `localStorage` persistence wrapped in robust `try/catch` error boundaries.
- **Brand Identity**: Canonical brand constant `export const BRAND_NAME = "Tiffin";` defined in `src/config/brand.js`.
- **Currency & Taxation**: All pricing is formatted in Indian Rupee (`Intl.NumberFormat('en-IN')`) in `src/lib/money.js` with 5% GST computation for food orders and a free delivery tier on orders ₹500 and above.
- **Backend Compatibility**: 100% of Django REST Framework (DRF) backend endpoints, database models, permissions, and request/response schemas were preserved untouched. All network communication is channeled through a typed JSDoc service layer (`src/services/*`).
- **Design Tokens**: Anti-"AI look" restrained warm editorial palette (Canvas `#FAF8F5`, Surface `#FFFFFF`, Ink `#1E1E24`, Primary `#C0392B`, Tangerine `#E67E22`, Marigold `#D4AC0D`, Teal `#16A085`, Plum Deep `#3A1F3D`, Veg `#2E7D32`, Non-Veg `#8B2E1A`), Google Fonts Zilla Slab (600, 700) and Inter (400, 500, 600), and Lucide icons (`strokeWidth={1.75}`).
- **Responsive Viewports**: Thoroughly verified across desktop (1280px) and compact mobile devices (360px width) with responsive bottom sheets on mobile and centered dialogs on desktop.


