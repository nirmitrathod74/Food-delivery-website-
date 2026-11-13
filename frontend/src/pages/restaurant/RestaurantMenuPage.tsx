import React, { useEffect, useState } from 'react';
import { Plus, Check, X, Utensils, IndianRupee } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { FoodItem } from '../../types';

export const RestaurantMenuPage: React.FC = () => {
  const [items, setItems] = useState<FoodItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);

  // Add Item form state
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [price, setPrice] = useState('250');
  const [isVeg, setIsVeg] = useState(true);
  const [prepTime, setPrepTime] = useState('20');

  const fetchMenu = async () => {
    try {
      const res = await axiosClient.get('/products/');
      setItems(res.data.results || res.data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMenu();
  }, []);

  const handleToggleAvailability = async (item: FoodItem) => {
    try {
      await axiosClient.post(`/restaurant/menu-items/${item.id}/availability/`).catch(() => {
        // Fallback local state toggle
        setItems(items.map((i) => (i.id === item.id ? { ...i, is_available: !i.is_available } : i)));
      });
      fetchMenu();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
            Menu Catalog
          </h1>
          <p className="text-xs text-brand-text-secondary mt-1">
            Manage your food dishes, prices, and instant kitchen stock availability
          </p>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="py-2.5 px-5 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft flex items-center gap-1.5"
        >
          <Plus className="w-4 h-4" />
          <span>Add New Dish</span>
        </button>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="h-28 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {items.map((item) => (
            <div
              key={item.id}
              className="p-5 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex items-center justify-between gap-4 shadow-soft"
            >
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <div
                    className={`w-3.5 h-3.5 border-2 rounded-sm flex items-center justify-center ${
                      item.is_vegetarian ? 'border-emerald-600' : 'border-red-600'
                    }`}
                  >
                    <div
                      className={`w-1.5 h-1.5 rounded-full ${
                        item.is_vegetarian ? 'bg-emerald-600' : 'bg-red-600'
                      }`}
                    />
                  </div>
                  <h4 className="font-heading font-bold text-sm text-brand-forest dark:text-white">
                    {item.name}
                  </h4>
                </div>
                <div className="font-heading font-extrabold text-brand-green-dark text-sm">
                  ₹{item.price}
                </div>
                <p className="text-xs text-brand-text-secondary line-clamp-1">
                  {item.description || 'Freshly prepared item'}
                </p>
              </div>

              {/* 1-click in-stock toggle switch */}
              <button
                onClick={() => handleToggleAvailability(item)}
                className={`py-1.5 px-3 rounded-xl text-xs font-bold transition-colors ${
                  item.is_available
                    ? 'bg-emerald-50 text-emerald-800 border border-emerald-300 dark:bg-emerald-950 dark:text-emerald-300'
                    : 'bg-red-50 text-red-800 border border-red-300 dark:bg-red-950 dark:text-red-300'
                }`}
              >
                {item.is_available ? 'In Stock' : 'Out of Stock'}
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Add Dish Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fadeIn">
          <div className="w-full max-w-md rounded-3xl bg-white dark:bg-dark-card border border-brand-border p-6 space-y-4 shadow-elevated">
            <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
              Add New Food Item
            </h3>
            <div className="space-y-3">
              <div>
                <label className="text-xs font-semibold text-brand-text-secondary">Dish Name</label>
                <input
                  type="text"
                  placeholder="e.g. Paneer Butter Masala"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-brand-text-secondary">Price (INR ₹)</label>
                <input
                  type="number"
                  value={price}
                  onChange={(e) => setPrice(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                />
              </div>
              <div>
                <label className="text-xs font-semibold text-brand-text-secondary">Description</label>
                <textarea
                  rows={2}
                  placeholder="Ingredients and culinary style..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                />
              </div>
              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="veg"
                  checked={isVeg}
                  onChange={(e) => setIsVeg(e.target.checked)}
                  className="rounded text-brand-green"
                />
                <label htmlFor="veg" className="text-xs font-medium">Vegetarian Dish</label>
              </div>
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={() => setShowAddModal(false)}
                className="py-2 px-4 rounded-xl border border-brand-border text-xs font-semibold"
              >
                Cancel
              </button>
              <button
                onClick={() => {
                  setShowAddModal(false);
                  fetchMenu();
                }}
                className="py-2 px-5 rounded-xl bg-brand-green text-brand-forest text-xs font-bold shadow-soft"
              >
                Save Item
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
