import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { AlertCircle, Trash2, ArrowRight } from 'lucide-react';
import { RootState } from '../../app/store';
import { closeConflictModal, setCart } from '../../features/cart/cartSlice';
import axiosClient from '../../api/axiosClient';

export const CartConflictModal: React.FC = () => {
  const dispatch = useDispatch();
  const { conflictModalOpen, conflictDetails } = useSelector((state: RootState) => state.cart);

  if (!conflictModalOpen || !conflictDetails) return null;

  const handleConfirmReplace = async () => {
    try {
      const res = await axiosClient.post('/cart/items/force/', {
        food_item_id: conflictDetails.pendingItem.food_item_id,
        quantity: conflictDetails.pendingItem.quantity,
      });
      if (res.data.success) {
        dispatch(setCart(res.data.cart));
        dispatch(closeConflictModal());
      }
    } catch (err) {
      console.error(err);
      dispatch(closeConflictModal());
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fadeIn">
      <div className="w-full max-w-md rounded-3xl bg-white dark:bg-dark-card border border-brand-border dark:border-dark-border p-6 shadow-elevated">
        <div className="w-12 h-12 rounded-2xl bg-amber-100 text-amber-800 flex items-center justify-center mb-4">
          <AlertCircle className="w-6 h-6" />
        </div>

        <h3 className="font-heading font-extrabold text-xl text-brand-forest dark:text-brand-mint">
          Replace Cart Items?
        </h3>

        <p className="text-sm text-brand-text-secondary dark:text-dark-text-secondary mt-2 leading-relaxed">
          Your cart currently contains delicious items from{' '}
          <strong className="text-brand-forest dark:text-white font-semibold">
            {conflictDetails.existingRestaurant.name}
          </strong>
          .
        </p>

        <p className="text-xs text-brand-text-secondary mt-1">
          Each order belongs to exactly one restaurant. Would you like to clear your existing cart and start a fresh order from{' '}
          <strong className="text-brand-green-dark font-semibold">
            {conflictDetails.newRestaurant.name}
          </strong>
          ?
        </p>

        <div className="mt-6 flex flex-col sm:flex-row gap-3">
          <button
            onClick={() => dispatch(closeConflictModal())}
            className="flex-1 py-2.5 px-4 rounded-2xl border border-brand-border text-sm font-semibold text-brand-text-secondary hover:bg-brand-bg transition-colors"
          >
            Keep Previous Cart
          </button>
          <button
            onClick={handleConfirmReplace}
            className="flex-1 py-2.5 px-4 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest text-sm font-bold shadow-soft transition-all flex items-center justify-center gap-1.5"
          >
            <span>Replace & Add</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};
