import React, { useEffect, useState } from 'react';
import { MapPin, Plus, Check, X } from 'lucide-react';
import axiosClient from '../../api/axiosClient';

export const AdminPincodesPage: React.FC = () => {
  const [pincodes, setPincodes] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAdd, setShowAdd] = useState(false);

  const [newPin, setNewPin] = useState('');
  const [newCity, setNewCity] = useState('');
  const [newState, setNewState] = useState('');
  const [newFee, setNewFee] = useState('35');

  const fetchPincodes = async () => {
    try {
      const res = await axiosClient.get('/admin/serviceable-pincodes/');
      setPincodes(res.data.results || res.data || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPincodes();
  }, []);

  const handleToggle = async (pinObj: any) => {
    try {
      await axiosClient.patch(`/admin/serviceable-pincodes/${pinObj.id}/`, {
        is_serviceable: !pinObj.is_serviceable,
      });
      fetchPincodes();
    } catch (err) {
      console.error(err);
    }
  };

  const handleAddPin = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await axiosClient.post('/admin/serviceable-pincodes/', {
        pincode: newPin,
        city: newCity,
        state: newState,
        delivery_fee: parseFloat(newFee),
        is_serviceable: true,
      });
      setShowAdd(false);
      setNewPin('');
      setNewCity('');
      setNewState('');
      fetchPincodes();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
            India PIN Code Serviceability
          </h1>
          <p className="text-xs text-brand-text-secondary mt-1">
            Configure delivery zones, base charges, and operational coverage
          </p>
        </div>
        <button
          onClick={() => setShowAdd(!showAdd)}
          className="py-2.5 px-5 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft flex items-center gap-1.5"
        >
          <Plus className="w-4 h-4" />
          <span>Add Serviceable Zone</span>
        </button>
      </div>

      {showAdd && (
        <form onSubmit={handleAddPin} className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
          <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">Add New Postal Code</h3>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <input
              type="text"
              placeholder="6-digit PIN (e.g. 380001)"
              required
              maxLength={6}
              value={newPin}
              onChange={(e) => setNewPin(e.target.value)}
              className="p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
            <input
              type="text"
              placeholder="City (e.g. Ahmedabad)"
              required
              value={newCity}
              onChange={(e) => setNewCity(e.target.value)}
              className="p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
            <input
              type="text"
              placeholder="State (e.g. Gujarat)"
              required
              value={newState}
              onChange={(e) => setNewState(e.target.value)}
              className="p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
            <input
              type="number"
              placeholder="Base Fee ₹"
              required
              value={newFee}
              onChange={(e) => setNewFee(e.target.value)}
              className="p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
            />
          </div>
          <button type="submit" className="py-2 px-6 rounded-xl bg-brand-forest text-brand-mint text-xs font-bold">
            Save Zone
          </button>
        </form>
      )}

      {/* Grid of PIN Codes */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {pincodes.map((pin) => (
          <div
            key={pin.id}
            className="p-5 rounded-3xl bg-white dark:bg-dark-card border border-brand-border flex items-center justify-between shadow-soft"
          >
            <div>
              <div className="flex items-center gap-2">
                <span className="font-mono font-extrabold text-base text-brand-forest dark:text-white">
                  {pin.pincode}
                </span>
                <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                  pin.is_serviceable ? 'bg-emerald-100 text-emerald-800' : 'bg-red-100 text-red-800'
                }`}>
                  {pin.is_serviceable ? 'ACTIVE' : 'INACTIVE'}
                </span>
              </div>
              <p className="text-xs text-brand-text-secondary mt-0.5">
                {pin.city}, {pin.state}
              </p>
              <p className="text-[11px] text-brand-green-dark font-semibold mt-1">
                Base Fee: ₹{pin.delivery_fee} • ETA: ~{pin.estimated_delivery_time || 30} mins
              </p>
            </div>

            <button
              onClick={() => handleToggle(pin)}
              className={`py-1.5 px-3 rounded-xl text-xs font-bold ${
                pin.is_serviceable
                  ? 'border border-red-200 text-red-600 hover:bg-red-50'
                  : 'bg-brand-green text-brand-forest hover:bg-brand-green-dark'
              }`}
            >
              {pin.is_serviceable ? 'Deactivate' : 'Activate'}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
};
