import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Search, ArrowRight, ShieldCheck, Clock, Award, Sparkles, UtensilsCrossed } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { Restaurant, Cuisine } from '../../types';
import { RestaurantCard } from '../../components/cards/RestaurantCard';

export const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [cuisines, setCuisines] = useState<Cuisine[]>([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [restrRes, cuisRes] = await Promise.all([
          axiosClient.get('/restaurants/?page_size=6'),
          axiosClient.get('/cuisines/'),
        ]);
        setRestaurants(restrRes.data.results || []);
        setCuisines(cuisRes.data || []);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (search.trim()) {
      navigate(`/search?q=${encodeURIComponent(search.trim())}`);
    }
  };

  return (
    <div className="space-y-16 pb-20">
      
      {/* 1. Hero Section on Pale Mint Background */}
      <section className="bg-brand-mint dark:bg-dark-surface border-b border-brand-border dark:border-dark-border py-16 lg:py-24 transition-colors">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
            
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/80 dark:bg-dark-card border border-brand-green/30 text-xs font-bold text-brand-forest dark:text-brand-mint shadow-sm">
                <Sparkles className="w-3.5 h-3.5 text-brand-green-dark" />
                <span>Zero-Cost Multi-Restaurant Platform</span>
              </div>

              <h1 className="font-heading font-extrabold text-4xl sm:text-5xl lg:text-6xl text-brand-forest dark:text-white leading-[1.15] tracking-tight">
                Taste the <span className="text-brand-green-dark dark:text-brand-green">finest</span> culinary craft, delivered{' '}
                <span className="bg-brand-yellow px-3 py-0.5 rounded-2xl text-brand-forest shadow-sm inline-block transform -rotate-1">
                  insanely fresh
                </span>
                .
              </h1>

              <p className="text-base sm:text-lg text-brand-text-secondary dark:text-dark-text-secondary max-w-xl leading-relaxed">
                Explore handcrafted biryanis, authentic Punjabi curries, wood-fired pizzas and clean organic bowls from top-tier vetted restaurants in your neighborhood.
              </p>

              {/* Prominent Search Bar */}
              <form onSubmit={handleSearch} className="max-w-xl flex items-center bg-white dark:bg-dark-card p-2 rounded-3xl shadow-card border border-brand-border dark:border-dark-border">
                <div className="pl-3 text-brand-text-secondary">
                  <Search className="w-5 h-5 text-brand-green-dark" />
                </div>
                <input
                  type="text"
                  placeholder="What are you craving today? (e.g. Biryani, Paneer...)"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="flex-1 px-4 py-2.5 text-sm bg-transparent border-none focus:outline-none text-brand-text-primary dark:text-dark-text-primary placeholder:text-brand-text-secondary"
                />
                <button
                  type="submit"
                  className="py-3 px-6 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft transition-all"
                >
                  Find Food
                </button>
              </form>

              {/* Genuine Platform Statistics */}
              <div className="pt-6 grid grid-cols-3 gap-6 border-t border-brand-forest/10 dark:border-white/10 max-w-lg">
                <div>
                  <div className="font-heading font-extrabold text-2xl text-brand-forest dark:text-brand-green">
                    100%
                  </div>
                  <div className="text-xs text-brand-text-secondary font-medium">Vetted Kitchens</div>
                </div>
                <div>
                  <div className="font-heading font-extrabold text-2xl text-brand-forest dark:text-brand-green">
                    30 mins
                  </div>
                  <div className="text-xs text-brand-text-secondary font-medium">Average Delivery</div>
                </div>
                <div>
                  <div className="font-heading font-extrabold text-2xl text-brand-forest dark:text-brand-green">
                    ₹0 API
                  </div>
                  <div className="text-xs text-brand-text-secondary font-medium">Open Technology</div>
                </div>
              </div>

            </div>

            {/* Hero Visual Card / Illustration */}
            <div className="lg:col-span-5 relative">
              <div className="w-full aspect-square rounded-3xl bg-gradient-to-br from-brand-forest to-brand-green/30 p-8 flex flex-col justify-between text-white shadow-elevated relative overflow-hidden group">
                <div className="relative z-10 flex items-center justify-between">
                  <span className="px-3 py-1 rounded-full bg-white/20 backdrop-blur-md text-xs font-bold">
                    🚀 Live Kitchen Stream
                  </span>
                  <span className="text-xs font-mono text-brand-yellow font-bold">GPS Tracking</span>
                </div>

                <div className="relative z-10 space-y-2">
                  <h3 className="font-heading font-black text-3xl leading-tight">
                    Hyderabadi Dum Biryani & Kebabs
                  </h3>
                  <p className="text-xs text-brand-mint/80">
                    Slow-cooked in sealed clay pots with aged basmati and royal saffron.
                  </p>
                  <div className="pt-2 flex items-center gap-2">
                    <span className="text-brand-green font-bold text-xl">₹320</span>
                    <span className="text-xs line-through text-white/50">₹400</span>
                    <span className="text-xs bg-brand-yellow text-brand-forest font-bold px-2 py-0.5 rounded-full">
                      WELCOME50 Applicable
                    </span>
                  </div>
                </div>

                {/* Decorative background circle */}
                <div className="absolute -bottom-10 -right-10 w-64 h-64 bg-brand-green/20 rounded-full blur-2xl pointer-events-none" />
              </div>
            </div>

          </div>
        </div>
      </section>

      {/* 2. Popular Cuisines & Categories */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <span className="text-xs font-bold uppercase tracking-widest text-brand-green-dark">
              Explore Cuisines
            </span>
            <h2 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white mt-1">
              Popular Categories
            </h2>
          </div>
          <Link
            to="/restaurants"
            className="text-xs font-bold uppercase tracking-wider text-brand-forest dark:text-brand-green flex items-center gap-1 hover:underline"
          >
            <span>View All</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-4">
          {cuisines.map((c) => (
            <Link
              key={c.id}
              to={`/restaurants?cuisine=${c.slug}`}
              className="group p-4 rounded-3xl bg-white dark:bg-dark-card border border-brand-border dark:border-dark-border text-center hover:shadow-card hover:-translate-y-1 transition-all"
            >
              <div className="w-12 h-12 mx-auto rounded-2xl bg-brand-mint dark:bg-dark-surface flex items-center justify-center text-brand-green-dark font-heading font-bold text-lg group-hover:scale-110 transition-transform">
                🍳
              </div>
              <span className="block mt-2.5 font-heading font-bold text-xs text-brand-text-primary dark:text-dark-text-primary group-hover:text-brand-green-dark transition-colors">
                {c.name}
              </span>
            </Link>
          ))}
        </div>
      </section>

      {/* 3. Featured & Approved Restaurants */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between mb-8">
          <div>
            <span className="text-xs font-bold uppercase tracking-widest text-brand-green-dark">
              Handpicked Flavors
            </span>
            <h2 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white mt-1">
              Top Rated Restaurants
            </h2>
          </div>
          <Link
            to="/restaurants"
            className="text-xs font-bold uppercase tracking-wider text-brand-forest dark:text-brand-green flex items-center gap-1 hover:underline"
          >
            <span>Browse Full Directory</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[1, 2, 3].map((n) => (
              <div key={n} className="h-72 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {restaurants.map((restr) => (
              <RestaurantCard key={restr.id} restaurant={restr} />
            ))}
          </div>
        )}
      </section>

      {/* 4. Promotional Banner */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="rounded-3xl bg-brand-forest text-brand-mint p-8 sm:p-12 border border-brand-green/30 relative overflow-hidden flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="space-y-3 max-w-xl">
            <span className="px-3 py-1 rounded-full bg-brand-yellow text-brand-forest font-bold text-xs uppercase tracking-wider">
              Exclusive Welcome Offer
            </span>
            <h3 className="font-heading font-black text-2xl sm:text-4xl text-white">
              Get 50% OFF on your very first order!
            </h3>
            <p className="text-xs sm:text-sm text-brand-mint/80">
              Apply code <strong className="font-mono text-brand-yellow text-base">WELCOME50</strong> during checkout. Minimum order value ₹149. Valid on all approved kitchens.
            </p>
          </div>

          <Link
            to="/restaurants"
            className="py-3.5 px-8 rounded-full bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-sm uppercase tracking-wider shadow-card transition-all whitespace-nowrap"
          >
            Order Now
          </Link>
        </div>
      </section>

      {/* 5. Closing Yellow CTA Banner */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="rounded-3xl bg-brand-yellow text-brand-forest p-8 sm:p-12 text-center space-y-4 shadow-card">
          <h3 className="font-heading font-black text-2xl sm:text-4xl tracking-tight">
            Ready to taste the difference?
          </h3>
          <p className="text-sm font-medium max-w-md mx-auto text-brand-forest/80">
            Join thousands of happy food lovers in Ahmedabad, Mumbai, Bengaluru, and New Delhi today.
          </p>
          <div className="pt-2">
            <Link
              to="/restaurants"
              className="inline-flex items-center gap-2 py-3.5 px-8 rounded-full bg-brand-forest hover:bg-brand-forest/90 text-white font-heading font-bold text-sm tracking-wide shadow-soft transition-all"
            >
              <span>Explore Restaurants</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </section>

    </div>
  );
};
