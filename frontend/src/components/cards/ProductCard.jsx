import React, { useState } from 'react';
import { Plus, Minus, Loader2 } from 'lucide-react';
import DietaryMark from '../common/DietaryMark';
import { formatMoney } from '../../lib/money';
import { useCart } from '../../context/CartContext';
import { getDishPhoto } from '../../lib/dishImages';

/**
 * Premium Commercial Food Item Card.
 *
 * Requirements:
 * - Food information on left, authentic food photography on right (112-128px square)
 * - Quantity controls positioned cleanly below image with NO OVERLAP
 * - FSSAI Dietary mark above dish name
 * - Prominent price in INR, clear readable description
 * - Compact, elegant card layout with pure-white background (#FFFFFF)
 */
export default function ProductCard({ item, restaurant, onCustomize }) {
  const { cart, addItem, updateQuantity, removeItem } = useCart();
  const [isUpdating, setIsUpdating] = useState(false);
  const [imgError, setImgError] = useState(false);

  if (!item) return null;

  const isVeg = item.is_vegetarian ?? true;
  const isAvailable = item.is_available ?? true;
  const hasCustomizations = item.addons?.length > 0 || item.addon_groups?.length > 0;

  // Real food photography: use item.image if valid external URL, else authentic local dish photo
  const localFallback = getDishPhoto(item.name, item.slug);
  const rawImage = item.image;
  const hasValidRawImage =
    rawImage &&
    typeof rawImage === 'string' &&
    rawImage.startsWith('http') &&
    !rawImage.includes('localhost') &&
    !rawImage.includes('127.0.0.1');

  const photoUrl = imgError || !hasValidRawImage ? localFallback : rawImage;

  // Match cart item by food_item_id or product_id
  const cartItem = cart?.items?.find(
    (i) => (i.food_item_id || i.product_id || i.product?.id) === item.id
  );
  const quantity = cartItem?.quantity || 0;

  const handleAdd = async () => {
    if (!isAvailable || isUpdating) return;
    if (hasCustomizations && onCustomize) {
      onCustomize(item);
      return;
    }

    try {
      setIsUpdating(true);
      await addItem(item, restaurant, 1);
    } catch (err) {
      console.error('Failed to add item to cart:', err);
    } finally {
      setIsUpdating(false);
    }
  };

  const handleIncrement = async () => {
    if (isUpdating) return;
    try {
      setIsUpdating(true);
      if (cartItem) {
        await updateQuantity(cartItem.id, quantity + 1);
      } else {
        await handleAdd();
      }
    } finally {
      setIsUpdating(false);
    }
  };

  const handleDecrement = async () => {
    if (isUpdating || !cartItem) return;
    try {
      setIsUpdating(true);
      if (quantity <= 1) {
        await removeItem(cartItem.id);
      } else {
        await updateQuantity(cartItem.id, quantity - 1);
      }
    } finally {
      setIsUpdating(false);
    }
  };

  return (
    <article className="p-4 sm:p-5 rounded-2xl bg-white border border-border-subtle shadow-xs hover:border-border-control transition-all duration-200 flex items-start justify-between gap-4 select-none">
      {/* Left Column: Dish Details */}
      <div className="flex-1 min-w-0 pr-1 space-y-1">
        {/* Row 1: Veg / Non-Veg Indicator + Tags */}
        <div className="flex items-center gap-2 mb-0.5 flex-wrap">
          <DietaryMark isVeg={isVeg} size={15} />

          {item.is_bestseller && (
            <span className="text-[10px] font-bold tracking-wider uppercase text-amber-800 bg-amber-50 border border-amber-200/80 px-2 py-0.5 rounded-sm">
              Bestseller
            </span>
          )}

          {item.is_vegan && (
            <span className="text-[10px] font-semibold tracking-wider uppercase text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded-sm border border-emerald-200/80">
              Vegan
            </span>
          )}
        </div>

        {/* Row 2: Dish Name */}
        <h3 className="font-heading font-semibold text-base sm:text-[17px] text-ink leading-snug tracking-tight">
          {item.name}
        </h3>

        {/* Row 3: Price in INR */}
        <div className="font-sans font-bold text-sm sm:text-base text-ink tabular-nums pt-0.5">
          {formatMoney(item.price)}
        </div>

        {/* Row 4: Description */}
        {item.description && (
          <p className="text-xs sm:text-[13px] text-ink-muted leading-relaxed line-clamp-2 max-w-xl font-sans pt-1">
            {item.description}
          </p>
        )}

        {hasCustomizations && (
          <button
            type="button"
            onClick={() => onCustomize && onCustomize(item)}
            className="text-[11px] font-semibold text-primary hover:text-primary-hover hover:underline pt-1 inline-block"
          >
            Customizable &bull; View options
          </button>
        )}
      </div>

      {/* Right Column: Dish Photo & Quantity Controls (NO OVERLAP) */}
      <div className="shrink-0 flex flex-col items-center gap-2.5">
        {/* Image Container: 112px on mobile, 120px on desktop */}
        <div className="w-28 h-28 sm:w-[120px] sm:h-[120px] rounded-xl overflow-hidden border border-border-subtle bg-surface-sunken relative shadow-xs">
          <img
            src={photoUrl}
            alt={item.name}
            loading="lazy"
            onError={() => setImgError(true)}
            className="w-full h-full object-cover transition-transform duration-300 hover:scale-105"
          />

          {!isAvailable && (
            <div className="absolute inset-0 bg-ink/65 backdrop-blur-[1px] flex items-center justify-center text-white text-[11px] font-semibold uppercase tracking-wider">
              Sold Out
            </div>
          )}
        </div>

        {/* Action Button: Positioned below image with NO OVERLAP */}
        <div className="w-28 sm:w-[120px] flex justify-center">
          {!isAvailable ? (
            <span className="w-full py-1.5 text-center rounded-sm bg-surface-sunken text-ink-muted border border-border-control text-[11px] font-medium uppercase tracking-wider">
              Unavailable
            </span>
          ) : quantity === 0 ? (
            <button
              type="button"
              onClick={handleAdd}
              disabled={isUpdating}
              aria-label={`Add ${item.name} to cart`}
              className="w-full h-8 inline-flex items-center justify-center gap-1 font-heading font-bold text-xs uppercase tracking-wider rounded-sm border-2 border-primary bg-white text-primary hover:bg-primary hover:text-white active:scale-95 shadow-xs hover:shadow-soft transition-all duration-180 cursor-pointer"
            >
              {isUpdating ? (
                <Loader2 size={13} className="animate-spin text-primary" />
              ) : (
                <>
                  <span>ADD</span>
                  <Plus size={13} strokeWidth={2.5} />
                </>
              )}
            </button>
          ) : (
            /* Active Stepper [- qty +] */
            <div
              className="w-full h-8 inline-flex items-center justify-between rounded-sm border-2 border-primary bg-primary text-white shadow-soft transition-all duration-180"
              role="group"
              aria-label="Item quantity controls"
            >
              <button
                type="button"
                onClick={handleDecrement}
                disabled={isUpdating}
                aria-label="Decrease quantity"
                className="w-8 h-full flex items-center justify-center hover:bg-white/20 active:bg-white/30 rounded-l-sm transition-colors cursor-pointer"
              >
                <Minus size={13} strokeWidth={2.5} />
              </button>

              <span
                aria-live="polite"
                className="font-heading font-bold text-xs tabular-nums text-center px-1"
              >
                {isUpdating ? <Loader2 size={11} className="animate-spin inline" /> : quantity}
              </span>

              <button
                type="button"
                onClick={handleIncrement}
                disabled={isUpdating}
                aria-label="Increase quantity"
                className="w-8 h-full flex items-center justify-center hover:bg-white/20 active:bg-white/30 rounded-r-sm transition-colors cursor-pointer"
              >
                <Plus size={13} strokeWidth={2.5} />
              </button>
            </div>
          )}
        </div>
      </div>
    </article>
  );
}
