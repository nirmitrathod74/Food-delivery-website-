import React, { useEffect, useState } from 'react';
import { DollarSign, Award, CheckCircle2, History } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { DeliveryAssignment } from '../../types';

export const DeliveryEarningsPage: React.FC = () => {
  const [earningsData, setEarningsData] = useState<{ total_earnings: number; total_trips: number; rate_per_trip: number } | null>(null);
  const [history, setHistory] = useState<DeliveryAssignment[]>([]);

  useEffect(() => {
    axiosClient.get('/delivery/earnings/').then((res) => {
      setEarningsData(res.data);
    }).catch(console.error);

    axiosClient.get('/delivery/history/').then((res) => {
      setHistory(res.data.results || res.data || []);
    }).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Rider Earnings & Trip History
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Track completed deliveries, payouts, and customer ratings
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-1 shadow-soft">
          <span className="text-xs font-semibold text-brand-text-secondary">Total Payout</span>
          <div className="font-heading font-black text-3xl text-brand-forest dark:text-brand-green">
            ₹{earningsData?.total_earnings || 0}
          </div>
          <span className="text-[11px] text-emerald-600 font-semibold">Direct bank transfer</span>
        </div>

        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-1 shadow-soft">
          <span className="text-xs font-semibold text-brand-text-secondary">Completed Trips</span>
          <div className="font-heading font-black text-3xl text-brand-forest dark:text-white">
            {earningsData?.total_trips || 0}
          </div>
          <span className="text-[11px] text-brand-text-secondary">Doorstep handovers</span>
        </div>

        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-1 shadow-soft">
          <span className="text-xs font-semibold text-brand-text-secondary">Rate per Delivery</span>
          <div className="font-heading font-black text-3xl text-brand-green-dark">
            ₹{earningsData?.rate_per_trip || 40}
          </div>
          <span className="text-[11px] text-brand-text-secondary">Guaranteed base fare</span>
        </div>
      </div>

      <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">
          Completed Trips Archive ({history.length})
        </h3>
        {history.length > 0 ? (
          <div className="divide-y divide-brand-border/60">
            {history.map((trip) => (
              <div key={trip.id} className="py-3 flex justify-between items-center text-xs">
                <div>
                  <span className="font-mono font-bold">{trip.order_details?.order_number}</span>
                  <p className="text-brand-text-secondary">
                    {trip.order_details?.restaurant?.name} → {trip.order_details?.address_snapshot?.city}
                  </p>
                </div>
                <div className="text-right">
                  <span className="font-bold text-brand-green-dark">+₹40.00</span>
                  <span className="block text-[10px] text-brand-text-secondary">
                    {trip.delivered_at ? new Date(trip.delivered_at).toLocaleDateString() : 'Delivered'}
                  </span>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-xs text-brand-text-secondary py-4 text-center">No completed trips yet.</p>
        )}
      </div>
    </div>
  );
};
