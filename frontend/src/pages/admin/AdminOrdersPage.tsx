import React, { useEffect, useState } from 'react';
import { ShoppingBag, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import axiosClient from '../../api/axiosClient';
import { Order } from '../../types';
import { StatusBadge } from '../../components/common/StatusBadge';

export const AdminOrdersPage: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axiosClient.get('/admin/orders/').then((res) => {
      setOrders(res.data.results || res.data || []);
    }).catch(console.error).finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Platform Orders Oversight
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Monitor all restaurant orders across cities in real time
        </p>
      </div>

      {loading ? (
        <div className="h-44 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
      ) : (
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border overflow-x-auto shadow-soft">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-brand-border text-brand-text-secondary uppercase tracking-wider pb-3 font-semibold">
                <th className="py-3 px-2">Order #</th>
                <th className="py-3 px-2">Customer</th>
                <th className="py-3 px-2">Restaurant</th>
                <th className="py-3 px-2">City</th>
                <th className="py-3 px-2">Amount</th>
                <th className="py-3 px-2">Status</th>
                <th className="py-3 px-2">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-brand-border/60">
              {orders.map((order) => (
                <tr key={order.id} className="hover:bg-brand-bg/60">
                  <td className="py-3.5 px-2 font-mono font-bold">{order.order_number}</td>
                  <td className="py-3.5 px-2 font-semibold">{order.customer_name}</td>
                  <td className="py-3.5 px-2">{order.restaurant?.name}</td>
                  <td className="py-3.5 px-2 text-brand-text-secondary">{order.address_snapshot?.city}</td>
                  <td className="py-3.5 px-2 font-extrabold text-brand-forest dark:text-brand-green">
                    ₹{order.total_amount}
                  </td>
                  <td className="py-3.5 px-2"><StatusBadge status={order.status} /></td>
                  <td className="py-3.5 px-2">
                    <Link
                      to={`/orders/${order.id}/tracking`}
                      className="text-brand-green-dark hover:underline font-bold"
                    >
                      Inspect
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};
