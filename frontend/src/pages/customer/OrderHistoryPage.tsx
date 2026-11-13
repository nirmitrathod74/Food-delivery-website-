import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ShoppingBag, ArrowRight, Clock, Star } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { Order } from '../../types';
import { StatusBadge } from '../../components/common/StatusBadge';

export const OrderHistoryPage: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchOrders = async () => {
      try {
        const res = await axiosClient.get('/orders/');
        setOrders(res.data.results || res.data || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchOrders();
  }, []);

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-6">
      <div>
        <h1 className="font-heading font-extrabold text-3xl text-brand-forest dark:text-white">
          Order History
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Review your past meals, live deliveries, and receipts
        </p>
      </div>

      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3].map((n) => (
            <div key={n} className="h-32 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : orders.length > 0 ? (
        <div className="space-y-4">
          {orders.map((order) => (
            <div
              key={order.id}
              className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 shadow-soft hover:border-brand-green transition-all"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-mono font-bold text-xs px-2 py-0.5 rounded bg-brand-mint text-brand-forest">
                    {order.order_number}
                  </span>
                  <StatusBadge status={order.status} />
                </div>
                <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
                  {order.restaurant?.name}
                </h3>
                <p className="text-xs text-brand-text-secondary">
                  {order.items?.map((i) => `${i.quantity}x ${i.item_name}`).join(', ')}
                </p>
                <div className="text-[11px] text-brand-text-secondary pt-1 flex items-center gap-2">
                  <Clock className="w-3.5 h-3.5" />
                  <span>{new Date(order.placed_at).toLocaleDateString()} at {new Date(order.placed_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                  <span>•</span>
                  <span>{order.payment_method}</span>
                </div>
              </div>

              <div className="flex sm:flex-col items-center sm:items-end justify-between w-full sm:w-auto gap-3">
                <span className="font-heading font-black text-xl text-brand-forest dark:text-brand-green">
                  ₹{order.total_amount}
                </span>

                <Link
                  to={`/orders/${order.id}/tracking`}
                  className="py-2 px-4 rounded-xl bg-brand-mint dark:bg-dark-surface text-brand-forest dark:text-brand-mint font-bold text-xs uppercase tracking-wider hover:bg-brand-green hover:text-brand-forest transition-colors flex items-center gap-1.5"
                >
                  <span>Track Details</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-3">
          <ShoppingBag className="w-12 h-12 text-brand-green mx-auto opacity-40" />
          <h3 className="font-heading font-bold text-lg">No orders placed yet</h3>
          <p className="text-xs text-brand-text-secondary">
            When you order, details and tracking will appear here.
          </p>
          <Link
            to="/restaurants"
            className="inline-block mt-2 py-2.5 px-6 rounded-full bg-brand-green font-bold text-xs text-brand-forest shadow-soft"
          >
            Browse Food
          </Link>
        </div>
      )}
    </div>
  );
};
