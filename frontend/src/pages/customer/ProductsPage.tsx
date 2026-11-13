import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Search, Filter } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { FoodItem } from '../../types';
import { ProductCard } from '../../components/cards/ProductCard';

export const ProductsPage: React.FC = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const [products, setProducts] = useState<FoodItem[]>([]);
  const [loading, setLoading] = useState(true);

  const [vegOnly, setVegOnly] = useState(false);
  const [veganOnly, setVeganOnly] = useState(false);
  const [search, setSearch] = useState('');

  useEffect(() => {
    const fetchProducts = async () => {
      setLoading(true);
      try {
        const params: any = {};
        if (vegOnly) params.is_vegetarian = 'true';
        if (veganOnly) params.is_vegan = 'true';
        if (search) params.search = search;

        const res = await axiosClient.get('/products/', { params });
        setProducts(res.data.results || res.data || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchProducts();
  }, [vegOnly, veganOnly, search]);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div>
        <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-brand-forest dark:text-white">
          Explore Popular Dishes
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Handcrafted dishes across top rated restaurants
        </p>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setVegOnly(!vegOnly)}
            className={`px-4 py-2 rounded-full text-xs font-bold border transition-colors ${
              vegOnly ? 'bg-emerald-600 text-white border-emerald-600' : 'bg-white dark:bg-dark-card border-brand-border text-brand-text-secondary'
            }`}
          >
            🌱 Pure Veg
          </button>
          <button
            onClick={() => setVeganOnly(!veganOnly)}
            className={`px-4 py-2 rounded-full text-xs font-bold border transition-colors ${
              veganOnly ? 'bg-emerald-700 text-white border-emerald-700' : 'bg-white dark:bg-dark-card border-brand-border text-brand-text-secondary'
            }`}
          >
            🥑 100% Vegan
          </button>
        </div>

        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 text-brand-text-secondary absolute left-3.5 top-3" />
          <input
            type="text"
            placeholder="Search dishes..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-10 pr-3 py-2 text-xs rounded-full border border-brand-border bg-white dark:bg-dark-card focus:outline-none"
          />
        </div>
      </div>

      {/* Dishes Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2, 3, 4, 5, 6].map((n) => (
            <div key={n} className="h-32 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : products.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {products.map((item) => (
            <ProductCard key={item.id} item={item} />
          ))}
        </div>
      ) : (
        <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border">
          <p className="text-sm text-brand-text-secondary">No dishes match your filter.</p>
        </div>
      )}
    </div>
  );
};
