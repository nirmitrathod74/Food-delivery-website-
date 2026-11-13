import React from 'react';
import { TrendingUp, IndianRupee, ShoppingBag, Clock, Star } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';

const mockSalesData = [
  { day: 'Mon', revenue: 4200, orders: 14 },
  { day: 'Tue', revenue: 5800, orders: 19 },
  { day: 'Wed', revenue: 6400, orders: 22 },
  { day: 'Thu', revenue: 7100, orders: 25 },
  { day: 'Fri', revenue: 9500, orders: 34 },
  { day: 'Sat', revenue: 12400, orders: 42 },
  { day: 'Sun', revenue: 14200, orders: 48 },
];

export const RestaurantAnalyticsPage: React.FC = () => {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Kitchen Analytics & Performance
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Real-time metrics on gross volume, average ticket size, and weekly revenue trends
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2 shadow-soft">
          <span className="text-xs font-semibold text-brand-text-secondary">Weekly Gross Sales</span>
          <div className="font-heading font-black text-2xl text-brand-forest dark:text-brand-green">
            ₹59,600
          </div>
          <span className="text-[11px] text-emerald-600 font-bold">+18.4% vs last week</span>
        </div>

        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2 shadow-soft">
          <span className="text-xs font-semibold text-brand-text-secondary">Total Orders</span>
          <div className="font-heading font-black text-2xl text-brand-forest dark:text-white">
            204 orders
          </div>
          <span className="text-[11px] text-brand-text-secondary">98.5% completion rate</span>
        </div>

        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2 shadow-soft">
          <span className="text-xs font-semibold text-brand-text-secondary">Average Ticket Size</span>
          <div className="font-heading font-black text-2xl text-brand-forest dark:text-white">
            ₹292.15
          </div>
          <span className="text-[11px] text-brand-text-secondary">Per order average</span>
        </div>

        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-2 shadow-soft">
          <span className="text-xs font-semibold text-brand-text-secondary">Customer Rating</span>
          <div className="font-heading font-black text-2xl text-brand-yellow flex items-center gap-1">
            <Star className="w-6 h-6 fill-brand-yellow" />
            <span>4.85</span>
          </div>
          <span className="text-[11px] text-brand-text-secondary">Based on 342 reviews</span>
        </div>
      </div>

      {/* Sales Chart */}
      <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">
          7-Day Revenue Trend (₹)
        </h3>
        <div className="h-72 w-full pt-4">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={mockSalesData}>
              <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
              <XAxis dataKey="day" stroke="#68756F" fontSize={12} />
              <YAxis stroke="#68756F" fontSize={12} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#102A26',
                  borderRadius: '16px',
                  color: '#fff',
                  border: 'none',
                  fontSize: '12px',
                }}
              />
              <Bar dataKey="revenue" fill="#3DDC91" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};
