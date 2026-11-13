import React, { useEffect, useState } from 'react';
import { Utensils, Check, X, ShieldCheck } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { Restaurant } from '../../types';
import { StatusBadge } from '../../components/common/StatusBadge';

export const AdminRestaurantsPage: React.FC = () => {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchRestaurants = async () => {
    try {
      const res = await axiosClient.get('/admin/restaurants/');
      setRestaurants(res.data.results || res.data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRestaurants();
  }, []);

  const handleApprove = async (id: string) => {
    try {
      await axiosClient.post(`/admin/restaurants/${id}/approve/`);
      fetchRestaurants();
    } catch (err) {
      console.error(err);
    }
  };

  const handleReject = async (id: string) => {
    try {
      await axiosClient.post(`/admin/restaurants/${id}/reject/`);
      fetchRestaurants();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Restaurant Applications & Approvals
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Review onboarding submissions, inspect menus, and grant public marketplace visibility
        </p>
      </div>

      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3].map((n) => (
            <div key={n} className="h-28 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="space-y-4">
          {restaurants.map((r) => (
            <div
              key={r.id}
              className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-soft"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
                    {r.name}
                  </h3>
                  <StatusBadge status={r.approval_status} />
                </div>
                <p className="text-xs text-brand-text-secondary">
                  {r.city} • {r.address} (PIN: {r.postal_code})
                </p>
                <p className="text-xs text-brand-text-secondary">
                  Contact: {r.phone} • {r.email}
                </p>
              </div>

              <div className="flex items-center gap-2">
                {r.approval_status === 'PENDING' && (
                  <>
                    <button
                      onClick={() => handleReject(r.id)}
                      className="py-2 px-4 rounded-xl border border-red-300 text-red-600 text-xs font-bold hover:bg-red-50"
                    >
                      Reject
                    </button>
                    <button
                      onClick={() => handleApprove(r.id)}
                      className="py-2 px-5 rounded-xl bg-brand-green text-brand-forest text-xs font-bold hover:bg-brand-green-dark shadow-soft"
                    >
                      Approve for Listing
                    </button>
                  </>
                )}

                {r.approval_status === 'APPROVED' && (
                  <span className="text-xs font-bold text-emerald-600 flex items-center gap-1">
                    <ShieldCheck className="w-4 h-4" /> Live on Platform
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
