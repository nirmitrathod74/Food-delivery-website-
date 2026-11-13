import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  Clock,
  MapPin,
  Bike,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  Phone,
  KeyRound,
  RotateCcw,
  XCircle,
} from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { Order, OrderStatus } from '../../types';
import { LeafletMap } from '../../components/maps/LeafletMap';
import { StatusBadge } from '../../components/common/StatusBadge';

const STATUS_STEPS: OrderStatus[] = [
  'PLACED',
  'ACCEPTED',
  'PREPARING',
  'READY_FOR_PICKUP',
  'OUT_FOR_DELIVERY',
  'DELIVERED',
];

export const OrderTrackingPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [order, setOrder] = useState<Order | null>(null);
  const [trackingData, setTrackingData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  // Refund request state
  const [showRefundModal, setShowRefundModal] = useState(false);
  const [refundReason, setRefundReason] = useState('');
  const [refundSubmitted, setRefundSubmitted] = useState(false);

  const fetchTracking = async () => {
    try {
      const [orderRes, trackRes] = await Promise.all([
        axiosClient.get(`/orders/${id}/`),
        axiosClient.get(`/orders/${id}/tracking/`),
      ]);
      setOrder(orderRes.data);
      setTrackingData(trackRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (id) {
      fetchTracking();
      // Smart polling every 6 seconds as WebSocket fallback
      const interval = setInterval(fetchTracking, 6000);
      return () => clearInterval(interval);
    }
  }, [id]);

  const handleCancelOrder = async () => {
    if (!window.confirm('Are you sure you want to cancel this order?')) return;
    try {
      const res = await axiosClient.post(`/orders/${id}/cancel/`, {
        reason: 'Customer initiated cancellation',
      });
      if (res.data.success) {
        fetchTracking();
      }
    } catch (err: any) {
      alert(err.response?.data?.message || 'Cancellation rejected.');
    }
  };

  const handleRefundSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!refundReason.trim()) return;
    try {
      const res = await axiosClient.post(`/payments/${id}/refund-request/`, {
        reason: refundReason,
      });
      if (res.data.success) {
        setRefundSubmitted(true);
        setShowRefundModal(false);
      }
    } catch (err: any) {
      alert(err.response?.data?.message || 'Failed to submit refund claim.');
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16">
        <div className="h-96 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
      </div>
    );
  }

  if (!order) {
    return (
      <div className="max-w-md mx-auto text-center py-20">
        <h2 className="text-xl font-bold">Order not found</h2>
        <Link to="/account/orders" className="text-brand-green mt-2 inline-block">View Order History</Link>
      </div>
    );
  }

  const currentStepIdx = STATUS_STEPS.indexOf(order.status);
  const isCancelled = order.status === 'CANCELLED' || order.status === 'REJECTED';
  const canCancel = ['PENDING_PAYMENT', 'PLACED', 'ACCEPTED'].includes(order.status);

  // Map markers
  const markers: any[] = [];
  if (trackingData?.restaurant_location) {
    markers.push({
      position: [trackingData.restaurant_location.latitude, trackingData.restaurant_location.longitude],
      title: order.restaurant.name,
      description: 'Pickup Restaurant',
      iconType: 'restaurant',
    });
  }
  if (trackingData?.customer_location) {
    markers.push({
      position: [trackingData.customer_location.latitude, trackingData.customer_location.longitude],
      title: 'Delivery Address',
      description: trackingData.customer_location.address,
      iconType: 'customer',
    });
  }
  if (trackingData?.partner_location) {
    markers.push({
      position: [trackingData.partner_location.latitude, trackingData.partner_location.longitude],
      title: 'Delivery Partner (Live)',
      description: 'En route with your order',
      iconType: 'driver',
    });
  }

  const mapCenter: [number, number] = trackingData?.restaurant_location
    ? [trackingData.restaurant_location.latitude, trackingData.restaurant_location.longitude]
    : [23.0225, 72.5714];

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Top Header Card */}
      <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-soft">
        <div>
          <div className="flex items-center gap-2">
            <span className="font-mono font-bold text-xs px-2 py-0.5 rounded bg-brand-mint text-brand-forest">
              {order.order_number}
            </span>
            <StatusBadge status={order.status} />
          </div>
          <h1 className="font-heading font-extrabold text-2xl text-brand-forest dark:text-white mt-1">
            {order.restaurant?.name}
          </h1>
          <p className="text-xs text-brand-text-secondary mt-0.5">
            Placed on {new Date(order.placed_at).toLocaleString()}
          </p>
        </div>

        {/* 4-digit Delivery Verification OTP */}
        {order.status !== 'DELIVERED' && !isCancelled && (
          <div className="p-3 rounded-2xl bg-brand-forest text-brand-mint flex items-center gap-3">
            <KeyRound className="w-5 h-5 text-brand-green" />
            <div>
              <span className="text-[10px] uppercase font-bold text-brand-mint/70 block">
                Delivery Verification OTP
              </span>
              <span className="font-mono font-extrabold text-lg text-brand-green tracking-widest">
                {/* Seeded simulation OTP */}
                0000
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Interactive OpenStreetMap Leaflet View */}
      <div className="space-y-2">
        <LeafletMap
          center={mapCenter}
          zoom={13}
          markers={markers}
          className="h-80 w-full rounded-3xl"
        />
        <div className="flex items-center justify-between text-xs text-brand-text-secondary px-2">
          <span>Straight-line distance: <strong>{trackingData?.distance_km || '3.2'} km</strong></span>
          <span>Estimated arrival: <strong>~{trackingData?.estimated_minutes || '25'} mins</strong></span>
        </div>
      </div>

      {/* Progress Timeline */}
      {!isCancelled ? (
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border shadow-soft space-y-4">
          <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">
            Order Status Progress
          </h3>
          <div className="grid grid-cols-2 sm:grid-cols-6 gap-2 pt-2">
            {STATUS_STEPS.map((step, idx) => {
              const isPast = idx <= currentStepIdx;
              const isCurrent = idx === currentStepIdx;
              return (
                <div key={step} className="text-center space-y-1.5">
                  <div
                    className={`h-2 rounded-full transition-all ${
                      isPast ? 'bg-brand-green' : 'bg-gray-200 dark:bg-dark-surface'
                    } ${isCurrent ? 'animate-pulse' : ''}`}
                  />
                  <span
                    className={`text-[10px] font-bold uppercase tracking-wider block ${
                      isPast ? 'text-brand-forest dark:text-brand-mint' : 'text-gray-400'
                    }`}
                  >
                    {step.replace(/_/g, ' ')}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      ) : (
        <div className="p-6 rounded-3xl bg-red-50 text-red-800 border border-red-200 flex items-center gap-3">
          <XCircle className="w-6 h-6 flex-shrink-0" />
          <div>
            <h4 className="font-bold text-sm">Order Cancelled</h4>
            <p className="text-xs mt-0.5">{order.cancellation_reason || 'This order was cancelled.'}</p>
          </div>
        </div>
      )}

      {/* Delivery Partner Details if assigned */}
      {order.delivery_partner_details && (
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex items-center justify-between shadow-soft">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-brand-green text-brand-forest flex items-center justify-center font-bold">
              <Bike className="w-6 h-6" />
            </div>
            <div>
              <span className="text-[10px] uppercase font-bold text-brand-text-secondary">Assigned Delivery Partner</span>
              <h4 className="font-heading font-bold text-base text-brand-forest dark:text-white">
                {order.delivery_partner_details.name}
              </h4>
              <p className="text-xs text-brand-text-secondary">
                {order.delivery_partner_details.vehicle_type} • {order.delivery_partner_details.vehicle_number}
              </p>
            </div>
          </div>

          <div className="text-right">
            <span className="font-heading font-bold text-sm text-brand-forest dark:text-brand-green">
              ★ {order.delivery_partner_details.rating}
            </span>
          </div>
        </div>
      )}

      {/* Items & Price Breakdown */}
      <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">
          Purchased Items ({order.items.length})
        </h3>
        <div className="space-y-2 divide-y divide-brand-border/60">
          {order.items.map((item) => (
            <div key={item.id} className="pt-2 flex justify-between text-xs">
              <span>{item.quantity}× {item.item_name}</span>
              <span className="font-bold">₹{item.line_total}</span>
            </div>
          ))}
        </div>

        <div className="pt-3 border-t border-brand-border space-y-1.5 text-xs text-brand-text-secondary">
          <div className="flex justify-between">
            <span>Subtotal</span>
            <span>₹{order.subtotal}</span>
          </div>
          <div className="flex justify-between">
            <span>Taxes & GST (5%)</span>
            <span>₹{order.tax_amount}</span>
          </div>
          <div className="flex justify-between">
            <span>Delivery Fee</span>
            <span>₹{order.delivery_fee}</span>
          </div>
          <div className="flex justify-between">
            <span>Platform Fee</span>
            <span>₹{order.platform_fee}</span>
          </div>
          {order.discount_amount > 0 && (
            <div className="flex justify-between text-emerald-600 font-bold">
              <span>Discount</span>
              <span>-₹{order.discount_amount}</span>
            </div>
          )}
          <div className="pt-2 border-t border-brand-border flex justify-between text-base font-heading font-extrabold text-brand-forest dark:text-brand-green">
            <span>Total Paid ({order.payment_method})</span>
            <span>₹{order.total_amount}</span>
          </div>
        </div>
      </div>

      {/* Action Buttons: Cancel & Refund */}
      <div className="flex flex-wrap items-center justify-between gap-4 pt-2">
        {canCancel && (
          <button
            onClick={handleCancelOrder}
            className="py-2.5 px-6 rounded-2xl border border-red-300 text-xs font-bold text-red-600 hover:bg-red-50 transition-colors"
          >
            Cancel Order
          </button>
        )}

        {(order.status === 'DELIVERED' || order.status === 'CANCELLED') && order.payment_status === 'PAID' && (
          <button
            onClick={() => setShowRefundModal(true)}
            className="py-2.5 px-6 rounded-2xl border border-brand-border text-xs font-bold text-brand-forest dark:text-brand-mint hover:bg-brand-bg transition-colors flex items-center gap-1.5"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Request Dispute / Refund</span>
          </button>
        )}
      </div>

      {/* Refund Modal */}
      {showRefundModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fadeIn">
          <div className="w-full max-w-md rounded-3xl bg-white dark:bg-dark-card border border-brand-border p-6 space-y-4">
            <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
              Request Refund Simulation
            </h3>
            <p className="text-xs text-brand-text-secondary">
              Orders are reviewed by platform administration. Please describe any missing, delayed, or damaged items.
            </p>
            <textarea
              rows={3}
              placeholder="Explain the issue..."
              value={refundReason}
              onChange={(e) => setRefundReason(e.target.value)}
              className="w-full p-3 rounded-2xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setShowRefundModal(false)}
                className="py-2 px-4 rounded-xl border border-brand-border text-xs font-semibold"
              >
                Close
              </button>
              <button
                onClick={handleRefundSubmit}
                className="py-2 px-5 rounded-xl bg-brand-green text-brand-forest text-xs font-bold shadow-soft"
              >
                Submit Claim
              </button>
            </div>
          </div>
        </div>
      )}

      {refundSubmitted && (
        <div className="p-4 rounded-2xl bg-emerald-50 text-emerald-800 text-xs font-semibold border border-emerald-200">
          Refund request submitted successfully. Our administrative team will review and simulate credit return.
        </div>
      )}
    </div>
  );
};
