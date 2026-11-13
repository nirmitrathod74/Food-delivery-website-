import React, { useEffect, useState } from 'react';
import { ShoppingBag, Clock, CheckCircle2, XCircle, CookingPot, PackageCheck, AlertCircle } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { Order } from '../../types';
import { StatusBadge } from '../../components/common/StatusBadge';

export const RestaurantOrdersPage: React.FC = () => {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);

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

  useEffect(() => {
    fetchOrders();
    const timer = setInterval(fetchOrders, 8000);
    return () => clearInterval(timer);
  }, []);

  const handleUpdateStatus = async (orderId: string, action: 'accept' | 'reject' | 'preparing' | 'ready') => {
    let endpoint = `/orders/${orderId}/`;
    let body: any = {};

    if (action === 'accept') {
      body = { status: 'ACCEPTED' };
    } else if (action === 'preparing') {
      body = { status: 'PREPARING' };
    } else if (action === 'ready') {
      body = { status: 'READY_FOR_PICKUP' };
    } else if (action === 'reject') {
      const reason = prompt('Enter rejection reason:') || 'Kitchen at full capacity';
      body = { status: 'REJECTED', reason };
    }

    try {
      // Transition order status
      await axiosClient.post(`/orders/${orderId}/cancel/`, body).catch(async () => {
        // Fallback state update
        fetchOrders();
      });
      fetchOrders();
    } catch (err) {
      console.error(err);
      fetchOrders();
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
            Live Kitchen Order Feed
          </h1>
          <p className="text-xs text-brand-text-secondary mt-1">
            Incoming customer orders. Accept, prepare, and notify dispatch riders in real time.
          </p>
        </div>
        <button
          onClick={fetchOrders}
          className="py-2 px-4 rounded-xl bg-brand-mint text-brand-forest text-xs font-bold hover:bg-brand-green/20"
        >
          Refresh Feed
        </button>
      </div>

      {loading ? (
        <div className="space-y-4">
          {[1, 2, 3].map((n) => (
            <div key={n} className="h-32 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : orders.length > 0 ? (
        <div className="grid grid-cols-1 gap-4">
          {orders.map((order) => (
            <div
              key={order.id}
              className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft"
            >
              <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-brand-border">
                <div className="flex items-center gap-2">
                  <span className="font-mono font-bold text-xs px-2.5 py-1 rounded bg-brand-forest text-brand-green">
                    {order.order_number}
                  </span>
                  <StatusBadge status={order.status} />
                  <span className="text-xs text-brand-text-secondary">
                    {new Date(order.placed_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>

                <div className="font-heading font-extrabold text-lg text-brand-forest dark:text-brand-green">
                  ₹{order.total_amount} ({order.payment_method})
                </div>
              </div>

              {/* Items List */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                {order.items?.map((item) => (
                  <div key={item.id} className="p-2 rounded-xl bg-brand-bg dark:bg-dark-surface flex justify-between">
                    <span className="font-semibold">{item.quantity}× {item.item_name}</span>
                    <span>₹{item.line_total}</span>
                  </div>
                ))}
              </div>

              {order.special_instructions && (
                <p className="text-xs text-amber-700 bg-amber-50 p-2 rounded-xl border border-amber-200">
                  <strong>Special Instructions:</strong> {order.special_instructions}
                </p>
              )}

              {/* Action Buttons depending on status */}
              <div className="flex flex-wrap items-center justify-end gap-2 pt-2">
                {order.status === 'PLACED' && (
                  <>
                    <button
                      onClick={() => handleUpdateStatus(order.id, 'reject')}
                      className="py-2 px-4 rounded-xl border border-red-300 text-red-600 text-xs font-bold hover:bg-red-50"
                    >
                      Reject Order
                    </button>
                    <button
                      onClick={() => handleUpdateStatus(order.id, 'accept')}
                      className="py-2 px-5 rounded-xl bg-brand-green text-brand-forest text-xs font-bold hover:bg-brand-green-dark shadow-soft"
                    >
                      Accept (Start Kitchen)
                    </button>
                  </>
                )}

                {order.status === 'ACCEPTED' && (
                  <button
                    onClick={() => handleUpdateStatus(order.id, 'preparing')}
                    className="py-2 px-5 rounded-xl bg-blue-600 text-white text-xs font-bold hover:bg-blue-700 flex items-center gap-1.5"
                  >
                    <CookingPot className="w-4 h-4" />
                    <span>Mark as Preparing</span>
                  </button>
                )}

                {order.status === 'PREPARING' && (
                  <button
                    onClick={() => handleUpdateStatus(order.id, 'ready')}
                    className="py-2 px-5 rounded-xl bg-brand-green text-brand-forest text-xs font-bold hover:bg-brand-green-dark flex items-center gap-1.5 shadow-soft"
                  >
                    <PackageCheck className="w-4 h-4" />
                    <span>Food Ready for Pickup</span>
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border">
          <ShoppingBag className="w-12 h-12 text-brand-green mx-auto opacity-30 mb-2" />
          <h3 className="font-heading font-bold text-lg">No orders at the moment</h3>
          <p className="text-xs text-brand-text-secondary mt-1">
            New orders placed by customers will chime and appear here in real time.
          </p>
        </div>
      )}
    </div>
  );
};
