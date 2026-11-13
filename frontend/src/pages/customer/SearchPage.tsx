import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, Utensils, Store } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { Restaurant, FoodItem } from '../../types';
import { RestaurantCard } from '../../components/cards/RestaurantCard';
import { ProductCard } from '../../components/cards/ProductCard';

export const SearchPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const query = searchParams.get('q') || '';
  const [searchInput, setSearchInput] = useState(query);

  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [foodItems, setFoodItems] = useState<FoodItem[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (query.trim().length >= 2) {
      setLoading(true);
      axiosClient
        .get(`/search/?q=${encodeURIComponent(query)}`)
        .then((res) => {
          setRestaurants(res.data.restaurants || []);
          setFoodItems(res.data.food_items || []);
        })
        .catch(console.error)
        .finally(() => setLoading(false));
    }
  }, [query]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchInput.trim()) {
      setSearchParams({ q: searchInput.trim() });
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Search Bar */}
      <form onSubmit={handleSearchSubmit} className="max-w-2xl mx-auto relative">
        <input
          type="text"
          placeholder="Search for restaurants, biryani, burgers or salads..."
          value={searchInput}
          onChange={(e) => setSearchInput(e.target.value)}
          className="w-full pl-12 pr-4 py-3.5 rounded-full text-base bg-white dark:bg-dark-card border border-brand-border dark:border-dark-border focus:outline-none focus:border-brand-green shadow-soft"
        />
        <Search className="w-5 h-5 text-brand-green-dark absolute left-4 top-4" />
      </form>

      {query && (
        <div className="text-center">
          <h2 className="font-heading font-extrabold text-2xl text-brand-forest dark:text-white">
            Results for "{query}"
          </h2>
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="h-28 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="space-y-12">
          {/* Restaurant matches */}
          {restaurants.length > 0 && (
            <div className="space-y-4">
              <div className="flex items-center gap-2 text-base font-bold text-brand-forest dark:text-white">
                <Store className="w-5 h-5 text-brand-green-dark" />
                <span>Matching Restaurants ({restaurants.length})</span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {restaurants.map((r) => (
                  <RestaurantCard key={r.id} restaurant={r} />
                ))}
              </div>
            </div>
          )}

          {/* Food item matches */}
          {foodItems.length > 0 && (
            <div className="space-y-4">
              <div className="flex items-center gap-2 text-base font-bold text-brand-forest dark:text-white">
                <Utensils className="w-5 h-5 text-brand-green-dark" />
                <span>Matching Dishes ({foodItems.length})</span>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {foodItems.map((item) => (
                  <ProductCard key={item.id} item={item} />
                ))}
              </div>
            </div>
          )}

          {!loading && query && restaurants.length === 0 && foodItems.length === 0 && (
            <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border max-w-md mx-auto space-y-3">
              <div className="text-4xl">🔍</div>
              <h3 className="font-heading font-bold text-lg">No matches found</h3>
              <p className="text-xs text-brand-text-secondary">
                We couldn't find any dishes or restaurants matching "{query}". Try checking your spelling or searching for another dish.
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
