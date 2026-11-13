import React, { useEffect, useState } from 'react';
import { Bike, MapPin, Check, X, IndianRupee } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { DeliveryAssignment } from '../../types';

export const DeliveryAssignmentsPage: React.FC = () => {
  const [assignments, setAssignments] = useState<DeliveryAssignment[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchAssignments = async () => {
    try {
      const res = await axiosClient.get('/delivery/assignments/available/');
      setAssignments(res.data.results || res.data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAssignments();
  }, []);

  const handleAccept = async (id: string) => {
    try {
      const res = await axiosClient.post(`/delivery/assignments/${id}/accept/`);
      if (res.data.success) {
        window.location.href = '/delivery';
      }
    } catch (err: any) {
      alert(err.response?.data?.message || 'Could not accept assignment.');
    }
  };

  const handleReject = async (id: string) => {
    try {
      await axiosClient.post(`/delivery/assignments/${id}/reject/`);
      fetchAssignments();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Available Delivery Offers
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Nearby restaurant orders ready for partner pickup
        </p>
      </div>

      {loading ? (
        <div className="space-y-4">
          {[1, 2].map((n) => (
            <div key={n} className="h-32 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : assignments.length > 0 ? (
        <div className="space-y-4">
          {assignments.map((assignment) => {
            const order = assignment.order_details;
            return (
              <div
                key={assignment.id}
                className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft"
              >
                <div className="flex items-center justify-between pb-3 border-b border-brand-border">
                  <span className="font-mono font-bold text-xs px-2.5 py-1 rounded bg-brand-mint text-brand-forest">
                    {order?.order_number}
                  </span>
                  <span className="font-heading font-black text-sm text-brand-green-dark">
                    Payout: ₹40.00
                  </span>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-brand-text-secondary">Pickup</span>
                    <p className="font-bold text-sm text-brand-forest dark:text-white mt-0.5">
                      {order?.restaurant?.name}
                    </p>
                    <p className="text-brand-text-secondary">{order?.restaurant?.address}</p>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-brand-text-secondary">Dropoff</span>
                    <p className="font-bold text-sm text-brand-forest dark:text-white mt-0.5">
                      {order?.address_snapshot?.receiver_name}
                    </p>
                    <p className="text-brand-text-secondary">{order?.address_snapshot?.address_line}, {order?.address_snapshot?.city}</p>
                  </div>
                </div>

                <div className="flex justify-end gap-2 pt-2">
                  <button
                    onClick={() => handleReject(assignment.id)}
                    className="py-2 px-4 rounded-xl border border-red-300 text-red-600 text-xs font-bold hover:bg-red-50"
                  >
                    Decline
                  </button>
                  <button
                    onClick={() => handleAccept(assignment.id)}
                    className="py-2 px-6 rounded-xl bg-brand-green text-brand-forest font-heading font-bold text-xs uppercase tracking-wider hover:bg-brand-green-dark shadow-soft"
                  >
                    Accept Trip
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      ) : (
        <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2">
          <Bike className="w-12 h-12 text-brand-green mx-auto opacity-30" />
          <h3 className="font-heading font-bold text-base">No pending assignments in your radius</h3>
          <p className="text-xs text-brand-text-secondary">
            Keep your app open and online status active. New trip offers will appear automatically.
          </p>
        </div>
      )}
    </div>
  );
};
