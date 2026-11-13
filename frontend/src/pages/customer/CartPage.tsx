import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import { ShoppingBag, ArrowRight, Trash2, Tag, Check, AlertCircle } from 'lucide-react';
import { RootState } from '../../app/store';
import { setCart } from '../../features/cart/cartSlice';
import axiosClient from '../../api/axiosClient';

export const CartPage: React.FC = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { cart } = useSelector((state: RootState) => state.cart);
  const { isAuthenticated } = useSelector((state: RootState) => state.auth);

  const [couponCode, setCouponCode] = useState('');
  const [couponMessage, setCouponMessage] = useState<{ text: string; success: boolean } | null>(null);
  const [loadingCoupon, setLoadingCoupon] = useState(false);

  if (!isAuthenticated) {
    return (
      <div className="max-w-md mx-auto text-center py-20 px-4">
        <div className="w-16 h-16 rounded-3xl bg-brand-mint text-brand-forest mx-auto flex items-center justify-center mb-4">
          <ShoppingBag className="w-8 h-8" />
        </div>
        <h2 className="font-heading font-extrabold text-2xl">Sign in to view your cart</h2>
        <p className="text-sm text-brand-text-secondary mt-1">
          Your saved items and addresses will appear here once you log in.
        </p>
        <Link
          to="/login"
          className="mt-6 inline-block py-3 px-8 rounded-full bg-brand-green font-bold text-sm text-brand-forest shadow-soft"
        >
          Sign In
        </Link>
      </div>
    );
  }

  if (!cart || cart.items.length === 0) {
    return (
      <div className="max-w-md mx-auto text-center py-20 px-4 space-y-4">
        <div className="w-20 h-20 rounded-3xl bg-brand-mint dark:bg-dark-card text-brand-green-dark mx-auto flex items-center justify-center">
          <ShoppingBag className="w-10 h-10" />
        </div>
        <h2 className="font-heading font-extrabold text-2xl text-brand-forest dark:text-white">
          Your cart is empty
        </h2>
        <p className="text-sm text-brand-text-secondary">
          Good food is always cooking! Explore our top approved restaurants and treat yourself.
        </p>
        <Link
          to="/restaurants"
          className="inline-flex items-center gap-2 py-3 px-8 rounded-full bg-brand-green hover:bg-brand-green-dark font-heading font-bold text-sm text-brand-forest shadow-soft transition-all"
        >
          <span>Discover Food</span>
          <ArrowRight className="w-4 h-4" />
        </Link>
      </div>
    );
  }

  const handleUpdateQuantity = async (itemId: string, newQty: number) => {
    try {
      const res = await axiosClient.patch(`/cart/items/${itemId}/`, {
        quantity: newQty,
      });
      if (res.data.success) {
        dispatch(setCart(res.data.cart));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleClearCart = async () => {
    try {
      await axiosClient.delete('/cart/clear/');
      const res = await axiosClient.get('/cart/');
      dispatch(setCart(res.data));
    } catch (err) {
      console.error(err);
    }
  };

  const handleApplyCoupon = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!couponCode.trim()) return;

    setLoadingCoupon(true);
    setCouponMessage(null);
    try {
      const res = await axiosClient.post('/coupons/validate/', {
        code: couponCode.trim(),
        subtotal: cart.pricing.subtotal,
      });
      if (res.data.success) {
        setCouponMessage({ text: res.data.message, success: true });
        // Refresh cart preview with applied coupon
        const preview = await axiosClient.post('/checkout/preview/', {
          coupon_code: couponCode.trim(),
        });
        if (preview.data.success) {
          dispatch(
            setCart({
              ...cart,
              pricing: preview.data.pricing,
            })
          );
        }
      }
    } catch (err: any) {
      setCouponMessage({
        text: err.response?.data?.message || 'Invalid promo code.',
        success: false,
      });
    } finally {
      setLoadingCoupon(false);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
      <div className="flex items-center justify-between pb-6 border-b border-brand-border">
        <div>
          <h1 className="font-heading font-extrabold text-3xl text-brand-forest dark:text-white">
            Your Cart
          </h1>
          <p className="text-xs text-brand-text-secondary mt-0.5">
            Ordering from <strong className="font-semibold text-brand-green-dark">{cart.restaurant_name}</strong>
          </p>
        </div>
        <button
          onClick={handleClearCart}
          className="text-xs font-semibold text-red-600 hover:text-red-700 flex items-center gap-1.5"
        >
          <Trash2 className="w-3.5 h-3.5" />
          <span>Clear Cart</span>
        </button>
      </div>

      <div className="mt-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Cart Item Lines */}
        <div className="lg:col-span-7 space-y-4">
          {cart.items.map((item) => (
            <div
              key={item.id}
              className="p-4 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex items-center justify-between gap-4"
            >
              <div className="flex-1">
                <h4 className="font-heading font-bold text-sm text-brand-forest dark:text-white">
                  {item.food_item_details?.name}
                </h4>
                <div className="text-xs text-brand-text-secondary font-medium">
                  ₹{item.food_item_details?.price} × {item.quantity}
                </div>
              </div>

              {/* Quantity Controls */}
              <div className="flex items-center bg-brand-bg dark:bg-dark-surface rounded-2xl p-1 border border-brand-border">
                <button
                  onClick={() => handleUpdateQuantity(item.id, item.quantity - 1)}
                  className="px-2 py-1 hover:text-red-600 text-xs font-bold"
                >
                  -
                </button>
                <span className="px-2.5 font-bold text-xs">{item.quantity}</span>
                <button
                  onClick={() => handleUpdateQuantity(item.id, item.quantity + 1)}
                  className="px-2 py-1 hover:text-brand-green-dark text-xs font-bold"
                >
                  +
                </button>
              </div>

              {/* Total Line */}
              <div className="font-heading font-extrabold text-sm text-brand-forest dark:text-brand-green w-16 text-right">
                ₹{item.line_total}
              </div>
            </div>
          ))}

          {/* Single Restaurant Rule Reminder */}
          <div className="p-4 rounded-2xl bg-brand-mint/60 dark:bg-dark-card border border-brand-green/20 text-xs text-brand-forest dark:text-brand-mint flex items-center gap-2">
            <Check className="w-4 h-4 text-brand-green-dark flex-shrink-0" />
            <span>Single Restaurant Policy: All items are freshly prepared by {cart.restaurant_name}.</span>
          </div>
        </div>

        {/* Pricing Summary Card */}
        <div className="lg:col-span-5 rounded-3xl bg-white dark:bg-dark-card border border-brand-border p-6 space-y-6 shadow-card">
          <h3 className="font-heading font-extrabold text-lg text-brand-forest dark:text-white">
            Bill Summary
          </h3>

          {/* Coupon input */}
          <form onSubmit={handleApplyCoupon} className="space-y-2">
            <div className="flex gap-2">
              <div className="relative flex-1">
                <Tag className="w-4 h-4 text-brand-text-secondary absolute left-3 top-3" />
                <input
                  type="text"
                  placeholder="Promo Code (WELCOME50)"
                  value={couponCode}
                  onChange={(e) => setCouponCode(e.target.value)}
                  className="w-full pl-9 pr-3 py-2 text-xs rounded-xl bg-brand-bg dark:bg-dark-surface border border-brand-border focus:outline-none uppercase font-mono font-bold"
                />
              </div>
              <button
                type="submit"
                disabled={loadingCoupon}
                className="py-2 px-4 rounded-xl bg-brand-forest text-brand-mint text-xs font-bold hover:bg-brand-forest/90"
              >
                Apply
              </button>
            </div>
            {couponMessage && (
              <p className={`text-xs ${couponMessage.success ? 'text-emerald-600' : 'text-red-500'}`}>
                {couponMessage.text}
              </p>
            )}
          </form>

          {/* Calculation breakdown */}
          <div className="space-y-2.5 text-xs text-brand-text-secondary border-t border-b border-brand-border py-4">
            <div className="flex justify-between">
              <span>Item Subtotal</span>
              <span className="font-semibold text-brand-forest dark:text-white">₹{cart.pricing.subtotal}</span>
            </div>
            <div className="flex justify-between">
              <span>GST & Restaurant Taxes (5%)</span>
              <span className="font-semibold text-brand-forest dark:text-white">₹{cart.pricing.tax_amount}</span>
            </div>
            <div className="flex justify-between">
              <span>Delivery Fee (Zone Based)</span>
              <span className="font-semibold text-brand-forest dark:text-white">₹{cart.pricing.delivery_fee}</span>
            </div>
            <div className="flex justify-between">
              <span>Platform Fee</span>
              <span className="font-semibold text-brand-forest dark:text-white">₹{cart.pricing.platform_fee}</span>
            </div>
            {cart.pricing.discount_amount > 0 && (
              <div className="flex justify-between text-emerald-600 font-bold">
                <span>Coupon Discount</span>
                <span>-₹{cart.pricing.discount_amount}</span>
              </div>
            )}
            <div className="pt-2 border-t border-brand-border flex justify-between text-base font-heading font-black text-brand-forest dark:text-brand-green">
              <span>To Pay</span>
              <span>₹{cart.pricing.total_amount}</span>
            </div>
          </div>

          <button
            onClick={() => navigate('/checkout')}
            className="w-full py-3.5 px-6 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-sm uppercase tracking-wider shadow-soft flex items-center justify-center gap-2 transform active:scale-95 transition-all"
          >
            <span>Proceed to Checkout</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
