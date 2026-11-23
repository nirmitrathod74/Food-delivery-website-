import React, { useEffect, useState } from 'react';
import {
  Plus,
  RefreshCw,
  Trash2,
  Search,
  X,
  CheckCircle2
} from 'lucide-react';
import {
  getServiceablePincodes,
  createServiceablePincode,
  deleteServiceablePincode
} from '../../services/adminService';
import { formatMoney } from '../../lib/money';
import { SkeletonLoader, EmptyState, ErrorState } from '../../components/common/UIStates';

export default function AdminPincodesPage() {
  const [pincodes, setPincodes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [showAddForm, setShowAddForm] = useState(false);

  // Form inputs
  const [pincode, setPincode] = useState('');
  const [city, setCity] = useState('Ahmedabad');
  const state = 'Gujarat';
  const [fee, setFee] = useState('35');
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState(null);

  const fetchPincodes = async () => {
    try {
      setError(null);
      setLoading(true);
      const data = await getServiceablePincodes();
      setPincodes(data.results || data || []);
    } catch {
      setError('Unable to load serviceable PIN codes from logistics database.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPincodes();
  }, []);

  const handleAdd = async (e) => {
    e.preventDefault();
    if (pincode.length !== 6) {
      alert('Please enter a valid 6-digit Indian postal PIN code.');
      return;
    }
    setSubmitting(true);
    setFeedback(null);
    try {
      await createServiceablePincode({
        pincode: pincode.trim(),
        city: city.trim(),
        state,
        delivery_fee: parseFloat(fee) || 35,
        is_serviceable: true,
      });
      setShowAddForm(false);
      setPincode('');
      await fetchPincodes();
      setFeedback({
        type: 'success',
        message: `PIN Code ${pincode} registered into active delivery dispatch matrix.`
      });
    } catch {
      setFeedback({
        type: 'error',
        message: 'Failed to register PIN code. Verify if this code already exists or format is valid.'
      });
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id, pin) => {
    if (!window.confirm(`Remove PIN code ${pin} from Ahmedabad delivery coverage? Orders targeting this PIN will be blocked at checkout.`)) {
      return;
    }
    try {
      await deleteServiceablePincode(id);
      await fetchPincodes();
      setFeedback({
        type: 'success',
        message: `PIN code ${pin} removed from serviceable coverage.`
      });
    } catch {
      alert('Could not delete PIN code.');
    }
  };

  const filteredPincodes = pincodes.filter((p) => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return (
      (p.pincode || '').includes(q) ||
      (p.city || '').toLowerCase().includes(q) ||
      (p.state || '').toLowerCase().includes(q)
    );
  });

  const avgFee = pincodes.length > 0
    ? pincodes.reduce((sum, p) => sum + (parseFloat(p.delivery_fee) || 0), 0) / pincodes.length
    : 35;

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-[#E4E8EE]">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-[11.5px] font-semibold uppercase tracking-wider text-[#667085] bg-[#F7F8FA] border border-[#E4E8EE] px-2 py-0.5 rounded">
              Logistics &amp; Catchment
            </span>
            <span className="text-xs text-[#98A2B3]">•</span>
            <span className="text-[12px] text-[#667085] font-medium">Ahmedabad Hub Network</span>
          </div>
          <h1 className="font-extrabold text-[27px] leading-tight text-[#344054] tracking-tight">
            PIN Serviceability Control
          </h1>
          <p className="text-[13.5px] text-[#667085] mt-1">
            Manage dispatch boundaries, serviceable 6-digit postal zones, and zone-based base delivery fees.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={fetchPincodes}
            disabled={loading}
            className="px-3.5 py-2 rounded-sm border border-[#E4E8EE] bg-white hover:bg-[#F7F8FA] text-[13px] font-semibold text-[#344054] flex items-center gap-2 transition-colors cursor-pointer"
          >
            <RefreshCw size={14} className={loading ? 'animate-spin text-[#3478F6]' : ''} />
            <span>Refresh</span>
          </button>

          <button
            type="button"
            onClick={() => setShowAddForm(!showAddForm)}
            className="px-3.5 py-2 rounded-lg bg-[#3478F6] text-white hover:bg-[#2563EB] text-[13px] font-semibold flex items-center gap-2 transition-colors cursor-pointer"
          >
            <Plus size={15} />
            <span>Add Service PIN</span>
          </button>
        </div>
      </div>

      {feedback && (
        <div
          className={`p-3 rounded-lg text-[13px] font-medium border flex items-center justify-between ${
            feedback.type === 'success'
              ? 'bg-[#EDF8F5] text-[#16866A] border-[#B9E9DD]'
              : 'bg-[#F9EEEE] text-[#B54738] border-[#E4E8EE]'
          }`}
        >
          <span>{feedback.message}</span>
          <button type="button" onClick={() => setFeedback(null)} className="text-inherit hover:opacity-75 cursor-pointer">
            <X size={14} />
          </button>
        </div>
      )}

      {/* KPI Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        <div className="bg-white p-4 rounded-xl border border-[#E4E8EE]">
          <div className="text-[11.5px] font-semibold uppercase text-[#667085] tracking-wider">Serviceable Sectors</div>
          <div className="font-extrabold text-[28px] tabular-nums text-[#344054] leading-none mt-2">{pincodes.length}</div>
          <div className="text-[12px] text-[#16866A] mt-2 flex items-center gap-1 font-medium">
            <CheckCircle2 size={13} /> 100% active Ahmedabad coverage
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E4E8EE]">
          <div className="text-[11.5px] font-semibold uppercase text-[#667085] tracking-wider">Average Base Delivery Fee</div>
          <div className="font-extrabold text-[28px] tabular-nums text-[#344054] leading-none mt-2">
            {formatMoney(avgFee)}
          </div>
          <div className="text-[12px] text-[#667085] mt-2">Applied on standard radius orders</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E4E8EE] col-span-2 md:col-span-1">
          <div className="text-[11.5px] font-semibold uppercase text-[#667085] tracking-wider">Operating Hub</div>
          <div className="font-bold text-[20px] text-[#344054] leading-snug mt-2">Ahmedabad Metropolitan</div>
          <div className="text-[12px] text-[#667085] mt-1.5">State: Gujarat, India</div>
        </div>
      </div>

      {/* Add Serviceable PIN Form Drawer / Inline Card */}
      {showAddForm && (
        <form
          onSubmit={handleAdd}
          className="p-5 rounded-xl bg-white border border-[#3478F6] shadow-sm space-y-4 text-[13px] animate-in fade-in"
        >
          <div className="flex items-center justify-between pb-3 border-b border-[#E4E8EE]">
            <div>
              <h3 className="font-bold text-[17px] text-[#344054] tracking-tight">
                Register New Serviceable Postal Area
              </h3>
              <p className="text-[#667085] text-[13px] mt-0.5">
                Enable customers residing in this postal PIN code to browse menus and complete checkout.
              </p>
            </div>
            <button
              type="button"
              onClick={() => setShowAddForm(false)}
              className="p-1 rounded-md text-[#667085] hover:text-[#344054] cursor-pointer"
            >
              <X size={16} />
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div>
              <label className="block text-[13px] font-semibold text-[#344054] mb-1">Postal PIN Code (6 Digits) *</label>
              <input
                type="text"
                required
                maxLength={6}
                placeholder="e.g. 380001"
                value={pincode}
                onChange={(e) => setPincode(e.target.value.replace(/\D/g, ''))}
                className="w-full px-3 py-2 bg-white border border-[#E4E8EE] rounded-sm text-[#344054] tabular-nums text-[13px] focus:outline-none focus:border-[#3478F6]"
              />
            </div>

            <div>
              <label className="block text-[13px] font-semibold text-[#344054] mb-1">City Hub Region *</label>
              <input
                type="text"
                required
                value={city}
                onChange={(e) => setCity(e.target.value)}
                className="w-full px-3 py-2 bg-white border border-[#E4E8EE] rounded-sm text-[#344054] text-[13px] focus:outline-none focus:border-[#3478F6]"
              />
            </div>

            <div>
              <label className="block text-[13px] font-semibold text-[#344054] mb-1">Base Delivery Fee (₹) *</label>
              <input
                type="number"
                required
                min="0"
                step="1"
                value={fee}
                onChange={(e) => setFee(e.target.value)}
                className="w-full px-3 py-2 bg-white border border-[#E4E8EE] rounded-sm text-[#344054] tabular-nums text-[13px] focus:outline-none focus:border-[#3478F6]"
              />
            </div>
          </div>

          <div className="flex items-center justify-end gap-2 pt-2 border-t border-[#E4E8EE]">
            <button
              type="button"
              onClick={() => setShowAddForm(false)}
              className="px-4 py-2 rounded-lg border border-[#E4E8EE] text-[#667085] hover:bg-[#F7F8FA] font-semibold text-[13px] transition-colors cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="px-4 py-2 rounded-sm bg-[#3478F6] hover:bg-[#2563EB] text-white font-semibold text-[13px] transition-colors cursor-pointer"
            >
              {submitting ? 'Registering...' : 'Register PIN Coverage'}
            </button>
          </div>
        </form>
      )}

      {/* Filter and Search */}
      <div className="flex items-center justify-between gap-3">
        <div className="relative flex-1 max-w-sm">
          <Search size={14} className="absolute left-3 top-2.5 text-[#98A2B3]" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search by 6-digit PIN code or city..."
            className="w-full pl-9 pr-3 py-1.5 text-[13px] bg-white border border-[#E4E8EE] rounded-sm text-[#344054] placeholder-[#98A2B3] focus:outline-none focus:border-[#3478F6]"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => setSearchQuery('')}
              className="absolute right-2.5 top-2.5 text-[#667085] hover:text-[#344054] cursor-pointer"
            >
              <X size={13} />
            </button>
          )}
        </div>

        <span className="text-[12.5px] tabular-nums text-[#667085]">
          Showing {filteredPincodes.length} of {pincodes.length} sectors
        </span>
      </div>

      {/* Pincodes Table */}
      {loading ? (
        <SkeletonLoader variant="table" count={5} />
      ) : error ? (
        <ErrorState message={error} onRetry={fetchPincodes} />
      ) : filteredPincodes.length === 0 ? (
        <EmptyState
          title="No matching PIN codes"
          description="No delivery sectors match your query."
        />
      ) : (
        <div className="bg-white rounded-xl border border-[#E4E8EE] overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[13px]">
              <thead>
                <tr className="border-b border-[#E4E8EE] bg-[#F7F8FA] text-[#667085] text-[11.5px] font-semibold">
                  <th className="py-3 px-4">PIN Code</th>
                  <th className="py-3 px-4">City Hub / Zone</th>
                  <th className="py-3 px-4">State</th>
                  <th className="py-3 px-4 text-right">Base Delivery Fee</th>
                  <th className="py-3 px-4">Dispatch Status</th>
                  <th className="py-3 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E4E8EE]">
                {filteredPincodes.map((p) => (
                  <tr key={p.id} className="hover:bg-[#F7F8FA] transition-colors">
                    <td className="py-3.5 px-4 font-bold tabular-nums text-[13.5px] text-[#344054]">
                      {p.pincode}
                    </td>
                    <td className="py-3.5 px-4 font-medium text-[#344054]">
                      {p.city}
                    </td>
                    <td className="py-3.5 px-4 text-[#667085]">
                      {p.state}
                    </td>
                    <td className="py-3.5 px-4 text-right font-bold text-[#344054] tabular-nums">
                      {formatMoney(p.delivery_fee)}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded text-[11.5px] font-semibold bg-[#EDF8F5] text-[#16866A] border border-[#B9E9DD]">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#16866A]" />
                        Active Hub
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      <button
                        type="button"
                        onClick={() => handleDelete(p.id, p.pincode)}
                        className="p-1.5 rounded-md text-[#667085] hover:text-[#B54738] hover:bg-[#F9EEEE] transition-colors cursor-pointer"
                        title="Remove delivery sector"
                        aria-label="Remove delivery sector"
                      >
                        <Trash2 size={14} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
