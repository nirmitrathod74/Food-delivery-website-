import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import {
  ShoppingBag,
  Search,
  MapPin,
  User as UserIcon,
  LogOut,
  Shield,
  Utensils,
  Bike,
  Menu,
  X,
  ChevronDown,
} from 'lucide-react';
import { RootState } from '../../app/store';
import { logout, setActiveRole } from '../../features/auth/authSlice';
import { Role } from '../../types';
import { ThemeSwitcher } from './ThemeSwitcher';

export const Navbar: React.FC = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user, isAuthenticated, activeRole } = useSelector((state: RootState) => state.auth);
  const { cart, selectedAddressPincode } = useSelector((state: RootState) => state.cart);

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [roleDropdownOpen, setRoleDropdownOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const cartItemCount = cart?.items.reduce((sum, item) => sum + item.quantity, 0) || 0;

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  const handleRoleSwitch = (role: Role) => {
    dispatch(setActiveRole(role));
    setRoleDropdownOpen(false);
    if (role === 'ADMIN') navigate('/admin');
    else if (role === 'RESTAURANT_OWNER') navigate('/restaurant');
    else if (role === 'DELIVERY_PARTNER') navigate('/delivery');
    else navigate('/');
  };

  return (
    <header className="sticky top-0 z-40 bg-white/90 dark:bg-dark-bg/90 backdrop-blur-md border-b border-brand-border dark:border-dark-border">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-20 gap-4">
          
          {/* Logo & Brand Identity */}
          <div className="flex items-center gap-6">
            <Link to="/" className="flex items-center gap-2 group">
              <div className="w-10 h-10 rounded-2xl bg-brand-green flex items-center justify-center text-brand-forest shadow-soft group-hover:scale-105 transition-transform">
                <span className="font-heading font-extrabold text-2xl tracking-tighter">B</span>
              </div>
              <div>
                <span className="font-heading font-bold text-2xl tracking-tight text-brand-forest dark:text-brand-mint">
                  Bite<span className="text-brand-green">Mint</span>
                </span>
                <span className="block text-[10px] tracking-wider uppercase text-brand-text-secondary -mt-1 font-semibold">
                  Fresh Delivery
                </span>
              </div>
            </Link>

            {/* Serviceable PIN Location Badge */}
            <div className="hidden md:flex items-center gap-2 px-3 py-1.5 rounded-full bg-brand-mint dark:bg-dark-card border border-brand-green/20 text-xs font-medium text-brand-forest dark:text-dark-text-primary">
              <MapPin className="w-3.5 h-3.5 text-brand-green-dark" />
              <span>Deliver to: <strong className="font-semibold">{selectedAddressPincode} (India)</strong></span>
            </div>
          </div>

          {/* Search Bar */}
          <form onSubmit={handleSearchSubmit} className="hidden lg:flex flex-1 max-w-md relative">
            <input
              type="text"
              placeholder="Search dishes, biryani, burgers or restaurants..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-10 pr-4 py-2.5 rounded-full text-sm bg-brand-bg dark:bg-dark-surface border border-brand-border dark:border-dark-border focus:outline-none focus:border-brand-green focus:ring-2 focus:ring-brand-green/20 transition-all text-brand-text-primary dark:text-dark-text-primary placeholder:text-brand-text-secondary"
            />
            <Search className="w-4 h-4 text-brand-text-secondary absolute left-3.5 top-3.5" />
          </form>

          {/* Actions & Navigation */}
          <div className="flex items-center gap-3">
            <ThemeSwitcher />

            {/* Cart Button */}
            <Link
              to="/cart"
              className="relative p-2.5 rounded-2xl bg-brand-bg dark:bg-dark-card border border-brand-border dark:border-dark-border text-brand-forest dark:text-dark-text-primary hover:border-brand-green transition-colors"
              title="View Cart"
            >
              <ShoppingBag className="w-5 h-5" />
              {cartItemCount > 0 && (
                <span className="absolute -top-1 -right-1 w-5 h-5 rounded-full bg-brand-green text-brand-forest text-xs font-bold flex items-center justify-center animate-pulse">
                  {cartItemCount}
                </span>
              )}
            </Link>

            {/* Role Switcher (If multiple roles or Admin) */}
            {isAuthenticated && user && (
              <div className="relative">
                <button
                  onClick={() => setRoleDropdownOpen(!roleDropdownOpen)}
                  className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold uppercase tracking-wider bg-brand-mint dark:bg-dark-card text-brand-forest dark:text-brand-green border border-brand-green/30 hover:bg-brand-green/20 transition-colors"
                >
                  {activeRole === 'ADMIN' && <Shield className="w-3.5 h-3.5" />}
                  {activeRole === 'RESTAURANT_OWNER' && <Utensils className="w-3.5 h-3.5" />}
                  {activeRole === 'DELIVERY_PARTNER' && <Bike className="w-3.5 h-3.5" />}
                  {activeRole === 'CUSTOMER' && <UserIcon className="w-3.5 h-3.5" />}
                  <span>{activeRole.replace('_', ' ')}</span>
                  <ChevronDown className="w-3 h-3 ml-0.5" />
                </button>

                {roleDropdownOpen && (
                  <div className="absolute right-0 mt-2 w-48 rounded-2xl bg-white dark:bg-dark-card border border-brand-border dark:border-dark-border shadow-elevated py-2 z-50">
                    <div className="px-3 py-1.5 text-[10px] uppercase tracking-wider text-brand-text-secondary font-bold">
                      Switch Role View
                    </div>
                    {user.roles.includes('CUSTOMER') && (
                      <button
                        onClick={() => handleRoleSwitch('CUSTOMER')}
                        className={`w-full text-left px-4 py-2 text-xs flex items-center gap-2 hover:bg-brand-mint dark:hover:bg-dark-surface ${
                          activeRole === 'CUSTOMER' ? 'font-bold text-brand-green-dark' : ''
                        }`}
                      >
                        <UserIcon className="w-4 h-4" /> Customer Storefront
                      </button>
                    )}
                    {user.roles.includes('RESTAURANT_OWNER') && (
                      <button
                        onClick={() => handleRoleSwitch('RESTAURANT_OWNER')}
                        className={`w-full text-left px-4 py-2 text-xs flex items-center gap-2 hover:bg-brand-mint dark:hover:bg-dark-surface ${
                          activeRole === 'RESTAURANT_OWNER' ? 'font-bold text-brand-green-dark' : ''
                        }`}
                      >
                        <Utensils className="w-4 h-4" /> Restaurant Portal
                      </button>
                    )}
                    {user.roles.includes('DELIVERY_PARTNER') && (
                      <button
                        onClick={() => handleRoleSwitch('DELIVERY_PARTNER')}
                        className={`w-full text-left px-4 py-2 text-xs flex items-center gap-2 hover:bg-brand-mint dark:hover:bg-dark-surface ${
                          activeRole === 'DELIVERY_PARTNER' ? 'font-bold text-brand-green-dark' : ''
                        }`}
                      >
                        <Bike className="w-4 h-4" /> Delivery Dashboard
                      </button>
                    )}
                    {(user.roles.includes('ADMIN') || user.email === 'admin@bitemint.local') && (
                      <button
                        onClick={() => handleRoleSwitch('ADMIN')}
                        className={`w-full text-left px-4 py-2 text-xs flex items-center gap-2 hover:bg-brand-mint dark:hover:bg-dark-surface ${
                          activeRole === 'ADMIN' ? 'font-bold text-brand-green-dark' : ''
                        }`}
                      >
                        <Shield className="w-4 h-4" /> Super Admin Portal
                      </button>
                    )}
                  </div>
                )}
              </div>
            )}

            {/* Auth / Profile Link */}
            {isAuthenticated ? (
              <div className="flex items-center gap-2">
                <Link
                  to="/account"
                  className="hidden sm:flex items-center gap-2 px-3 py-2 rounded-xl text-sm font-semibold hover:bg-brand-mint dark:hover:bg-dark-card transition-colors text-brand-forest dark:text-dark-text-primary"
                >
                  <UserIcon className="w-4 h-4" />
                  <span>{user?.first_name}</span>
                </Link>
                <button
                  onClick={() => {
                    dispatch(logout());
                    navigate('/login');
                  }}
                  className="p-2 rounded-xl text-brand-text-secondary hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-950/30 transition-colors"
                  title="Logout"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <Link
                to="/login"
                className="px-5 py-2.5 rounded-full text-sm font-bold bg-brand-green hover:bg-brand-green-dark text-brand-forest shadow-soft transition-all transform hover:-translate-y-0.5"
              >
                Sign In
              </Link>
            )}

            {/* Mobile Menu Toggle */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="lg:hidden p-2 rounded-xl text-brand-forest dark:text-dark-text-primary"
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>

        </div>

        {/* Mobile dropdown */}
        {mobileMenuOpen && (
          <div className="lg:hidden py-4 border-t border-brand-border dark:border-dark-border space-y-3">
            <form onSubmit={handleSearchSubmit} className="relative">
              <input
                type="text"
                placeholder="Search food or restaurants..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-10 pr-4 py-2 rounded-full text-sm bg-brand-bg dark:bg-dark-surface border border-brand-border"
              />
              <Search className="w-4 h-4 text-brand-text-secondary absolute left-3.5 top-3" />
            </form>
            <div className="flex flex-col gap-2 pt-2">
              <Link to="/restaurants" className="py-2 text-sm font-medium">Browse Restaurants</Link>
              <Link to="/products" className="py-2 text-sm font-medium">Food Items</Link>
              <Link to="/account/orders" className="py-2 text-sm font-medium">My Orders</Link>
            </div>
          </div>
        )}
      </div>
    </header>
  );
};
