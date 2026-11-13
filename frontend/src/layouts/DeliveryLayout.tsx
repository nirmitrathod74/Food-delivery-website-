import React from 'react';
import { Outlet, Link, useLocation } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import { Bike, Navigation, DollarSign, History, ArrowLeft, LogOut } from 'lucide-react';
import { RootState } from '../app/store';
import { logout } from '../features/auth/authSlice';
import { ThemeSwitcher } from '../components/common/ThemeSwitcher';

export const DeliveryLayout: React.FC = () => {
  const location = useLocation();
  const dispatch = useDispatch();
  const { user } = useSelector((state: RootState) => state.auth);

  const tabs = [
    { label: 'Active Delivery', path: '/delivery', icon: Navigation },
    { label: 'Available Offers', path: '/delivery/assignments', icon: Bike },
    { label: 'Earnings & Trips', path: '/delivery/earnings', icon: DollarSign },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-brand-bg dark:bg-dark-bg text-brand-text-primary dark:text-dark-text-primary">
      {/* Top Mobile Bar */}
      <header className="sticky top-0 z-30 bg-white/95 dark:bg-dark-card/95 backdrop-blur-md border-b border-brand-border dark:border-dark-border px-4 py-3.5 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-xl bg-brand-green flex items-center justify-center text-brand-forest font-bold">
            <Bike className="w-4 h-4" />
          </div>
          <div>
            <h2 className="font-heading font-bold text-sm text-brand-forest dark:text-brand-mint">
              BiteMint Rider
            </h2>
            <span className="text-[10px] text-brand-text-secondary">{user?.first_name}</span>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <ThemeSwitcher />
          <Link
            to="/"
            className="p-2 rounded-xl text-brand-text-secondary hover:text-brand-forest dark:hover:text-white"
            title="Customer View"
          >
            <ArrowLeft className="w-4 h-4" />
          </Link>
          <button
            onClick={() => dispatch(logout())}
            className="p-2 rounded-xl text-red-600 hover:bg-red-50 dark:hover:bg-red-950/20"
            title="Sign Out"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </header>

      {/* Main Tab Content */}
      <main className="flex-1 p-4 sm:p-6 max-w-4xl mx-auto w-full pb-24">
        <Outlet />
      </main>

      {/* Bottom Sticky Tab Navigation */}
      <nav className="fixed bottom-0 inset-x-0 bg-white/95 dark:bg-dark-card/95 backdrop-blur-md border-t border-brand-border dark:border-dark-border py-2 px-6 flex items-center justify-around z-30">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          const isActive = location.pathname === tab.path;
          return (
            <Link
              key={tab.path}
              to={tab.path}
              className={`flex flex-col items-center gap-1 text-[11px] font-semibold py-1 px-3 rounded-2xl transition-all ${
                isActive
                  ? 'text-brand-green-dark dark:text-brand-green scale-105'
                  : 'text-brand-text-secondary hover:text-brand-forest dark:hover:text-white'
              }`}
            >
              <Icon className="w-4 h-4" />
              <span>{tab.label}</span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
};
