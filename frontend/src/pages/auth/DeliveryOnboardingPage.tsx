import React, { useState } from 'react';
import { Bike, CheckCircle2, ShieldCheck } from 'lucide-react';
import axiosClient from '../../api/axiosClient';

export const DeliveryOnboardingPage: React.FC = () => {
  const [vehicleType, setVehicleType] = useState<'MOTORCYCLE' | 'SCOOTER' | 'BICYCLE'>('MOTORCYCLE');
  const [vehicleNumber, setVehicleNumber] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await axiosClient.post('/delivery/applications/', {
        vehicle_type: vehicleType,
        vehicle_number: vehicleNumber,
      });
      setSubmitted(true);
    } catch (err: any) {
      alert(err.response?.data?.message || 'Failed to submit rider application.');
    } finally {
      setLoading(false);
    }
  };

  if (submitted) {
    return (
      <div className="max-w-md mx-auto my-20 p-8 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <CheckCircle2 className="w-12 h-12 text-brand-green mx-auto" />
        <h2 className="font-heading font-extrabold text-2xl text-brand-forest dark:text-white">
          Rider Application Submitted
        </h2>
        <p className="text-xs text-brand-text-secondary leading-relaxed">
          Your delivery driver profile is in the administrator verification queue. Once verified, you will be able to switch online and accept deliveries.
        </p>
      </div>
    );
  }

  return (
    <div className="max-w-md mx-auto my-12 px-4 space-y-6">
      <div className="text-center space-y-2">
        <div className="w-12 h-12 rounded-2xl bg-brand-forest text-brand-green flex items-center justify-center mx-auto shadow-soft">
          <Bike className="w-6 h-6" />
        </div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Ride with BiteMint
        </h1>
        <p className="text-xs text-brand-text-secondary">
          Earn guaranteed base payouts per delivery with instant OTP settlements
        </p>
      </div>

      <form onSubmit={handleSubmit} className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Vehicle Category</label>
          <select
            value={vehicleType}
            onChange={(e: any) => setVehicleType(e.target.value)}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
          >
            <option value="MOTORCYCLE">Motorcycle / Bike</option>
            <option value="SCOOTER">Electric / Petrol Scooter</option>
            <option value="BICYCLE">Bicycle</option>
          </select>
        </div>

        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Vehicle Registration Number</label>
          <input
            type="text"
            required
            placeholder="e.g. GJ-01-AB-1234"
            value={vehicleNumber}
            onChange={(e) => setVehicleNumber(e.target.value.toUpperCase())}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface uppercase font-mono font-bold"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft transition-all"
        >
          {loading ? 'Submitting...' : 'Submit Verification Profile'}
        </button>
      </form>
    </div>
  );
};
