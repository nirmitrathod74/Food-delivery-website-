import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { Mail, Lock, ArrowRight, ShieldCheck, UserCheck } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { setCredentials } from '../../features/auth/authSlice';

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setErrorMsg(null);

    try {
      const res = await axiosClient.post('/auth/login/', { email, password });
      if (res.data.success) {
        dispatch(
          setCredentials({
            user: res.data.user,
            tokens: res.data.tokens,
          })
        );

        if (res.data.user.roles.includes('ADMIN')) {
          navigate('/admin');
        } else if (res.data.user.roles.includes('RESTAURANT_OWNER')) {
          navigate('/restaurant');
        } else if (res.data.user.roles.includes('DELIVERY_PARTNER')) {
          navigate('/delivery');
        } else {
          navigate('/');
        }
      }
    } catch (err: any) {
      setErrorMsg(err.response?.data?.message || 'Invalid email or password.');
    } finally {
      setLoading(false);
    }
  };

  const handleQuickDemoLogin = (demoEmail: string, demoPass: string) => {
    setEmail(demoEmail);
    setPassword(demoPass);
  };

  return (
    <div className="max-w-md mx-auto my-12 px-4 space-y-6">
      <div className="text-center space-y-2">
        <div className="w-12 h-12 rounded-2xl bg-brand-green flex items-center justify-center text-brand-forest font-heading font-black text-2xl mx-auto shadow-soft">
          B
        </div>
        <h1 className="font-heading font-black text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Welcome to BiteMint
        </h1>
        <p className="text-xs text-brand-text-secondary">
          Sign in to access your orders, kitchen dashboard, or delivery console
        </p>
      </div>

      {errorMsg && (
        <div className="p-3.5 rounded-2xl bg-red-50 text-red-700 text-xs font-semibold border border-red-200">
          {errorMsg}
        </div>
      )}

      {/* Demo Credentials Pill Bar for Seamless Review */}
      <div className="p-4 rounded-3xl bg-brand-mint/60 dark:bg-dark-card border border-brand-green/30 space-y-2.5">
        <span className="text-[10px] uppercase font-bold tracking-wider text-brand-forest dark:text-brand-mint block">
          ⚡ 1-Click Demo Accounts:
        </span>
        <div className="grid grid-cols-2 gap-2 text-xs">
          <button
            type="button"
            onClick={() => handleQuickDemoLogin('admin@bitemint.local', 'AdminPass123!')}
            className="p-2 rounded-xl bg-white dark:bg-dark-surface border border-brand-border hover:border-brand-green text-left"
          >
            <strong className="block text-brand-forest dark:text-white">Super Admin</strong>
            <span className="text-[10px] text-brand-text-secondary">admin@bitemint.local</span>
          </button>
          <button
            type="button"
            onClick={() => handleQuickDemoLogin('owner.spice@bitemint.local', 'OwnerPass123!')}
            className="p-2 rounded-xl bg-white dark:bg-dark-surface border border-brand-border hover:border-brand-green text-left"
          >
            <strong className="block text-brand-forest dark:text-white">Restaurant Owner</strong>
            <span className="text-[10px] text-brand-text-secondary">owner.spice@...</span>
          </button>
          <button
            type="button"
            onClick={() => handleQuickDemoLogin('driver.raj@bitemint.local', 'DriverPass123!')}
            className="p-2 rounded-xl bg-white dark:bg-dark-surface border border-brand-border hover:border-brand-green text-left"
          >
            <strong className="block text-brand-forest dark:text-white">Delivery Partner</strong>
            <span className="text-[10px] text-brand-text-secondary">driver.raj@...</span>
          </button>
          <button
            type="button"
            onClick={() => handleQuickDemoLogin('customer.priya@bitemint.local', 'CustomerPass123!')}
            className="p-2 rounded-xl bg-white dark:bg-dark-surface border border-brand-border hover:border-brand-green text-left"
          >
            <strong className="block text-brand-forest dark:text-white">Customer</strong>
            <span className="text-[10px] text-brand-text-secondary">customer.priya@...</span>
          </button>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Email Address</label>
          <div className="relative">
            <Mail className="w-4 h-4 text-brand-text-secondary absolute left-3 top-3.5" />
            <input
              type="email"
              required
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full pl-10 pr-3 py-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface focus:outline-none focus:border-brand-green"
            />
          </div>
        </div>

        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Password</label>
          <div className="relative">
            <Lock className="w-4 h-4 text-brand-text-secondary absolute left-3 top-3.5" />
            <input
              type="password"
              required
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full pl-10 pr-3 py-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface focus:outline-none focus:border-brand-green"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft transition-all"
        >
          {loading ? 'Authenticating...' : 'Sign In'}
        </button>
      </form>

      <p className="text-center text-xs text-brand-text-secondary">
        Don't have an account yet?{' '}
        <Link to="/register" className="font-bold text-brand-green-dark hover:underline">
          Create Customer Account
        </Link>
      </p>
    </div>
  );
};
