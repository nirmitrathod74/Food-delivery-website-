import React, { useEffect, useState } from 'react';
import { Navigation, Bike, MapPin, KeyRound, CheckCircle2, Phone, AlertCircle, Loader2 } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { DeliveryAssignment } from '../../types';
import { LeafletMap } from '../../components/maps/LeafletMap';

export const DeliveryActiveTripPage: React.FC = () => {
  const [activeTrip, setActiveTrip] = useState<DeliveryAssignment | null>(null);
  const [loading, setLoading] = useState(true);
  const [otpInput, setOtpInput] = useState('');
  const [actionLoading, setActionLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const fetchActiveTrip = async () => {
    try {
      const res = await axiosClient.get('/delivery/assignments/active/');
      setActiveTrip(res.data.active_assignment || null);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchActiveTrip();
    const timer = setInterval(fetchActiveTrip, 6000);
    return () => clearInterval(timer);
  }, []);

  const handlePickup = async () => {
    if (!activeTrip) return;
    setActionLoading(true);
    try {
      await axiosClient.post(`/delivery/assignments/${activeTrip.id}/pickup/`);
      fetchActiveTrip();
    } catch (err: any) {
      setErrorMsg(err.response?.data?.message || 'Failed to update pickup status.');
    } finally {
      setActionLoading(false);
    }
  };

  const handleCompleteDelivery = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeTrip || !otpInput) return;
    setActionLoading(true);
    setErrorMsg(null);
    try {
      const res = await axiosClient.post(`/delivery/assignments/${activeTrip.id}/deliver/`, {
        otp: otpInput.trim(),
      });
      if (res.data.success) {
        alert('Delivery confirmed! ₹40 payout credited.');
        setActiveTrip(null);
        fetchActiveTrip();
      }
    } catch (err: any) {
      setErrorMsg(err.response?.data?.message || 'Invalid delivery OTP code.');
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="py-12">
        <div className="h-64 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
      </div>
    );
  }

  if (!activeTrip) {
    return (
      <div className="p-8 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 my-8 shadow-soft">
        <div className="w-14 h-14 rounded-2xl bg-brand-mint text-brand-forest mx-auto flex items-center justify-center">
          <Bike className="w-8 h-8" />
        </div>
        <h2 className="font-heading font-extrabold text-xl text-brand-forest dark:text-white">
          No In-Flight Deliveries
        </h2>
        <p className="text-xs text-brand-text-secondary max-w-sm mx-auto">
          You are currently ready for new pickup orders. Open the "Available Offers" tab to view and accept pending trips.
        </p>
      </div>
    );
  }

  const order = activeTrip.order_details;
  const isPickedUp = activeTrip.status === 'PICKED_UP';

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <span className="text-[10px] uppercase font-bold text-brand-green-dark">Active Delivery Job</span>
          <h1 className="font-heading font-extrabold text-2xl text-brand-forest dark:text-white">
            Order #{order?.order_number}
          </h1>
        </div>
        <span className="px-3 py-1 rounded-full text-xs font-bold bg-brand-mint text-brand-forest border border-brand-green/30">
          Payout: ₹40.00
        </span>
      </div>

      {errorMsg && (
        <div className="p-3.5 rounded-2xl bg-red-50 text-red-700 text-xs font-semibold border border-red-200">
          {errorMsg}
        </div>
      )}

      {/* Map View */}
      <LeafletMap
        center={[23.0225, 72.5714]}
        zoom={13}
        markers={[
          { position: [23.0315, 72.5612], title: order?.restaurant?.name || 'Restaurant', iconType: 'restaurant' },
          { position: [23.0285, 72.5284], title: 'Customer Destination', iconType: 'customer' },
        ]}
        className="h-64 w-full rounded-3xl"
      />

      {/* Workflow Execution Card */}
      <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-5 shadow-soft">
        {/* Step 1: Restaurant Pickup */}
        <div className="flex items-start gap-3">
          <div className={`w-8 h-8 rounded-xl flex items-center justify-center flex-shrink-0 ${isPickedUp ? 'bg-emerald-100 text-emerald-800' : 'bg-brand-mint text-brand-forest'}`}>
            <MapPin className="w-4 h-4" />
          </div>
          <div className="flex-1">
            <span className="text-[10px] uppercase font-bold text-brand-text-secondary">Step 1: Pickup Food</span>
            <h4 className="font-heading font-bold text-sm text-brand-forest dark:text-white">
              {order?.restaurant?.name}
            </h4>
            <p className="text-xs text-brand-text-secondary">{order?.restaurant?.address}, {order?.restaurant?.city}</p>
          </div>
        </div>

        {/* Pickup Action */}
        {!isPickedUp ? (
          <button
            onClick={handlePickup}
            disabled={actionLoading}
            className="w-full py-3.5 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft transition-all"
          >
            {actionLoading ? 'Updating...' : 'Confirm Food Picked Up'}
          </button>
        ) : (
          <div className="p-3 rounded-2xl bg-emerald-50 text-emerald-800 text-xs font-semibold flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4" />
            <span>Food package securely picked up from restaurant kitchen.</span>
          </div>
        )}

        {/* Step 2: Customer Handover with OTP */}
        <div className="pt-4 border-t border-brand-border flex items-start gap-3">
          <div className="w-8 h-8 rounded-xl bg-brand-mint text-brand-forest flex items-center justify-center flex-shrink-0">
            <Navigation className="w-4 h-4" />
          </div>
          <div className="flex-1">
            <span className="text-[10px] uppercase font-bold text-brand-text-secondary">Step 2: Customer Handover</span>
            <h4 className="font-heading font-bold text-sm text-brand-forest dark:text-white">
              {order?.address_snapshot?.receiver_name}
            </h4>
            <p className="text-xs text-brand-text-secondary">
              {order?.address_snapshot?.address_line}, {order?.address_snapshot?.city} ({order?.address_snapshot?.postal_code})
            </p>
          </div>
        </div>

        {isPickedUp && (
          <form onSubmit={handleCompleteDelivery} className="p-4 rounded-2xl bg-brand-bg dark:bg-dark-surface space-y-3">
            <div className="flex items-center gap-2">
              <KeyRound className="w-4 h-4 text-brand-green-dark" />
              <label className="text-xs font-bold text-brand-forest dark:text-white">
                Enter 4-Digit Customer Verification OTP:
              </label>
            </div>
            <p className="text-[11px] text-brand-text-secondary">
              Ask customer for their delivery verification code (Test code: 0000).
            </p>
            <div className="flex gap-2">
              <input
                type="text"
                maxLength={4}
                required
                placeholder="4-digit OTP"
                value={otpInput}
                onChange={(e) => setOtpInput(e.target.value)}
                className="flex-1 p-2.5 rounded-xl border border-brand-border text-center font-mono font-bold tracking-widest text-base"
              />
              <button
                type="submit"
                disabled={actionLoading}
                className="py-2.5 px-6 rounded-xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-bold text-xs uppercase tracking-wider shadow-soft"
              >
                {actionLoading ? 'Verifying...' : 'Complete Delivery'}
              </button>
            </div>
          </form>
        )}
      </div>
    </div>
  );
};
