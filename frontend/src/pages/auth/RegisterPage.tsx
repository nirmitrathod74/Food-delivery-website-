import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useDispatch } from 'react-redux';
import { Mail, Lock, User, Phone, ArrowRight } from 'lucide-react';
import axiosClient from '../../api/axiosClient';
import { setCredentials } from '../../features/auth/authSlice';

export const RegisterPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch();

  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('+91');
  const [password, setPassword] = useState('');
  const [passwordConfirm, setPasswordConfirm] = useState('');
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password !== passwordConfirm) {
      setErrorMsg('Passwords do not match.');
      return;
    }

    setLoading(true);
    setErrorMsg(null);

    try {
      const res = await axiosClient.post('/auth/register/', {
        first_name: firstName,
        last_name: lastName,
        email,
        phone,
        password,
        password_confirm: passwordConfirm,
      });

      if (res.data.success) {
        dispatch(
          setCredentials({
            user: res.data.user,
            tokens: res.data.tokens,
          })
        );
        navigate('/');
      }
    } catch (err: any) {
      setErrorMsg(err.response?.data?.message || 'Registration failed. Check details.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto my-12 px-4 space-y-6">
      <div className="text-center space-y-2">
        <h1 className="font-heading font-black text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Create Customer Account
        </h1>
        <p className="text-xs text-brand-text-secondary">
          Enjoy swift food deliveries, order tracking, and exclusive promo codes
        </p>
      </div>

      {errorMsg && (
        <div className="p-3.5 rounded-2xl bg-red-50 text-red-700 text-xs font-semibold border border-red-200">
          {errorMsg}
        </div>
      )}

      <form onSubmit={handleSubmit} className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <div className="grid grid-cols-2 gap-3">
          <div className="space-y-1">
            <label className="text-xs font-semibold text-brand-text-secondary">First Name</label>
            <input
              type="text"
              required
              placeholder="e.g. Priya"
              value={firstName}
              onChange={(e) => setFirstName(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
          </div>
          <div className="space-y-1">
            <label className="text-xs font-semibold text-brand-text-secondary">Last Name</label>
            <input
              type="text"
              placeholder="e.g. Sharma"
              value={lastName}
              onChange={(e) => setLastName(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
          </div>
        </div>

        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Email Address</label>
          <input
            type="email"
            required
            placeholder="you@example.com"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
          />
        </div>

        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Indian Mobile (+91)</label>
          <input
            type="text"
            required
            placeholder="+919876543210"
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
          />
        </div>

        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Password (Min 8 characters)</label>
          <input
            type="password"
            required
            minLength={8}
            placeholder="••••••••"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
          />
        </div>

        <div className="space-y-1">
          <label className="text-xs font-semibold text-brand-text-secondary">Confirm Password</label>
          <input
            type="password"
            required
            minLength={8}
            placeholder="••••••••"
            value={passwordConfirm}
            onChange={(e) => setPasswordConfirm(e.target.value)}
            className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft transition-all"
        >
          {loading ? 'Creating Account...' : 'Agree & Register'}
        </button>
      </form>

      <p className="text-center text-xs text-brand-text-secondary">
        Already registered?{' '}
        <Link to="/login" className="font-bold text-brand-green-dark hover:underline">
          Sign In
        </Link>
      </p>
    </div>
  );
};
