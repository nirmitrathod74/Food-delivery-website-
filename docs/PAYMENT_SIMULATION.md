# BiteMint — Payment & Refund Simulation Specification

## 1. Zero-Cost Payment Architecture
To guarantee zero-cost development without requiring live credit card processing, merchant accounts, or billing credentials, BiteMint implements a modular, pluggable **Payment Provider Adapter Architecture**.

The default provider is `MockPaymentProvider`. A production adapter interface (`RazorpayPaymentProvider`) is scaffolded to demonstrate how production gateways can be plugged in without altering checkout or order state machine logic.

---

## 2. Mock Gateway Flow & User Interface

```
+------------------+         POST /orders/          +--------------------+
| Customer Reviews | -----------------------------> | Backend Creates    |
| Checkout Details |                                | Order & Tx Record  |
+------------------+                                +---------+----------+
                                                              |
                                                    Returns Payment Token
                                                              |
                                                              v
+---------------------------------------------------------------------------------+
|                         BRANDED PAYMENT SIMULATION MODAL                        |
|                                                                                 |
|  [BiteMint Secure Simulation Mode - Zero Real Money Transferred]                |
|  Order ID: BM-20261113-1029   |   Payable Amount: ₹485.00                       |
|                                                                                 |
|  Select Simulated Outcome:                                                      |
|  ( ) Simulate Successful Payment (Card / UPI / NetBanking Authorized)           |
|  ( ) Simulate Payment Failure (Insufficient Funds / Bank Decline)               |
|  ( ) Simulate User Cancellation (Window Dismissed)                              |
|                                                                                 |
|  [ Complete Payment Simulation ]                 [ Cancel & Return to Cart ]    |
+---------------------------------------------------------------------------------+
                                      |
                      POST /payments/mock/complete/
                                      |
                                      v
+---------------------------------------------------------------------------------+
| Backend verifies internal signature & order ownership.                          |
| If SUCCESS:                                                                     |
|   - PaymentTransaction.status = 'SUCCESS'                                       |
|   - Order.payment_status = 'PAID'                                               |
|   - Order.status = 'PLACED' (Transferred to restaurant live feed)               |
| If FAILED:                                                                      |
|   - PaymentTransaction.status = 'FAILED'                                        |
|   - Order remains in 'PENDING_PAYMENT'                                          |
|   - Customer is offered a 1-click retry option                                  |
+---------------------------------------------------------------------------------+
```

---

## 3. Cash on Delivery (COD) Invariant
For COD orders:
1. `Order.payment_method = 'COD'`
2. `Order.payment_status = 'PENDING'` (Crucial: COD is NOT marked paid upon order creation!)
3. The order flows normally through Restaurant preparation and Delivery Partner dispatch.
4. When the delivery partner delivers the package and confirms customer OTP, the partner marks:
   `POST /delivery/assignments/{id}/deliver/` with `cod_collected=True`.
5. Only then does the backend atomically set `Order.payment_status = 'PAID'`.

---

## 4. Refund Simulation Workflow
1. If an order is cancelled or rejected after payment, or if the customer files a post-delivery dispute, a `Refund` record is generated:
   - Initial status: `REQUESTED`
   - Fields: `reason`, `requested_amount`, `customer_id`, `order_id`
2. The refund request appears in the **Super Admin Portal** under `/admin/refunds/`.
3. The administrator reviews the claim and decides to **Approve** or **Reject** with notes.
4. When approved, the backend invokes `MockPaymentProvider.process_refund()`:
   - Sets `approved_amount`
   - Sets `Refund.status = 'PROCESSED'`
   - Appends audit log and notifies the customer.

