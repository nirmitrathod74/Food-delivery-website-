import React, { useState } from 'react';
import { ShieldCheck, CheckCircle2, XCircle, AlertTriangle, ArrowRight, Loader2 } from 'lucide-react';
import axiosClient from '../../api/axiosClient';

interface PaymentSimulationModalProps {
  isOpen: boolean;
  orderId: string;
  orderNumber: string;
  amount: number;
  transactionReference: string;
  onSuccess: () => void;
  onFailure: () => void;
  onClose: () => void;
}

export const PaymentSimulationModal: React.FC<PaymentSimulationModalProps> = ({
  isOpen,
  orderId,
  orderNumber,
  amount,
  transactionReference,
  onSuccess,
  onFailure,
  onClose,
}) => {
  const [selectedOutcome, setSelectedOutcome] = useState<'SUCCESS' | 'FAILED' | 'CANCELLED'>('SUCCESS');
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleSimulate = async () => {
    setLoading(true);
    try {
      const res = await axiosClient.post('/payments/mock/complete/', {
        transaction_reference: transactionReference,
        outcome: selectedOutcome,
        notes: selectedOutcome === 'FAILED' ? 'Simulated decline: Insufficient balance' : 'Customer simulated payment authorization',
      });

      if (res.data.status === 'SUCCESS') {
        onSuccess();
      } else if (res.data.status === 'FAILED') {
        onFailure();
      } else {
        onClose();
      }
    } catch (err) {
      console.error(err);
      onFailure();
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-md animate-fadeIn">
      <div className="w-full max-w-lg rounded-3xl bg-white dark:bg-dark-card border border-brand-green/30 p-6 sm:p-8 shadow-elevated">
        
        {/* Header with Zero-Cost Notice */}
        <div className="flex items-center justify-between pb-4 border-b border-brand-border dark:border-dark-border">
          <div className="flex items-center gap-2.5">
            <div className="w-10 h-10 rounded-2xl bg-brand-mint text-brand-green-dark flex items-center justify-center">
              <ShieldCheck className="w-6 h-6" />
            </div>
            <div>
              <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-brand-mint">
                BiteMint Payment Gateway
              </h3>
              <span className="text-[11px] font-semibold tracking-wider text-amber-700 dark:text-brand-yellow uppercase">
                Simulated Sandbox • Zero Real Money Transferred
              </span>
            </div>
          </div>
        </div>

        {/* Order Details Banner */}
        <div className="mt-5 p-4 rounded-2xl bg-brand-mint/60 dark:bg-dark-surface border border-brand-green/20 flex items-center justify-between">
          <div>
            <span className="text-xs text-brand-text-secondary block">Order Number</span>
            <span className="font-mono font-bold text-sm text-brand-forest dark:text-white">{orderNumber}</span>
          </div>
          <div className="text-right">
            <span className="text-xs text-brand-text-secondary block">Payable Total</span>
            <span className="font-heading font-extrabold text-2xl text-brand-forest dark:text-brand-green">
              ₹{amount}
            </span>
          </div>
        </div>

        {/* Simulation Selector */}
        <div className="mt-6 space-y-3">
          <label className="text-xs font-bold uppercase tracking-wider text-brand-text-secondary block">
            Select Test Outcome:
          </label>

          <label
            onClick={() => setSelectedOutcome('SUCCESS')}
            className={`flex items-center gap-3 p-3.5 rounded-2xl border cursor-pointer transition-all ${
              selectedOutcome === 'SUCCESS'
                ? 'border-brand-green bg-brand-mint/40 dark:bg-brand-forest/20 shadow-sm'
                : 'border-brand-border dark:border-dark-border hover:bg-gray-50 dark:hover:bg-dark-surface'
            }`}
          >
            <input
              type="radio"
              name="simulation"
              checked={selectedOutcome === 'SUCCESS'}
              onChange={() => setSelectedOutcome('SUCCESS')}
              className="text-brand-green focus:ring-brand-green"
            />
            <div className="flex-1">
              <div className="flex items-center gap-1.5 font-bold text-sm text-brand-forest dark:text-white">
                <CheckCircle2 className="w-4 h-4 text-brand-green-dark" />
                <span>Simulate Successful Authorization</span>
              </div>
              <p className="text-xs text-brand-text-secondary mt-0.5">
                Simulates card, UPI, or net-banking approval. Order moves to PLACED.
              </p>
            </div>
          </label>

          <label
            onClick={() => setSelectedOutcome('FAILED')}
            className={`flex items-center gap-3 p-3.5 rounded-2xl border cursor-pointer transition-all ${
              selectedOutcome === 'FAILED'
                ? 'border-red-500 bg-red-50/40 dark:bg-red-950/20 shadow-sm'
                : 'border-brand-border dark:border-dark-border hover:bg-gray-50 dark:hover:bg-dark-surface'
            }`}
          >
            <input
              type="radio"
              name="simulation"
              checked={selectedOutcome === 'FAILED'}
              onChange={() => setSelectedOutcome('FAILED')}
              className="text-red-500 focus:ring-red-500"
            />
            <div className="flex-1">
              <div className="flex items-center gap-1.5 font-bold text-sm text-red-700 dark:text-red-400">
                <XCircle className="w-4 h-4" />
                <span>Simulate Payment Failure / Decline</span>
              </div>
              <p className="text-xs text-brand-text-secondary mt-0.5">
                Simulates card rejection or bank outage. Customer can retry payment.
              </p>
            </div>
          </label>

          <label
            onClick={() => setSelectedOutcome('CANCELLED')}
            className={`flex items-center gap-3 p-3.5 rounded-2xl border cursor-pointer transition-all ${
              selectedOutcome === 'CANCELLED'
                ? 'border-gray-500 bg-gray-50 dark:bg-gray-800 shadow-sm'
                : 'border-brand-border dark:border-dark-border hover:bg-gray-50 dark:hover:bg-dark-surface'
            }`}
          >
            <input
              type="radio"
              name="simulation"
              checked={selectedOutcome === 'CANCELLED'}
              onChange={() => setSelectedOutcome('CANCELLED')}
              className="text-gray-500"
            />
            <div className="flex-1">
              <div className="flex items-center gap-1.5 font-bold text-sm text-gray-700 dark:text-gray-300">
                <AlertTriangle className="w-4 h-4" />
                <span>Simulate User Dismissal / Cancellation</span>
              </div>
              <p className="text-xs text-brand-text-secondary mt-0.5">
                Simulates closing modal window without completing authorization.
              </p>
            </div>
          </label>
        </div>

        {/* Buttons */}
        <div className="mt-8 flex items-center justify-end gap-3">
          <button
            onClick={onClose}
            disabled={loading}
            className="py-2.5 px-4 rounded-2xl border border-brand-border text-xs font-semibold text-brand-text-secondary hover:bg-brand-bg transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleSimulate}
            disabled={loading}
            className="py-3 px-6 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-sm shadow-soft transition-all flex items-center gap-2 transform active:scale-95"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Simulating...</span>
              </>
            ) : (
              <>
                <span>Execute Simulation</span>
                <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </div>

      </div>
    </div>
  );
};
