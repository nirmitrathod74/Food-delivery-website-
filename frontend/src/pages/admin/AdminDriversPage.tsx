import React, { useEffect, useState } from 'react';
import { Bike, ShieldCheck, Check, X } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { DeliveryPartnerProfile } from '../../types';
import { StatusBadge } from '../../components/common/StatusBadge';

export const AdminDriversPage: React.FC = () => {
  const [drivers, setDrivers] = useState<DeliveryPartnerProfile[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchDrivers = async () => {
    try {
      const res = await axiosClient.get('/admin/delivery-partners/');
      setDrivers(res.data.results || res.data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDrivers();
  }, []);

  const handleVerify = async (id: string, action: 'VERIFY' | 'REJECT') => {
    try {
      await axiosClient.post(`/admin/delivery-partners/${id}/verify/`, { action });
      fetchDrivers();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Delivery Partner Verification
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Review rider documentation, vehicle license plates, and dispatch clearance
        </p>
      </div>

      {loading ? (
        <div className="space-y-4">
          {[1, 2].map((n) => (
            <div key={n} className="h-28 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="space-y-4">
          {drivers.map((driver) => (
            <div
              key={driver.id}
              className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-soft"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
                    {driver.name}
                  </h3>
                  <StatusBadge status={driver.verification_status} />
                </div>
                <p className="text-xs text-brand-text-secondary">
                  Vehicle: <strong className="font-semibold text-brand-forest dark:text-white">{driver.vehicle_type}</strong> ({driver.vehicle_number})
                </p>
                <p className="text-xs text-brand-text-secondary">
                  Contact: {driver.phone} • {driver.email}
                </p>
              </div>

              <div className="flex items-center gap-2">
                {driver.verification_status === 'PENDING' && (
                  <>
                    <button
                      onClick={() => handleVerify(driver.id, 'REJECT')}
                      className="py-2 px-4 rounded-xl border border-red-300 text-red-600 text-xs font-bold hover:bg-red-50"
                    >
                      Reject
                    </button>
                    <button
                      onClick={() => handleVerify(driver.id, 'VERIFY')}
                      className="py-2 px-5 rounded-xl bg-brand-green text-brand-forest text-xs font-bold hover:bg-brand-green-dark shadow-soft"
                    >
                      Verify Driver
                    </button>
                  </>
                )}

                {driver.verification_status === 'VERIFIED' && (
                  <span className="text-xs font-bold text-emerald-600 flex items-center gap-1">
                    <ShieldCheck className="w-4 h-4" /> Ready for Dispatch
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
