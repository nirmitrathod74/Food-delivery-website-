# BiteMint — 20-Phase Implementation Plan

This implementation plan outlines the systematic, phased delivery of the complete multi-restaurant food delivery platform.

---

## Phase Matrix

| Phase | Title | Scope & Objectives | Key Deliverables |
|-------|-------|-------------------|------------------|
| **Phase 1** | Workspace & Architecture | Repository hygiene, documentation, environment configuration | PRD, Architecture, DB schema, API spec, .env.example |
| **Phase 2** | Project Docs & Blueprints | Detailed plans for Testing, Maps, and Payment Simulation | MAP_INTEGRATION.md, PAYMENT_SIMULATION.md, TESTING_PLAN.md |
| **Phase 3** | Django Backend & DB Core | Custom User, UUID PKs, Settings, DB Migrations | Django project structure, `accounts` models, PostgreSQL setup |
| **Phase 4** | Authentication & RBAC | JWT SimpleJWT, role permissions, registration, email verify | Auth endpoints, `IsCustomer`, `IsRestaurantOwner`, etc. |
| **Phase 5** | Restaurant Domain | Restaurant onboarding, approval, operating hours, cuisines | `restaurants` app, models, serializers, admin approval APIs |
| **Phase 6** | Menu Management Domain | Food items, categories, dietary flags, price constraints | `menu` app, CRUD APIs, image storage adapter |
| **Phase 7** | Frontend Setup & Design System | Vite + React + TS + Tailwind + Sauce Labs tokens | UI component library (Buttons, Badges, Modals, Nav, Footer) |
| **Phase 8** | Customer Discovery & Web | Homepage, Restaurants, Menu, Search, Category filter | Product listing, Restaurant detail, Debounced search |
| **Phase 9** | Cart & Single-Restaurant Rule | Strict cart enforcement, conflict modal, price calculation | `cart` app, backend total calculations, Cart page |
| **Phase 10** | Indian Address & Serviceability | 6-digit PIN validation, serviceable PINs, Leaflet picker | Address book, PIN serviceability endpoint, Map marker picker |
| **Phase 11** | Order State Machine | Atomic checkout, Order, OrderItem snapshots, transitions | `orders` app, state machine transitions, cancellation |
| **Phase 12** | Mock Payment & Refund Gateway | Simulated online payment screen, COD, refund flow | `payments` app, MockPaymentProvider, refund claims |
| **Phase 13** | Restaurant Owner Dashboard | Live order processing, menu management, sales reports | `/restaurant/*` dashboard routes, order actions |
| **Phase 14** | Delivery Partner Dashboard | Verification, active assignments, OTP verification | `/delivery/*` dashboard routes, accept/pickup/deliver |
| **Phase 15** | Free Maps, Geocoding & Routing | Leaflet, OSM tiles, Photon geocoding, OSRM routing | Draggable marker, route calculation, Haversine fallback |
| **Phase 16** | Super Admin Dashboard | Approvals, orders, revenue KPIs, PIN & coupon management | `/admin/*` dashboard routes, charts, audit logs |
| **Phase 17** | Real-Time Events & WebSockets | Django Channels, Redis layer, fallback polling | Live order updates, driver location broadcast |
| **Phase 18** | Governance, Cookies & Legal | Cookie consent banner, Dark/Light mode, Terms, Privacy | Cookie banner, theme provider, legal and refund policies |
| **Phase 19** | SEO, Manifest, Sitemap & Social | sitemap.xml, robots.txt, llms.txt, favicon, OG cards | Public SEO files, brand SVGs, meta tags |
| **Phase 20** | Verification & Automated Testing | Backend pytest, API test flows A-L, E2E tests | 100% passing tests, seeding script, Docker compose |

---

## Phase Execution Protocol
For every phase:
1. Implement the specified models, views, services, or UI components.
2. Apply database migrations and verify schema constraints.
3. Execute automated test suites for the domain.
4. Verify responsiveness and error envelopes.
5. Provide a transparent status report with executed tests, created files, and next steps.

