# Delivery Partner State Machines

## 1. Availability State Machine
```mermaid
stateDiagram-v2
    [*] --> OFFLINE
    OFFLINE --> ONLINE: Go Online (Pre-flight checks passed)
    ONLINE --> OFFLINE: Go Offline (No active delivery)
    ONLINE --> BUSY: Accept Delivery Offer
    BUSY --> ONLINE: Complete Delivery (DELIVERED)
    ONLINE --> OFFLINE: Auto-offline (Lost connection timeout)
```

## 2. Offer Acceptance & Dispatch State Machine
```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> OFFERED: Order READY_FOR_PICKUP (Timer: 30s)
    OFFERED --> ACCEPTED: Accept Offer (Atomic select_for_update)
    OFFERED --> REJECTED: Decline Offer
    OFFERED --> EXPIRED: 30s Timer Expires
    OFFERED --> TAKEN: Another Partner Claims (HTTP 409)
```

## 3. Delivery Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> ACCEPTED
    ACCEPTED --> ARRIVED_AT_RESTAURANT: Slide to Mark Arrived
    ARRIVED_AT_RESTAURANT --> PICKED_UP: Verify Items Checklist + Slide Pickup
    PICKED_UP --> OUT_FOR_DELIVERY: Auto Order Transition
    OUT_FOR_DELIVERY --> ARRIVED_AT_CUSTOMER: Slide to Mark Arrived
    ARRIVED_AT_CUSTOMER --> DELIVERED: Verify 4-Digit OTP + COD Cash Check
    DELIVERED --> [*]: Payout Credited to Settlement
```

## 4. Connectivity & Sync Machine
```mermaid
stateDiagram-v2
    [*] --> ONLINE_OK
    ONLINE_OK --> DEGRADED: Latency > 3s
    ONLINE_OK --> OFFLINE: navigator.onLine is False
    OFFLINE --> RECONNECTING: Network Restored
    RECONNECTING --> SYNCING: Replay Queued Mutations
    SYNCING --> ONLINE_OK: Reconciled with Server
```
