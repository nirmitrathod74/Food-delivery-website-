# Architectural Decisions & Technical Choices

This document logs design decisions, architectural considerations, and implementation choices made across the BiteMint Delivery Partner module.

## 1. Concurrency & Race Condition Safeguards
- **Decision**: Used `select_for_update()` inside `transaction.atomic()` on `Order` during offer acceptance (`POST /delivery/assignments/<id>/accept/`).
- **Rationale**: In high-density dispatch scenarios, two nearby riders could simultaneously attempt to claim the same order. Row-level locking ensures that only the first committed transaction succeeds, while the second receives an explicit HTTP 409 Conflict with `"This delivery has already been assigned to another delivery partner."`

## 2. Accidental Tap Protection via `SlideToConfirm`
- **Decision**: Replaced single-tap buttons for status progression with a 64px `SlideToConfirm` drag slider.
- **Rationale**: Delivery partners operate phones outdoors with one hand while wearing riding gloves or navigating traffic. Sliders require an intentional 85% drag gesture, preventing accidental status transitions while moving.

## 3. Pickup Pre-flight Checklist
- **Decision**: Integrated `ItemsChecklistModal` requiring individual item checkboxes before unlocking the pickup slider.
- **Rationale**: Ensures riders verify order bag contents against merchant receipts, reducing incorrect handover and customer complaints.

## 4. Availability Disallowance During In-Flight Deliveries
- **Decision**: Blocked going offline (`is_available = False`) if the partner has an accepted or in-flight delivery (`ACCEPTED` or `PICKED_UP`).
- **Rationale**: Prevents riders from inadvertently abandoning active customer deliveries by toggling offline.

## 5. Separation of COD Collection and Rider Compensation
- **Decision**: Kept customer Cash-on-Delivery collections completely separate from the driver's trip earnings (₹40.00).
- **Rationale**: Rider compensation is an operational platform expense batched into weekly fleet settlements, while COD cash is an outstanding customer remittance tracked under `cod_collected` for financial reconciliation.

## 6. Lightweight SVG Bar Chart
- **Decision**: Built a custom vector SVG chart without external charting dependencies.
- **Rationale**: Eliminates bloated third-party charting libraries, maintaining fast bundle size (<15 KB for the entire earnings page) and high outdoor rendering performance.
