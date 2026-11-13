import React from 'react';
import { Outlet, Link, useLocation } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import {
  Shield,
  LayoutDashboard,
  Utensils,
  Bike,
  ShoppingBag,
  RotateCcw,
  MapPin,
  FileText,
  ArrowLeft,
  LogOut,
  ChevronRight,
} from 'lucide-react';
import { RootState } from '../app/store';
import { logout } from '../features/auth/authSlice';
import { ThemeSwitcher } from '../components/common/ThemeSwitcher';

export const AdminLayout: React.FC = () => {
  const location = useLocation();
  const dispatch = useDispatch();
  const { user } = useSelector((state: RootState) => state.auth);

  const navItems = [
    { label: 'Executive KPIs', path: '/admin', icon: LayoutDashboard },
    { label: 'Restaurant Approvals', path: '/admin/restaurants', icon: Utensils },
    { label: 'Delivery Partners', path: '/admin/delivery-partners', icon: Bike },
    { label: 'Platform Orders', path: '/admin/orders', icon: ShoppingBag },
    { label: 'Refund Requests', path: '/admin/refunds', icon: RotateCcw },
    { label: 'PIN Serviceability', path: '/admin/pincodes', icon: MapPin },
    { label: 'Audit Trails', path: '/admin/audit-logs', icon: FileText },
  ];

  return (
    <div className="min-h-screen flex bg-brand-bg dark:bg-dark-bg text-brand-text-primary dark:text-dark-text-primary">
      {/* Sidebar */}
      <aside className="w-64 border-r border-brand-border dark:border-dark-border bg-white dark:bg-dark-card flex flex-col justify-between p-6">
        <div>
          <Link to="/" className="flex items-center gap-2.5 pb-6 border-b border-brand-border dark:border-dark-border">
            <div className="w-9 h-9 rounded-2xl bg-brand-forest text-brand-green flex items-center justify-center font-heading font-extrabold text-xl shadow-soft">
              <Shield className="w-5 h-5" />
            </div>
            <div>
              <span className="font-heading font-bold text-lg text-brand-forest dark:text-brand-mint">
                Super<span className="text-brand-green">Admin</span>
              </span>
              <span className="block text-[10px] text-brand-text-secondary font-medium">BiteMint Command</span>
            </div>
          </Link>

          <nav className="mt-6 space-y-1.5">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path;
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={`flex items-center justify-between px-3.5 py-2.5 rounded-2xl text-xs font-bold transition-all ${
                    isActive
                      ? 'bg-brand-mint text-brand-forest dark:bg-dark-surface dark:text-brand-green shadow-soft'
                      : 'text-brand-text-secondary hover:bg-brand-bg dark:hover:bg-dark-surface hover:text-brand-forest dark:hover:text-white'
                  }`}
                >
                  <div className="flex items-center gap-2.5">
                    <Icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </div>
                  {isActive && <ChevronRight className="w-3.5 h-3.5" />}
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="pt-6 border-t border-brand-border dark:border-dark-border space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-brand-text-secondary">Theme</span>
            <ThemeSwitcher />
          </div>

          <Link
            to="/"
            className="flex items-center gap-2 text-xs font-medium text-brand-text-secondary hover:text-brand-forest dark:hover:text-white py-1.5"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Storefront View</span>
          </Link>

          <button
            onClick={() => dispatch(logout())}
            className="w-full flex items-center gap-2 text-xs font-semibold text-red-600 hover:bg-red-50 dark:hover:bg-red-950/20 p-2 rounded-xl transition-colors"
          >
            <LogOut className="w-4 h-4" />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      {/* Main Admin Content */}
      <main className="flex-1 p-8 overflow-y-auto max-h-screen">
        <Outlet />
      </main>
    </div>
  );
};
