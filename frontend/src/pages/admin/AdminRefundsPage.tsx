import React, { useEffect, useState } from 'react';
import { RotateCcw, Check, X, ShieldAlert } from 'lucide-react';
import axiosClient from '../../api/axiosClient';

export const AdminRefundsPage: React.FC = () => {
  const [refunds, setRefunds] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchRefunds = async () => {
    try {
      const res = await axiosClient.get('/admin/refunds/');
      setRefunds(res.data.results || res.data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRefunds();
  }, []);

  const handleApprove = async (id: string) => {
    const notes = prompt('Enter approval note:') || 'Dispute approved by administrator';
    try {
      await axiosClient.post(`/admin/refunds/${id}/approve/`, { notes });
      fetchRefunds();
    } catch (err) {
      console.error(err);
    }
  };

  const handleReject = async (id: string) => {
    const notes = prompt('Enter rejection note:') || 'Claim investigated and declined';
    try {
      await axiosClient.post(`/admin/refunds/${id}/reject/`, { notes });
      fetchRefunds();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Customer Refund Dispute Claims
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Review customer cancellation and missing item claims. Authorize mock refund settlements.
        </p>
      </div>

      {loading ? (
        <div className="h-44 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
      ) : refunds.length > 0 ? (
        <div className="space-y-4">
          {refunds.map((refund) => (
            <div
              key={refund.id}
              className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-soft"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-mono font-bold text-xs px-2 py-0.5 rounded bg-brand-mint text-brand-forest">
                    {refund.order_number}
                  </span>
                  <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold ${
                    refund.status === 'PROCESSED'
                      ? 'bg-emerald-100 text-emerald-800'
                      : refund.status === 'REJECTED'
                      ? 'bg-red-100 text-red-800'
                      : 'bg-amber-100 text-amber-800'
                  }`}>
                    {refund.status}
                  </span>
                </div>
                <h4 className="font-heading font-bold text-base text-brand-forest dark:text-white pt-1">
                  Claim for ₹{refund.requested_amount} by {refund.customer_name} ({refund.customer_email})
                </h4>
                <p className="text-xs text-brand-text-secondary">
                  <strong>Reason:</strong> {refund.reason}
                </p>
              </div>

              {refund.status === 'REQUESTED' && (
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleReject(refund.id)}
                    className="py-2 px-4 rounded-xl border border-red-300 text-red-600 text-xs font-bold hover:bg-red-50"
                  >
                    Decline Claim
                  </button>
                  <button
                    onClick={() => handleApprove(refund.id)}
                    className="py-2 px-5 rounded-xl bg-brand-green text-brand-forest text-xs font-bold hover:bg-brand-green-dark shadow-soft"
                  >
                    Authorize Mock Refund
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2">
          <RotateCcw className="w-12 h-12 text-brand-green mx-auto opacity-30" />
          <h3 className="font-heading font-bold text-base">No pending refund requests</h3>
          <p className="text-xs text-brand-text-secondary">
            Dispute and cancellation claims will appear here for administrative adjudication.
          </p>
        </div>
      )}
    </div>
  );
};
