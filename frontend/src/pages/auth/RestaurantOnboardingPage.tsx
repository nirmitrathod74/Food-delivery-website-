import React, { useState } from 'react';
import { Utensils, CheckCircle2, ShieldCheck, MapPin } from 'lucide-react';
import axiosClient from '../../api/axiosClient';

export const RestaurantOnboardingPage: React.FC = () => {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [phone, setPhone] = useState('+91');
  const [email, setEmail] = useState('');
  const [address, setAddress] = useState('');
  const [city, setCity] = useState('Ahmedabad');
  const [postalCode, setPostalCode] = useState('380001');
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await axiosClient.post('/restaurant/applications/', {
        name,
        description,
        phone,
        email,
        address,
        city,
        postal_code: postalCode,
      });
      setSubmitted(true);
    } catch (err: any) {
      alert(err.response?.data?.message || 'Failed to submit application.');
    } finally {
      setLoading(false);
    }
  };

  if (submitted) {
    return (
      <div className="max-w-md mx-auto my-20 p-8 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <CheckCircle2 className="w-12 h-12 text-brand-green mx-auto" />
        <h2 className="font-heading font-extrabold text-2xl text-brand-forest dark:text-white">
          Application Received
        </h2>
        <p className="text-xs text-brand-text-secondary leading-relaxed">
          Your restaurant application for <strong>{name}</strong> is under review by the platform administrator. Once approved, your kitchen will appear on the public storefront.
        </p>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto my-12 px-4 space-y-6">
      <div className="text-center space-y-2">
        <div className="w-12 h-12 rounded-2xl bg-brand-forest text-brand-green flex items-center justify-center mx-auto shadow-soft">
          <Utensils className="w-6 h-6" />
        </div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Partner Your Restaurant with BiteMint
        </h1>
        <p className="text-xs text-brand-text-secondary">
          Reach thousands of hungry diners with zero merchant fees during development
        </p>
      </div>

      <form onSubmit={handleSubmit} className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Restaurant Brand Name</label>
          <input
            type="text"
            required
            placeholder="e.g. Royal Nawabi Feast"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
          />
        </div>

        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Kitchen Bio & Specialties</label>
          <textarea
            rows={2}
            required
            placeholder="Dum biryani, slow cooked curries..."
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
          />
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div className="space-y-1">
            <label className="text-xs font-semibold text-brand-text-secondary">Business Phone</label>
            <input
              type="text"
              required
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-brand-text-secondary">Business Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
          </div>
        </div>

        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Commercial Kitchen Address</label>
          <input
            type="text"
            required
            placeholder="Shop 10, City Center Plaza..."
            value={address}
            onChange={(e) => setAddress(e.target.value)}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
          />
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div className="space-y-1">
            <label className="text-xs font-semibold text-brand-text-secondary">City</label>
            <input
              type="text"
              required
              value={city}
              onChange={(e) => setCity(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-brand-text-secondary">PIN Code</label>
            <input
              type="text"
              required
              maxLength={6}
              value={postalCode}
              onChange={(e) => setPostalCode(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft transition-all"
        >
          {loading ? 'Submitting Application...' : 'Submit Restaurant Application'}
        </button>
      </form>
    </div>
  );
};
