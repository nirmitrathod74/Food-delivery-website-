import React, { useEffect, useState } from 'react';
import {
  Users,
  Utensils,
  Bike,
  ShoppingBag,
  DollarSign,
  TrendingUp,
  AlertCircle,
  ShieldCheck,
} from 'lucide-react';
import axiosClient from '../../api/axiosClient';

export const AdminDashboardPage: React.FC = () => {
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axiosClient
      .get('/admin/dashboard/')
      .then((res) => setMetrics(res.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-44 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Executive Platform Governance
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Real database-backed performance indicators, financial volume, and verification pipelines
        </p>
      </div>

      {/* Primary KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        
        {/* Gross Order Value */}
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2 shadow-soft">
          <div className="flex items-center justify-between text-brand-text-secondary text-xs font-semibold">
            <span>Gross Order Value (GOV)</span>
            <DollarSign className="w-4 h-4 text-brand-green-dark" />
          </div>
          <div className="font-heading font-black text-3xl text-brand-forest dark:text-brand-green">
            ₹{metrics?.financials?.gross_order_value?.toLocaleString('en-IN') || 0}
          </div>
          <span className="text-[11px] text-brand-text-secondary font-medium">Total customer expenditure</span>
        </div>

        {/* Platform Revenue */}
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2 shadow-soft">
          <div className="flex items-center justify-between text-brand-text-secondary text-xs font-semibold">
            <span>Platform Net Revenue</span>
            <TrendingUp className="w-4 h-4 text-emerald-600" />
          </div>
          <div className="font-heading font-black text-3xl text-emerald-600">
            ₹{metrics?.financials?.platform_revenue?.toLocaleString('en-IN') || 0}
          </div>
          <span className="text-[11px] text-brand-text-secondary font-medium">Net commissions & fees</span>
        </div>

        {/* Total Orders */}
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2 shadow-soft">
          <div className="flex items-center justify-between text-brand-text-secondary text-xs font-semibold">
            <span>Total Orders</span>
            <ShoppingBag className="w-4 h-4 text-brand-green-dark" />
          </div>
          <div className="font-heading font-black text-3xl text-brand-forest dark:text-white">
            {metrics?.orders?.total || 0}
          </div>
          <span className="text-[11px] text-brand-text-secondary font-medium">
            {metrics?.orders?.delivered} delivered • {metrics?.orders?.active} in-flight
          </span>
        </div>

        {/* Customers */}
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2 shadow-soft">
          <div className="flex items-center justify-between text-brand-text-secondary text-xs font-semibold">
            <span>Registered Customers</span>
            <Users className="w-4 h-4 text-brand-green-dark" />
          </div>
          <div className="font-heading font-black text-3xl text-brand-forest dark:text-white">
            {metrics?.customers?.total || 0}
          </div>
          <span className="text-[11px] text-brand-text-secondary font-medium">
            {metrics?.customers?.active} active accounts
          </span>
        </div>

      </div>

      {/* Operational Verification Queues */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        
        {/* Restaurant Approvals Card */}
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Utensils className="w-5 h-5 text-brand-green-dark" />
              <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">
                Restaurant Kitchens
              </h3>
            </div>
            {metrics?.restaurants?.pending_approval > 0 && (
              <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 text-amber-800">
                {metrics?.restaurants?.pending_approval} Pending Review
              </span>
            )}
          </div>
          <div className="text-sm space-y-2 text-brand-text-secondary">
            <div className="flex justify-between">
              <span>Approved & Live Stores:</span>
              <strong className="text-brand-forest dark:text-white font-semibold">
                {metrics?.restaurants?.approved || 0}
              </strong>
            </div>
            <div className="flex justify-between">
              <span>Total Onboarded Applications:</span>
              <strong className="text-brand-forest dark:text-white font-semibold">
                {metrics?.restaurants?.total || 0}
              </strong>
            </div>
          </div>
        </div>

        {/* Delivery Partner Verification Card */}
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Bike className="w-5 h-5 text-brand-green-dark" />
              <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">
                Delivery Dispatch Fleet
              </h3>
            </div>
            {metrics?.delivery_partners?.pending_verification > 0 && (
              <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 text-amber-800">
                {metrics?.delivery_partners?.pending_verification} Pending Verification
              </span>
            )}
          </div>
          <div className="text-sm space-y-2 text-brand-text-secondary">
            <div className="flex justify-between">
              <span>Verified Active Riders:</span>
              <strong className="text-brand-forest dark:text-white font-semibold">
                {metrics?.delivery_partners?.verified || 0}
              </strong>
            </div>
            <div className="flex justify-between">
              <span>Pending Dispute Refunds:</span>
              <strong className="text-amber-700 font-semibold">
                {metrics?.financials?.pending_refunds || 0}
              </strong>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};
