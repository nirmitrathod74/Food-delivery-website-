# Decisions to Confirm with Business / Product Stakeholders

This document tracks items marked `[CONFIRM]` in the specification, along with the sensible defaults implemented.

| Item | Default Implemented | Configuration Location | Business Considerations |
| :--- | :--- | :--- | :--- |
| **Payout Timing & Cycle** | Weekly cycle batched under `PartnerSettlement` (`settlement_type='DELIVERY_PARTNER'`) | `backend/apps/delivery/views.py` | Confirm whether daily instant UPI disbursements should be supported alongside weekly NEFT batches. |
| **Full Drop Address Before Acceptance** | Locality, city, and PIN code shown before acceptance; full street address revealed upon acceptance | `frontend/src/components/delivery/OfferSheetModal.jsx` | Showing locality only protects customer privacy while still informing driver of the travel direction. |
| **Offer Countdown Window** | 30 seconds default countdown | `frontend/src/components/delivery/OfferSheetModal.jsx` | Confirm if 45s is required for high-traffic zones or slower network conditions. |
| **Compensation Rate** | ₹40.00 base payout per completed trip | `settings.DELIVERY_PAYOUT_PER_TRIP` / `DeliveryAssignment.compensation` | Confirm whether dynamic surge distance-based tiering (e.g. +₹10/km beyond 4km) should be activated. |
| **Proof of Delivery** | 4-digit Customer Verification OTP | `backend/apps/delivery/views.py` (`verify_otp`) | Customer sees the 4-digit OTP on `/orders/<id>/tracking` and communicates it upon delivery. |
| **Geofence Warning vs Block** | Warn (allows manual confirm if GPS is inaccurate) | `frontend/src/pages/delivery/DeliveryActiveTripPage.jsx` | Hard blocking on 150m geofence can leave drivers stranded if GPS accuracy drops near high-rises. |
| **Auto-Offline After Lost Heartbeat** | 5 minutes idle threshold | `backend/apps/delivery/views.py` | Prevents ghost dispatch to riders whose devices lost power or connectivity. |
