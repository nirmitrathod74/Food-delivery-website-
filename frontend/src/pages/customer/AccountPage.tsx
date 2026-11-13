import React, { useState, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { User, MapPin, Shield, Trash2, CheckCircle2, AlertTriangle, KeyRound } from 'lucide-react';
import { RootState } from '../../app/store';
import { logout } from '../../features/auth/authSlice';
import { Address } from '../../types';
import axiosClient from '../../api/axiosClient';

export const AccountPage: React.FC = () => {
  const dispatch = useDispatch();
  const { user } = useSelector((state: RootState) => state.auth);

  const [addresses, setAddresses] = useState<Address[]>([]);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [deletePassword, setDeletePassword] = useState('');
  const [deleteError, setDeleteError] = useState<string | null>(null);

  useEffect(() => {
    axiosClient.get('/addresses/').then((res) => {
      setAddresses(res.data.results || res.data || []);
    }).catch(() => {});
  }, []);

  const handleDeleteAccount = async () => {
    if (!deletePassword) {
      setDeleteError('Please enter your password to confirm account deletion.');
      return;
    }
    try {
      const res = await axiosClient.post('/auth/delete-account/', {
        password: deletePassword,
      });
      if (res.data.success) {
        dispatch(logout());
        window.location.href = '/';
      }
    } catch (err: any) {
      setDeleteError(err.response?.data?.message || 'Failed to delete account. Incorrect password.');
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div>
        <h1 className="font-heading font-extrabold text-3xl text-brand-forest dark:text-white">
          Account Settings
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Manage your personal information, delivery addresses, and security
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        
        {/* Profile Card */}
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-2xl bg-brand-mint text-brand-forest flex items-center justify-center font-bold">
              <User className="w-6 h-6" />
            </div>
            <div>
              <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
                {user?.first_name} {user?.last_name}
              </h3>
              <p className="text-xs text-brand-text-secondary">{user?.email}</p>
            </div>
          </div>

          <div className="pt-4 border-t border-brand-border space-y-2 text-xs">
            <div className="flex justify-between">
              <span className="text-brand-text-secondary">Phone</span>
              <span className="font-semibold">{user?.phone || 'Not added'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-brand-text-secondary">Email Status</span>
              <span className="text-emerald-600 font-bold">Verified</span>
            </div>
            <div className="flex justify-between">
              <span className="text-brand-text-secondary">Assigned Roles</span>
              <span className="font-mono font-bold text-brand-green-dark">
                {user?.roles?.join(', ')}
              </span>
            </div>
          </div>
        </div>

        {/* Security & Account Removal */}
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex flex-col justify-between space-y-4 shadow-soft">
          <div>
            <div className="flex items-center gap-2 text-red-600 font-bold text-sm mb-2">
              <AlertTriangle className="w-4 h-4" />
              <span>Danger Zone</span>
            </div>
            <h4 className="font-heading font-bold text-base text-brand-forest dark:text-white">
              Delete Account
            </h4>
            <p className="text-xs text-brand-text-secondary mt-1 leading-relaxed">
              Permanently anonymizes your personal identification, phone number, and delivery addresses in accordance with privacy rights. Financial records and invoices are preserved for audit.
            </p>
          </div>

          <button
            onClick={() => setShowDeleteModal(true)}
            className="py-2.5 px-4 rounded-2xl border border-red-300 text-red-600 font-bold text-xs uppercase tracking-wider hover:bg-red-50 dark:hover:bg-red-950/20 transition-colors w-fit"
          >
            Delete My Account
          </button>
        </div>

      </div>

      {/* Saved Addresses Section */}
      <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
        <div className="flex items-center gap-2">
          <MapPin className="w-5 h-5 text-brand-green-dark" />
          <h3 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
            Saved Delivery Addresses
          </h3>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
          {addresses.map((addr) => (
            <div
              key={addr.id}
              className="p-4 rounded-2xl border border-brand-border bg-brand-bg dark:bg-dark-surface space-y-1"
            >
              <div className="flex justify-between items-center">
                <span className="font-heading font-bold text-xs uppercase px-2 py-0.5 rounded bg-brand-mint text-brand-forest">
                  {addr.label}
                </span>
                {addr.is_default && (
                  <span className="text-[10px] text-brand-green-dark font-bold">Default</span>
                )}
              </div>
              <p className="font-semibold text-sm text-brand-forest dark:text-white pt-1">
                {addr.receiver_name} ({addr.receiver_phone})
              </p>
              <p className="text-xs text-brand-text-secondary">
                {addr.address_line}, {addr.city}, {addr.state} - {addr.postal_code}
              </p>
            </div>
          ))}
        </div>
      </div>

      {/* Delete Account Modal */}
      {showDeleteModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm animate-fadeIn">
          <div className="w-full max-w-md rounded-3xl bg-white dark:bg-dark-card border border-red-300 p-6 space-y-4 shadow-elevated">
            <div className="w-12 h-12 rounded-2xl bg-red-100 text-red-600 flex items-center justify-center">
              <AlertTriangle className="w-6 h-6" />
            </div>

            <h3 className="font-heading font-extrabold text-xl text-red-700">
              Confirm Account Deletion
            </h3>

            <p className="text-xs text-brand-text-secondary leading-relaxed">
              This action cannot be undone. To prevent accidental deletion, please re-enter your current account password.
            </p>

            {deleteError && (
              <p className="text-xs text-red-600 font-semibold">{deleteError}</p>
            )}

            <div className="space-y-1">
              <label className="text-xs font-semibold text-brand-text-secondary">Account Password</label>
              <input
                type="password"
                placeholder="Enter password..."
                value={deletePassword}
                onChange={(e) => setDeletePassword(e.target.value)}
                className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
              />
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                onClick={() => setShowDeleteModal(false)}
                className="py-2 px-4 rounded-xl border border-brand-border text-xs font-semibold"
              >
                Cancel
              </button>
              <button
                onClick={handleDeleteAccount}
                className="py-2 px-5 rounded-xl bg-red-600 hover:bg-red-700 text-white font-bold text-xs uppercase tracking-wider shadow-soft"
              >
                Permanently Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
