import React from 'react';
import { Link } from 'react-router-dom';
import { Star, Clock, IndianRupee, MapPin } from 'lucide-react';
import { Restaurant } from '../../types';

interface RestaurantCardProps {
  restaurant: Restaurant;
}

export const RestaurantCard: React.FC<RestaurantCardProps> = ({ restaurant }) => {
  return (
    <Link
      to={`/restaurants/${restaurant.slug || restaurant.id}`}
      className="group block rounded-3xl bg-white dark:bg-dark-card border border-brand-border dark:border-dark-border overflow-hidden hover:shadow-card hover:-translate-y-1 transition-all duration-300"
    >
      {/* Cover / Image Banner */}
      <div className="relative h-48 w-full bg-gradient-to-tr from-brand-mint to-brand-green/30 dark:from-dark-surface dark:to-brand-forest overflow-hidden flex items-center justify-center">
        {restaurant.cover_image ? (
          <img
            src={restaurant.cover_image}
            alt={restaurant.name}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
          />
        ) : (
          <div className="flex flex-col items-center text-brand-forest dark:text-brand-mint/60 p-4 text-center">
            <span className="font-heading font-black text-4xl opacity-20">BiteMint</span>
            <span className="text-xs font-semibold mt-1">{restaurant.name}</span>
          </div>
        )}

        {/* Operating status badge */}
        {!restaurant.is_open && (
          <div className="absolute inset-0 bg-black/60 backdrop-blur-[2px] flex items-center justify-center">
            <span className="px-3 py-1 rounded-full bg-red-600 text-white font-bold text-xs uppercase tracking-wider">
              Currently Closed
            </span>
          </div>
        )}

        {/* Top Badges */}
        <div className="absolute top-3 left-3 flex flex-wrap gap-1.5">
          {restaurant.cuisines?.slice(0, 2).map((c, idx) => (
            <span
              key={idx}
              className="px-2.5 py-1 rounded-full text-[11px] font-bold bg-white/95 dark:bg-dark-bg/95 text-brand-forest dark:text-brand-mint backdrop-blur-sm shadow-sm"
            >
              {c}
            </span>
          ))}
        </div>

        {/* Rating Pill */}
        <div className="absolute bottom-3 right-3 flex items-center gap-1 px-2.5 py-1 rounded-full bg-brand-green text-brand-forest font-bold text-xs shadow-soft">
          <Star className="w-3.5 h-3.5 fill-brand-forest" />
          <span>{restaurant.rating}</span>
        </div>
      </div>

      {/* Body Information */}
      <div className="p-5">
        <h3 className="font-heading font-bold text-lg text-brand-text-primary dark:text-dark-text-primary group-hover:text-brand-green-dark transition-colors line-clamp-1">
          {restaurant.name}
        </h3>
        
        <p className="text-xs text-brand-text-secondary dark:text-dark-text-secondary mt-1 line-clamp-1">
          {restaurant.description || `${restaurant.city} • Fresh multi-course delicacies`}
        </p>

        <div className="mt-4 pt-3 border-t border-brand-border/70 dark:border-dark-border/70 flex items-center justify-between text-xs text-brand-text-secondary dark:text-dark-text-secondary">
          <span className="flex items-center gap-1 font-medium">
            <Clock className="w-3.5 h-3.5 text-brand-green-dark" />
            {restaurant.estimated_delivery_time} mins
          </span>

          <span className="flex items-center gap-1 font-medium">
            <IndianRupee className="w-3.5 h-3.5 text-brand-green-dark" />
            Min ₹{restaurant.minimum_order_amount}
          </span>

          <span className="flex items-center gap-1 font-medium">
            <MapPin className="w-3.5 h-3.5 text-brand-green-dark" />
            {restaurant.city}
          </span>
        </div>
      </div>
    </Link>
  );
};
