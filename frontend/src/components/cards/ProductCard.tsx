import React from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Plus, Minus, Check } from 'lucide-react';
import { FoodItem } from '../../types';
import { RootState } from '../../app/store';
import { setCart, showConflictModal } from '../../features/cart/cartSlice';
import axiosClient from '../../api/axiosClient';

interface ProductCardProps {
  item: FoodItem;
}

export const ProductCard: React.FC<ProductCardProps> = ({ item }) => {
  const dispatch = useDispatch();
  const { cart } = useSelector((state: RootState) => state.cart);
  const { isAuthenticated } = useSelector((state: RootState) => state.auth);

  const cartItem = cart?.items.find((i) => i.food_item_id === item.id);
  const quantity = cartItem?.quantity || 0;

  const handleAddToCart = async () => {
    if (!isAuthenticated) {
      window.location.href = '/login';
      return;
    }

    try {
      const res = await axiosClient.post('/cart/items/', {
        food_item_id: item.id,
        quantity: 1,
      });
      if (res.data.success) {
        dispatch(setCart(res.data.cart));
      }
    } catch (err: any) {
      if (err.response?.status === 409 && err.response?.data?.conflict) {
        // Trigger Single-Restaurant Rule Conflict Dialog
        dispatch(
          showConflictModal({
            existingRestaurant: err.response.data.existing_restaurant,
            newRestaurant: err.response.data.new_restaurant,
            pendingItem: { food_item_id: item.id, quantity: 1 },
          })
        );
      }
    }
  };

  const handleUpdateQuantity = async (delta: number) => {
    if (!cartItem) return;
    const newQty = quantity + delta;
    try {
      const res = await axiosClient.patch(`/cart/items/${cartItem.id}/`, {
        quantity: newQty,
      });
      if (res.data.success) {
        dispatch(setCart(res.data.cart));
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="flex flex-col sm:flex-row items-start justify-between p-4 rounded-3xl bg-white dark:bg-dark-card border border-brand-border dark:border-dark-border hover:shadow-soft transition-all duration-200 gap-4">
      {/* Left Details */}
      <div className="flex-1 space-y-1.5">
        <div className="flex items-center gap-2">
          {/* Veg / Non-veg dot symbol */}
          <div
            className={`w-4 h-4 border-2 flex items-center justify-center rounded-sm ${
              item.is_vegetarian
                ? 'border-emerald-600'
                : 'border-red-600'
            }`}
            title={item.is_vegetarian ? (item.is_vegan ? 'Vegan' : 'Vegetarian') : 'Non-Vegetarian'}
          >
            <div
              className={`w-2 h-2 rounded-full ${
                item.is_vegetarian ? 'bg-emerald-600' : 'bg-red-600'
              }`}
            />
          </div>

          {item.is_vegan && (
            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-green-100 text-green-800">
              VEGAN
            </span>
          )}

          {item.restaurant_name && (
            <span className="text-[11px] text-brand-text-secondary font-medium">
              by {item.restaurant_name}
            </span>
          )}
        </div>

        <h4 className="font-heading font-bold text-base text-brand-text-primary dark:text-dark-text-primary">
          {item.name}
        </h4>

        <div className="font-heading font-extrabold text-brand-forest dark:text-brand-green text-base">
          ₹{item.price}
        </div>

        {item.description && (
          <p className="text-xs text-brand-text-secondary dark:text-dark-text-secondary line-clamp-2 max-w-md pt-0.5">
            {item.description}
          </p>
        )}
      </div>

      {/* Right Action / Quantity Selector */}
      <div className="w-full sm:w-auto flex sm:flex-col items-center justify-between sm:justify-center gap-2">
        {quantity > 0 ? (
          <div className="flex items-center bg-brand-forest text-brand-mint rounded-2xl p-1 shadow-soft">
            <button
              onClick={() => handleUpdateQuantity(-1)}
              className="p-1.5 hover:bg-white/10 rounded-xl transition-colors"
              title="Decrease quantity"
            >
              <Minus className="w-3.5 h-3.5" />
            </button>
            <span className="px-3 font-heading font-bold text-sm text-brand-green">
              {quantity}
            </span>
            <button
              onClick={() => handleUpdateQuantity(1)}
              className="p-1.5 hover:bg-white/10 rounded-xl transition-colors"
              title="Increase quantity"
            >
              <Plus className="w-3.5 h-3.5" />
            </button>
          </div>
        ) : (
          <button
            onClick={handleAddToCart}
            disabled={!item.is_available}
            className={`w-full sm:w-28 py-2 px-4 rounded-2xl font-bold text-xs uppercase tracking-wider transition-all transform active:scale-95 shadow-soft ${
              item.is_available
                ? 'bg-brand-mint text-brand-forest border border-brand-green/40 hover:bg-brand-green hover:border-transparent dark:bg-dark-surface dark:text-brand-mint'
                : 'bg-gray-100 text-gray-400 cursor-not-allowed border border-gray-200'
            }`}
          >
            {item.is_available ? '+ ADD' : 'Out of Stock'}
          </button>
        )}
      </div>
    </div>
  );
};
