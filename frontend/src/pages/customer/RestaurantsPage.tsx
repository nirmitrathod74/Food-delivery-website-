import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, Filter, SlidersHorizontal, MapPin } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { Restaurant, Cuisine } from '../../types';
import { RestaurantCard } from '../../components/cards/RestaurantCard';

export const RestaurantsPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [cuisines, setCuisines] = useState<Cuisine[]>([]);
  const [loading, setLoading] = useState(true);

  const selectedCuisine = searchParams.get('cuisine') || '';
  const search = searchParams.get('search') || '';
  const selectedCity = searchParams.get('city') || '';

  useEffect(() => {
    const fetchCuisines = async () => {
      try {
        const res = await axiosClient.get('/cuisines/');
        setCuisines(res.data || []);
      } catch (err) {
        console.error(err);
      }
    };
    fetchCuisines();
  }, []);

  useEffect(() => {
    const fetchRestaurants = async () => {
      setLoading(true);
      try {
        const params: any = {};
        if (selectedCuisine) params.cuisine = selectedCuisine;
        if (search) params.search = search;
        if (selectedCity) params.city = selectedCity;

        const res = await axiosClient.get('/restaurants/', { params });
        setRestaurants(res.data.results || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchRestaurants();
  }, [selectedCuisine, search, selectedCity]);

  const handleCuisineToggle = (slug: string) => {
    if (selectedCuisine === slug) {
      searchParams.delete('cuisine');
    } else {
      searchParams.set('cuisine', slug);
    }
    setSearchParams(searchParams);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Header */}
      <div>
        <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-brand-forest dark:text-white">
          All Restaurants
        </h1>
        <p className="text-sm text-brand-text-secondary mt-1">
          Discover {restaurants.length} approved culinary kitchens near you
        </p>
      </div>

      {/* Filter & Cuisine Chips */}
      <div className="flex items-center gap-2 overflow-x-auto pb-2 scrollbar-none">
        <button
          onClick={() => {
            searchParams.delete('cuisine');
            setSearchParams(searchParams);
          }}
          className={`px-4 py-2 rounded-full text-xs font-bold whitespace-nowrap transition-colors ${
            !selectedCuisine
              ? 'bg-brand-forest text-brand-green'
              : 'bg-white dark:bg-dark-card border border-brand-border text-brand-text-secondary hover:border-brand-green'
          }`}
        >
          All Cuisines
        </button>

        {cuisines.map((c) => (
          <button
            key={c.id}
            onClick={() => handleCuisineToggle(c.slug)}
            className={`px-4 py-2 rounded-full text-xs font-bold whitespace-nowrap transition-colors ${
              selectedCuisine === c.slug
                ? 'bg-brand-forest text-brand-green'
                : 'bg-white dark:bg-dark-card border border-brand-border text-brand-text-secondary hover:border-brand-green'
            }`}
          >
            {c.name}
          </button>
        ))}
      </div>

      {/* Restaurant Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map((n) => (
            <div key={n} className="h-72 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : restaurants.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {restaurants.map((r) => (
            <RestaurantCard key={r.id} restaurant={r} />
          ))}
        </div>
      ) : (
        <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border max-w-md mx-auto space-y-3">
          <div className="text-4xl">🍽️</div>
          <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
            No restaurants found
          </h3>
          <p className="text-xs text-brand-text-secondary">
            Try adjusting your search criteria or switching cuisine filters.
          </p>
        </div>
      )}
    </div>
  );
};
