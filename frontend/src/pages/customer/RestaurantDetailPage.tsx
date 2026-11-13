import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Star, Clock, IndianRupee, MapPin, Phone, ShieldCheck, Check } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { Restaurant, FoodItem, MenuCategory } from '../../types';
import { ProductCard } from '../../components/cards/ProductCard';

export const RestaurantDetailPage: React.FC = () => {
  const { slug } = useParams<{ slug: string }>();
  const [restaurant, setRestaurant] = useState<Restaurant | null>(null);
  const [foodItems, setFoodItems] = useState<FoodItem[]>([]);
  const [categories, setCategories] = useState<MenuCategory[]>([]);
  const [selectedCategory, setSelectedCategory] = useState<string>('ALL');
  const [vegOnly, setVegOnly] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchRestaurantAndMenu = async () => {
      setLoading(true);
      try {
        const restrRes = await axiosClient.get(`/restaurants/${slug}/`);
        setRestaurant(restrRes.data);

        // Fetch products for this restaurant
        const productsRes = await axiosClient.get(`/products/?restaurant=${slug}`);
        setFoodItems(productsRes.data.results || []);

        // Fetch categories
        const catRes = await axiosClient.get(`/categories/?restaurant=${slug}`);
        setCategories(catRes.data.results || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    if (slug) {
      fetchRestaurantAndMenu();
    }
  }, [slug]);

  const filteredItems = foodItems.filter((item) => {
    if (selectedCategory !== 'ALL' && item.category !== selectedCategory) return false;
    if (vegOnly && !item.is_vegetarian) return false;
    return true;
  });

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 py-12">
        <div className="h-64 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
      </div>
    );
  }

  if (!restaurant) {
    return (
      <div className="max-w-md mx-auto text-center py-20">
        <h2 className="text-xl font-bold">Restaurant Not Found</h2>
        <Link to="/restaurants" className="text-brand-green mt-2 inline-block">Browse all restaurants</Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* 1. Header Banner */}
      <div className="rounded-3xl bg-white dark:bg-dark-card border border-brand-border dark:border-dark-border overflow-hidden shadow-card">
        <div className="h-48 sm:h-64 bg-gradient-to-r from-brand-forest to-brand-green/40 p-8 flex flex-col justify-end text-white relative">
          <div className="relative z-10 space-y-1">
            <div className="flex flex-wrap gap-2 mb-2">
              {restaurant.cuisines?.map((c, i) => (
                <span key={i} className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-white/20 backdrop-blur-md">
                  {c}
                </span>
              ))}
            </div>
            <h1 className="font-heading font-extrabold text-3xl sm:text-4xl">{restaurant.name}</h1>
            <p className="text-xs sm:text-sm text-brand-mint/90 max-w-xl">{restaurant.description}</p>
          </div>
        </div>

        {/* Info stats strip */}
        <div className="p-6 flex flex-wrap items-center justify-between gap-4 border-t border-brand-border dark:border-dark-border">
          <div className="flex items-center gap-6 text-sm">
            <div className="flex items-center gap-1.5 font-bold text-brand-forest dark:text-brand-mint">
              <Star className="w-4 h-4 text-brand-yellow fill-brand-yellow" />
              <span>{restaurant.rating}</span>
              <span className="text-xs text-brand-text-secondary font-normal">({restaurant.total_reviews} reviews)</span>
            </div>

            <div className="flex items-center gap-1.5 text-brand-text-secondary">
              <Clock className="w-4 h-4 text-brand-green-dark" />
              <span>{restaurant.estimated_delivery_time} mins</span>
            </div>

            <div className="flex items-center gap-1.5 text-brand-text-secondary">
              <IndianRupee className="w-4 h-4 text-brand-green-dark" />
              <span>Min order ₹{restaurant.minimum_order_amount}</span>
            </div>

            <div className="hidden sm:flex items-center gap-1.5 text-brand-text-secondary">
              <MapPin className="w-4 h-4 text-brand-green-dark" />
              <span>{restaurant.address}, {restaurant.city} ({restaurant.postal_code})</span>
            </div>
          </div>

          {/* Pure Veg filter toggle */}
          <button
            onClick={() => setVegOnly(!vegOnly)}
            className={`flex items-center gap-2 px-4 py-2 rounded-2xl text-xs font-bold border transition-all ${
              vegOnly
                ? 'bg-emerald-50 border-emerald-500 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-200'
                : 'border-brand-border text-brand-text-secondary hover:border-brand-green'
            }`}
          >
            <div className={`w-3.5 h-3.5 border-2 border-emerald-600 rounded-sm flex items-center justify-center`}>
              <div className="w-1.5 h-1.5 bg-emerald-600 rounded-full" />
            </div>
            <span>Pure Veg Only</span>
          </button>
        </div>
      </div>

      {/* 2. Menu Navigation & Food Items */}
      <div className="space-y-6">
        <div className="flex items-center justify-between border-b border-brand-border pb-4">
          <h2 className="font-heading font-extrabold text-2xl text-brand-forest dark:text-white">
            Menu ({filteredItems.length} dishes)
          </h2>
        </div>

        {filteredItems.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {filteredItems.map((item) => (
              <ProductCard key={item.id} item={item} />
            ))}
          </div>
        ) : (
          <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border">
            <p className="text-sm text-brand-text-secondary">No items match the selected filter.</p>
          </div>
        )}
      </div>
    </div>
  );
};
