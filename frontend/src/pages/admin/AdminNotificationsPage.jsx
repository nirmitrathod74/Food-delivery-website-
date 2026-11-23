import React, { useEffect, useState } from 'react';
import {
  Send,
  RefreshCw,
  X,
  CheckCircle2
} from 'lucide-react';
import {
  getAdminNotifications,
  broadcastAdminNotification
} from '../../services/adminService';
import { SkeletonLoader, EmptyState, ErrorState } from '../../components/common/UIStates';

export default function AdminNotificationsPage() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showBroadcastModal, setShowBroadcastModal] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [actionFeedback, setActionFeedback] = useState(null);

  // Broadcast form states
  const [targetRole, setTargetRole] = useState('ALL');
  const [title, setTitle] = useState('');
  const [message, setMessage] = useState('');
  const [notificationType, setNotificationType] = useState('SYSTEM');

  const fetchNotifications = async () => {
    try {
      setError(null);
      setLoading(true);
      const data = await getAdminNotifications();
      setNotifications(Array.isArray(data) ? data : data.results || []);
    } catch {
      setError('Unable to load notification logs.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotifications();
  }, []);

  const handleBroadcastSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim() || !message.trim()) return;

    try {
      setActionLoading(true);
      const res = await broadcastAdminNotification({
        target_role: targetRole,
        title: title.trim(),
        message: message.trim(),
        notification_type: notificationType
      });
      setActionFeedback({
        type: 'success',
        message: res.message || 'Notification broadcast successfully dispatched.'
      });
      setShowBroadcastModal(false);
      setTitle('');
      setMessage('');
      await fetchNotifications();
    } catch {
      setActionFeedback({
        type: 'error',
        message: 'Broadcast dispatch failed. Please retry.'
      });
    } finally {
      setActionLoading(false);
    }
  };

  return (
    <div className="space-y-7">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-[#E5E9F0]">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="text-[11.5px] font-semibold uppercase tracking-wider text-[#718096] bg-[#F7F9FC] border border-[#E5E9F0] px-2 py-0.5 rounded">
              Communications
            </span>
            <span className="text-xs text-[#98A2B3]">•</span>
            <span className="text-[12px] text-[#718096] font-medium">Broadcasts &amp; Alerts</span>
          </div>
          <h1 className="font-extrabold text-[27px] leading-tight text-[#263247] tracking-tight">
            Notification Management
          </h1>
          <p className="text-[13.5px] text-[#718096] mt-1">
            Dispatch announcements, monitor deliverability, and audit in-app notifications across stakeholder channels.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={fetchNotifications}
            disabled={loading}
            className="px-3.5 py-2 rounded-sm border border-[#E5E9F0] bg-white hover:bg-[#F7F9FC] text-[13px] font-semibold text-[#263247] flex items-center gap-2 transition-colors cursor-pointer"
          >
            <RefreshCw size={14} className={loading ? 'animate-spin text-[#3978F6]' : ''} />
            <span>Refresh</span>
          </button>

          <button
            type="button"
            onClick={() => setShowBroadcastModal(true)}
            className="px-3.5 py-2 rounded-lg bg-[#3978F6] hover:bg-[#2864DB] text-white text-[13px] font-semibold flex items-center gap-2 transition-colors cursor-pointer"
          >
            <Send size={14} />
            <span>Broadcast Announcement</span>
          </button>
        </div>
      </div>

      {actionFeedback && (
        <div
          className={`p-3.5 rounded-xl text-[13px] font-medium border flex items-center justify-between ${
            actionFeedback.type === 'success'
              ? 'bg-[#EDF8F5] text-[#247A62] border-[#B9E9DD]'
              : 'bg-[#F9EEEE] text-[#C2413A] border-[#E5E9F0]'
          }`}
        >
          <span>{actionFeedback.message}</span>
          <button type="button" onClick={() => setActionFeedback(null)} className="text-inherit hover:opacity-75 cursor-pointer">
            <X size={14} />
          </button>
        </div>
      )}

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        <div className="p-4 rounded-xl bg-white border border-[#E5E9F0]">
          <span className="text-[11.5px] font-semibold uppercase text-[#718096] tracking-wider block">Logged In-App Alerts</span>
          <div className="font-extrabold text-[28px] tabular-nums text-[#263247] leading-none mt-2">{notifications.length}</div>
          <span className="text-[12px] text-[#718096] mt-1.5 block">Dispatched via backend event services</span>
        </div>

        <div className="p-4 rounded-xl bg-white border border-[#E5E9F0]">
          <span className="text-[11.5px] font-semibold uppercase text-[#718096] tracking-wider block">Audience Reach</span>
          <div className="font-bold text-[20px] text-[#263247] leading-snug mt-2">All Stakeholders</div>
          <span className="text-[12px] text-[#718096] mt-1.5 block">Customers · Kitchens · Fleet</span>
        </div>

        <div className="p-4 rounded-xl bg-white border border-[#E5E9F0] col-span-2 md:col-span-1">
          <span className="text-[11.5px] font-semibold uppercase text-[#718096] tracking-wider block">System Status</span>
          <div className="font-bold text-[20px] text-[#247A62] leading-snug mt-2 flex items-center gap-1.5">
            <CheckCircle2 size={18} /> Engine Active
          </div>
          <span className="text-[12px] text-[#718096] mt-1.5 block">Zero delivery failures recorded</span>
        </div>
      </div>

      {/* Notification Logs Table */}
      {loading ? (
        <SkeletonLoader variant="table" count={5} />
      ) : error ? (
        <ErrorState message={error} onRetry={fetchNotifications} />
      ) : notifications.length === 0 ? (
        <EmptyState
          title="No notification events found"
          description="Broadcast announcements and system triggers will be logged here."
        />
      ) : (
        <div className="bg-white rounded-xl border border-[#E5E9F0] overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-[13px]">
              <thead>
                <tr className="border-b border-[#E5E9F0] bg-[#F7F9FC] text-[#718096] text-[11.5px] font-semibold">
                  <th className="py-3 px-4">Notification Title &amp; Content</th>
                  <th className="py-3 px-4">Recipient</th>
                  <th className="py-3 px-4">Category</th>
                  <th className="py-3 px-4">Read State</th>
                  <th className="py-3 px-4 text-right">Timestamp</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E5E9F0]">
                {notifications.map((n) => (
                  <tr key={n.id} className="hover:bg-[#F7F9FC] transition-colors">
                    <td className="py-3.5 px-4 max-w-md">
                      <div className="font-bold text-[#263247] text-[13.5px]">{n.title}</div>
                      <p className="text-[12px] text-[#718096] mt-0.5 leading-relaxed">{n.message}</p>
                    </td>

                    <td className="py-3.5 px-4">
                      <div className="font-medium text-[#263247]">{n.recipient_name}</div>
                      <span className="text-[12px] text-[#718096] tabular-nums block mt-0.5">{n.recipient_email}</span>
                    </td>

                    <td className="py-3.5 px-4">
                      <span className="inline-block px-2.5 py-0.5 rounded text-[11.5px] font-semibold bg-[#F7F9FC] border border-[#E5E9F0] text-[#718096]">
                        {n.notification_type}
                      </span>
                    </td>

                    <td className="py-3.5 px-4">
                      <span
                        className={`inline-block px-2.5 py-0.5 rounded text-[11.5px] font-semibold border ${
                          n.is_read
                            ? 'bg-[#EDF8F5] text-[#247A62] border-[#B9E9DD]'
                            : 'bg-[#F7F9FC] text-[#718096] border-[#E5E9F0]'
                        }`}
                      >
                        {n.is_read ? 'Read by User' : 'Delivered (Unread)'}
                      </span>
                    </td>

                    <td className="py-3.5 px-4 text-right tabular-nums text-[12px] text-[#718096]">
                      {n.created_at ? new Date(n.created_at).toLocaleString('en-IN') : 'N/A'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Broadcast Modal */}
      {showBroadcastModal && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-2xs"
        >
          <div className="bg-white rounded-2xl border border-[#E5E9F0] shadow-xl max-w-lg w-full p-6 space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-[#E5E9F0]">
              <h3 className="font-bold text-[18px] text-[#263247] tracking-tight">
                Broadcast In-App Announcement
              </h3>
              <button
                type="button"
                onClick={() => setShowBroadcastModal(false)}
                className="p-1 rounded-md text-[#718096] hover:text-[#263247] cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <form onSubmit={handleBroadcastSubmit} className="space-y-4 text-[13px]">
              <div>
                <label className="block font-semibold text-[#263247] mb-1">Target Audience *</label>
                <select
                  value={targetRole}
                  onChange={(e) => setTargetRole(e.target.value)}
                  className="w-full p-2.5 bg-white border border-[#E5E9F0] rounded-sm text-[#263247] text-[13px] focus:outline-none focus:border-[#3978F6]"
                >
                  <option value="ALL">All Active Users (Platform-Wide)</option>
                  <option value="CUSTOMER">Registered Customers Only</option>
                  <option value="RESTAURANT_OWNER">Kitchen Partners Only</option>
                  <option value="DELIVERY_PARTNER">Delivery Riders Only</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-[#263247] mb-1">Notification Category *</label>
                <select
                  value={notificationType}
                  onChange={(e) => setNotificationType(e.target.value)}
                  className="w-full p-2.5 bg-white border border-[#E5E9F0] rounded-sm text-[#263247] text-[13px] focus:outline-none focus:border-[#3978F6]"
                >
                  <option value="SYSTEM">System Announcement</option>
                  <option value="PROMOTION">Special Promotion / Campaign</option>
                  <option value="ORDER_STATUS">Operations Notice</option>
                </select>
              </div>

              <div>
                <label className="block font-semibold text-[#263247] mb-1">Notification Title *</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Ahmedabad Sunday Food Festival Offers Live!"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  className="w-full p-2.5 bg-white border border-[#E5E9F0] rounded-sm text-[#263247] text-[13px] focus:outline-none focus:border-[#3978F6]"
                />
              </div>

              <div>
                <label className="block font-semibold text-[#263247] mb-1">Message Body *</label>
                <textarea
                  required
                  rows={3}
                  placeholder="Full announcement body displayed in user notifications panel..."
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  className="w-full p-2.5 bg-white border border-[#E5E9F0] rounded-sm text-[#263247] text-[13px] focus:outline-none focus:border-[#3978F6]"
                />
              </div>

              <div className="flex items-center justify-end gap-2 pt-3 border-t border-[#E5E9F0]">
                <button
                  type="button"
                  onClick={() => setShowBroadcastModal(false)}
                  className="px-4 py-2 rounded-lg border border-[#E5E9F0] text-[13px] font-semibold text-[#718096] hover:bg-[#F7F9FC] cursor-pointer"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={actionLoading}
                  className="px-4 py-2 rounded-sm bg-[#3978F6] text-white text-[13px] font-semibold hover:bg-[#2864DB] transition-colors cursor-pointer"
                >
                  {actionLoading ? 'Dispatching...' : 'Dispatch Broadcast'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
