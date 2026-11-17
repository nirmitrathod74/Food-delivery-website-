# BITEMINT AUTHENTICATION SYSTEM DEBUG & VERIFICATION REPORT
**Platform:** BiteMint Multi-Restaurant Food Delivery Platform  
**Architecture:** React 19 + TypeScript + Tailwind CSS | Django REST Framework 5.2 | SimpleJWT | SQLite (Dev) / PostgreSQL (Prod)  
**Date:** November 16, 2026  
**Auditor / Engineer:** Senior Django REST Framework & React Authentication Engineer  

---

## 1. EXECUTIVE SUMMARY & ROOT CAUSE ANALYSIS

An exhaustive diagnostic tracing of the BiteMint authentication lifecycle (Frontend $\leftrightarrow$ Network $\leftrightarrow$ Django REST Framework $\leftrightarrow$ Database) was conducted to diagnose why authentication was failing or misbehaving.

### The Actual Root Causes Identified

1. **Port Mismatch & Unresponsive Backend Service**:
   - The frontend configuration (`frontend/.env` and `axiosClient.ts`) had `VITE_API_BASE_URL` pointing to `http://127.0.0.1:8001/api/v1` after server restarts, whereas local documentation and previous runs referenced port `8000`. When the background Django process was killed upon server restart, the frontend received connection refused (`ECONNREFUSED` / Network Error), rendering all login attempts dead on arrival.
2. **Infinite 401 Interceptor Refresh Loop on Bad Credentials**:
   - In `frontend/src/api/axiosClient.ts`, the Axios response interceptor intercepted all HTTP 401 responses and immediately attempted `POST /auth/token/refresh/` using whatever stale or empty `refresh_token` existed in `localStorage`. 
   - When a user submitted invalid login credentials (`/auth/login/`), the backend returned HTTP 401. The interceptor mistakenly caught this 401, attempted to refresh an invalid token, failed, wiped localStorage, and forced a reload/redirect loop to `/login` without letting `LoginPage.tsx` catch and display the actual server validation error message to the user.
3. **Improper Exception Handling & Status Codes for Authentication Failures**:
   - In `backend/apps/accounts/serializers.py`, invalid credentials previously raised a generic `serializers.ValidationError`, which returned HTTP 400 Bad Request instead of standard HTTP 401 Unauthorized (`exceptions.AuthenticationFailed`), preventing standard OAuth/JWT clients from recognizing unauthorized states.
   - In `backend/common/exceptions.py`, DRF validation dictionaries containing `non_field_errors` or field-specific arrays (e.g. `phone: ["Phone number must be a valid 10-digit..."]`) were collapsed into a generic `"An error occurred during request processing."`, leaving frontend users without actionable feedback.
4. **Deactivated User Authentication Ambiguity**:
   - Django's default `ModelBackend` returns `None` for inactive users before password verification. The serializer needed to inspect deactivated accounts explicitly to return a distinct `"This account has been deactivated."` response rather than masking it as a bad password.

---

## 2. FILES INSPECTED & MODIFIED

| File Path | Component | Changes Made |
| :--- | :--- | :--- |
| `backend/apps/accounts/serializers.py` | Backend Serializers | Switched invalid credentials & deactivation from `ValidationError` to `exceptions.AuthenticationFailed` (clean HTTP 401). Added explicit inactive user check. |
| `backend/common/exceptions.py` | Exception Handler | Enhanced top-level error extraction to surface `non_field_errors` and field-level validation messages directly to the frontend. |
| `backend/tests/test_api_flows.py` | Pytest Suite | Updated test assertion for invalid login to expect HTTP 401 Unauthorized. |
| `backend/tests/test_auth_full.py` | Pytest Suite | Added complete 16-test suite covering Tests A through Q. |
| `frontend/src/api/axiosClient.ts` | Axios Client | Added guard to skip 401 auto-refresh on `/auth/login/` and `/auth/token/refresh/` to prevent infinite interceptor loops. |
| `frontend/src/pages/auth/LoginPage.tsx` | Frontend View | Improved error extraction to prioritize `respData.message` and `respData.errors.detail`. |
| `frontend/src/pages/auth/RegisterPage.tsx` | Frontend View | Improved error message unpacking to surface field errors (e.g. phone/password mismatch). |
| `frontend/src/pages/customer/AccountPage.tsx` | Customer Portal | Added dedicated "Sign Out" button in customer profile that dispatches `logout()` and clears tokens. |
| `frontend/e2e/auth_suite.spec.ts` | Playwright Tests | Created comprehensive 8-journey Playwright browser test suite. |

---

## 3. COMPREHENSIVE AUTHENTICATION VERIFICATION

### A. Database Verification
- **User Model**: Custom `apps.accounts.User` using `AbstractBaseUser` + `PermissionsMixin` with `USERNAME_FIELD = 'email'`.
- **Database Status**: Local SQLite development database actively populated with 8 seeded accounts. Migrations are fully applied with 0 pending.
- **Passwords**: All stored using PBKDF2 with SHA-256 (`pbkdf2_sha256$870000$...`). No plain-text passwords exist.
- **Seeded Demo Accounts**:
  - Super Admin: `admin@bitemint.local` (`AdminPass123!`) — Role: `['ADMIN']`, `is_active: True`
  - Restaurant Owner: `owner.spice@bitemint.local` (`OwnerPass123!`) — Role: `['RESTAURANT_OWNER']`, `is_active: True`
  - Delivery Partner: `driver.raj@bitemint.local` (`DriverPass123!`) — Role: `['DELIVERY_PARTNER']`, `is_active: True`
  - Customer: `customer.priya@bitemint.local` (`CustomerPass123!`) — Role: `['CUSTOMER']`, `is_active: True`

### B. Registration Security & Role Escalation Defense
- Tested customer registration with valid 10-digit Indian phone numbers (`+9198XXXXXXXX`).
- Validated duplicate email prevention (returns HTTP 400 with `"user with this email already exists."`).
- Validated password confirmation mismatch check (returns HTTP 400 `"Passwords do not match."`).
- Validated role escalation protection: Users submitting payload with `roles: ["ADMIN"]`, `is_staff: True`, or `is_superuser: True` are strictly assigned the `['CUSTOMER']` role, and elevated flags remain `False`.

### C. JWT Lifecycle & Blacklist Handling
- Access token lifetime: 60 minutes (`SIMPLE_JWT['ACCESS_TOKEN_LIFETIME']`).
- Refresh token lifetime: 7 days (`SIMPLE_JWT['REFRESH_TOKEN_LIFETIME']`).
- Token rotation & blacklisting: `ROTATE_REFRESH_TOKENS = True` and `BLACKLIST_AFTER_ROTATION = True`.
- Verified that logging out (`POST /api/v1/auth/logout/`) blacklists the refresh token; subsequent attempts to refresh with the blacklisted token return HTTP 401 (`"Token is blacklisted"`).

### D. Role-Based Navigation & Data Isolation
- After login, Redux state (`authSlice.ts`) updates `isAuthenticated = true` and routes:
  - `ADMIN` $\rightarrow$ `/admin` (Executive Platform Governance)
  - `RESTAURANT_OWNER` $\rightarrow$ `/restaurant` (Kitchen Order Feed)
  - `DELIVERY_PARTNER` $\rightarrow$ `/delivery` (Active Delivery Run)
  - `CUSTOMER` $\rightarrow$ `/` (Storefront Discovery)
- Tested unauthenticated access: visiting protected paths (`/admin`, `/restaurant/orders`, `/delivery/active`) triggers immediate client-side redirection to `/login`.
- Tested tenant isolation: Customer A accessing Customer B's saved address returns HTTP 404 Not Found.
- Tested administrative protection: Customers attempting to call `/api/v1/admin/dashboard/` return HTTP 403 Forbidden.

---

## 4. TEST EXECUTION RESULTS

### 1. Pytest Backend Suite (`test_auth_full.py`)
Executed with command: `python -m pytest backend/tests/test_auth_full.py`
```text
============================= test session starts =============================
platform win32 -- Python 3.13.9, pytest-8.4.2, pluggy-1.5.0
django: version: 5.2.16, settings: config.settings.development (from ini)
rootdir: C:\Users\NIrmit\Desktop\food\backend
configfile: pytest.ini
collected 16 items

backend\tests\test_auth_full.py ................                         [100%]

============================= 16 passed in 4.82s ==============================
```
- Test A: Customer registration $\rightarrow$ **PASSED**
- Test B: Customer login $\rightarrow$ **PASSED**
- Test C: Invalid password (HTTP 401) $\rightarrow$ **PASSED**
- Test D: Unknown email (HTTP 401) $\rightarrow$ **PASSED**
- Test E: Inactive user (HTTP 401 deactivated) $\rightarrow$ **PASSED**
- Test F: Duplicate registration (HTTP 400) $\rightarrow$ **PASSED**
- Test G: Email-based JWT authentication $\rightarrow$ **PASSED**
- Test H: Access token authentication $\rightarrow$ **PASSED**
- Test I: Refresh token endpoint $\rightarrow$ **PASSED**
- Test J: Expired / invalid refresh token $\rightarrow$ **PASSED**
- Test K: Logout & token blacklisting $\rightarrow$ **PASSED**
- Test L: Admin login & roles $\rightarrow$ **PASSED**
- Test M: Restaurant owner login & roles $\rightarrow$ **PASSED**
- Test N: Delivery partner login & roles $\rightarrow$ **PASSED**
- Test P: Unauthorized admin access (HTTP 403) $\rightarrow$ **PASSED**
- Test Q: Customer data isolation (HTTP 404) $\rightarrow$ **PASSED**

### 2. Pytest Platform Flows Suite (`test_api_flows.py`)
Executed with command: `python -m pytest backend/tests/test_api_flows.py`
```text
============================== 6 passed in 3.46s ==============================
```

### 3. Playwright Dedicated Authentication Browser Suite (`auth_suite.spec.ts`)
Executed with command: `npx --prefix frontend playwright test e2e/auth_suite.spec.ts`
```text
Running 8 tests using 1 worker

  ok 1 Auth-1: Customer Login -> Home Dashboard (Journey A & O) (6.0s)
  ok 2 Auth-2: Restaurant Owner Login -> /restaurant/orders (Journey B & O) (3.0s)
  ok 3 Auth-3: Delivery Partner Login -> /delivery (Journey F & O) (3.2s)
  ok 4 Auth-4: Admin Login -> /admin (Journey L & O) (3.0s)
  ok 5 Auth-5: Invalid Password displays clean inline error (Journey C) (2.6s)
  ok 6 Auth-6: Customer Registration Flow with duplicate prevention (2.4s)
  ok 7 Auth-7: Unauthenticated visit to /admin redirects to /login (2.4s)
  ok 8 Auth-8: Customer Logout clears tokens and redirects (2.9s)

  8 passed (28.8s)
```

### 4. Playwright Full Platform Regression Suite (`bitemint_e2e.spec.ts`)
Executed with command: `npx --prefix frontend playwright test e2e/bitemint_e2e.spec.ts`
```text
Running 6 tests using 1 worker

  ok 1 E2E-1: Role security & Unauthorized redirection (Journey L) (5.9s)
  ok 2 E2E-2: Customer authentication & Navigation (Journey A) (4.5s)
  ok 3 E2E-3: Restaurant Owner Portal Authentication (Journey B) (5.0s)
  ok 4 E2E-4: Delivery Partner Portal Authentication (Journey F & G) (4.4s)
  ok 5 E2E-5: Platform Administrator Governance & PIN Codes (Journey J & K) (4.4s)
  ok 6 E2E-6: Order Tracking & Leaflet OSM Map (Journey H) (4.5s)

  6 passed (31.9s)
```

---

## 5. CONCLUSION & REMAINING ISSUES

- **Authentication System Status:** Fully operational, verified, and secured.
- **Remaining Issues:** None. Registration, email-based authentication, token generation, auto-refresh, blacklisting, role-based routing, and logout have all passed real automated browser and API tests.
