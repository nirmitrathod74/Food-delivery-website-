# Delivery Partner Components Specification

This document details the UI components in the BiteMint Delivery Partner module, their props, states, and accessibility considerations.

## 1. Custom Components

### `SlideToConfirm` (`frontend/src/components/delivery/SlideToConfirm.jsx`)
- **Purpose**: Primary outdoor physical action slider preventing accidental taps when confirming critical delivery milestones.
- **Metrics**: 64px height track, 56px handle, 85% drag threshold, auto snap-back on release.
- **Props**:
  - `label`: string displayed in center of track.
  - `onConfirm`: callback triggered when handle crosses 85% threshold.
  - `disabled`: boolean (locks slider with visual opacity).
  - `loading`: boolean (displays spinner).
  - `success`: boolean (locks in confirmed state with checkmark).
- **Accessibility & Touch**:
  - `touch-action: pan-y` ensuring vertical page scrolling remains fluid.
  - `role="slider"`, `aria-valuemin="0"`, `aria-valuemax="100"`, `aria-valuetext="Not confirmed / Confirmed"`.
  - Operable with ArrowRight, End, Enter, and Space keys.
  - Includes visually hidden, focusable `<button>` allowing screen reader users to confirm directly.
  - Triggered with 30ms haptic vibration (`navigator.vibrate(30)`).

### `OfferSheetModal` (`frontend/src/components/delivery/OfferSheetModal.jsx`)
- **Purpose**: Urgent incoming order dispatch bottom sheet / modal.
- **Props**:
  - `offer`: Order offer object (compensation, restaurant name/address, customer area, items count, payment method).
  - `isOpen`: boolean visibility toggle.
  - `onAccept`: callback to claim the offer.
  - `onDecline`: callback to pass on the offer.
  - `countdownSeconds`: default `30`.
- **Features**:
  - Linear countdown timer bar shifting from primary blue to amber at ≤10s and red at ≤5s.
  - Payout block prominently highlighting driver's guaranteed earnings (₹40.00).
  - Full pickup and destination route overview with pickup address and customer locality.

### `ItemsChecklistModal` (`frontend/src/components/delivery/ItemsChecklistModal.jsx`)
- **Purpose**: Physical order verification step required before sliding to confirm food pickup from commercial kitchens.
- **Props**:
  - `orderNumber`: Order reference code.
  - `restaurantName`: Name of the kitchen.
  - `items`: Array of menu items with quantities and prices.
  - `isOpen`: boolean.
  - `onClose`: dismissal callback.
  - `onVerified`: callback unlocking the `SlideToConfirm` pickup slider.
- **Checklist Rules**:
  - Each item must be individually checked.
  - Order short code on packaging must be verified.

### `ReportIssueModal` (`frontend/src/components/delivery/ReportIssueModal.jsx`)
- **Purpose**: Rapid incident and delay reporting from the active delivery screen.
- **Categories**:
  - `ORDER_DELAY_LONG`: Kitchen delay / order not ready.
  - `RESTAURANT_CLOSED`: Merchant closed or unreachable.
  - `CUSTOMER_UNREACHABLE`: Customer phone not answering.
  - `WRONG_DELIVERY_ADDRESS`: Inaccessible or invalid customer drop.
  - `VEHICLE_BREAKDOWN`: Puncture or mechanical failure.
  - `ORDER_SPILL_DAMAGE`: Food packaging spill.
  - `ACCIDENT_EMERGENCY`: Road accident or medical emergency.
  - `OTHER`: General incident.
- **Backend Connection**: Submits to `POST /api/v1/delivery/assignments/<id>/report-issue/` creating an `AuditLog` and notifying dispatch.

### `EarningsBarChart` (`frontend/src/components/delivery/EarningsBarChart.jsx`)
- **Purpose**: Responsive, SVG-rendered 7-day earnings distribution chart.
- **Features**:
  - Clean vector SVG with rounded bar tops and proportional heights.
  - Daily payout labels and hover highlights.
  - Tabular alternative table rendered for screen readers (`<caption>Past 7 days delivery partner earnings</caption>`).

### `ConnectivityBanner` (`frontend/src/components/delivery/ConnectivityBanner.jsx`)
- **Purpose**: Sticky indicator monitoring internet connectivity and browser GPS access.
- **States**:
  - Offline (`navigator.onLine === false`): Red warning bar with `WifiOff` informing driver that offline updates will sync when reconnected.
  - Back online: Green status bar auto-dismissing after 3 seconds.
  - GPS denied / unavailable: Amber banner with instructions to enable location services.

---

## 2. Standard Primitives Used
- `SkeletonLoader`: Used for loading skeletons across all three delivery routes.
- `EmptyState`: Contextual empty views for unassigned state, empty offer feeds, and clean history.
- `ErrorState`: Error views with retry triggers.
