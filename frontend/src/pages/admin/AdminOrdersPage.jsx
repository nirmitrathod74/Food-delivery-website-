import React, { useEffect, useState, useMemo, useCallback } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  RefreshCw,
  Search,
  X,
  Copy,
  Check,
  MapPin,
  ExternalLink,
  ShieldAlert,
  AlertTriangle,
  CheckCircle2,
  Clock,
  ChevronLeft,
  ChevronRight
} from 'lucide-react';
import {
  getAdminOrders,
  updateOrderStatus
} from '../../services/adminService';
import { formatMoney } from '../../lib/money';
import { SkeletonLoader, ErrorState, EmptyState } from '../../components/common/UIStates';

const FULFILLMENT_STATUS_MAP = {
  PENDING_PAYMENT: { label: 'Order Placed (Payment Pending)', shortLabel: 'Payment Pending' },
  PLACED: { label: 'Order Placed', shortLabel: 'Placed' },
  ACCEPTED: { label: 'Kitchen Confirmed', shortLabel: 'Confirmed' },
  PREPARING: { label: 'Preparing Food', shortLabel: 'Preparing' },
  READY_FOR_PICKUP: { label: 'Ready for Pickup', shortLabel: 'Ready' },
  PICKED_UP: { label: 'Picked Up by Rider', shortLabel: 'Picked Up' },
  OUT_FOR_DELIVERY: { label: 'Out for Delivery', shortLabel: 'In Transit' },
  DELIVERED: { label: 'Delivered', shortLabel: 'Delivered' },
  CANCELLED: { label: 'Cancelled', shortLabel: 'Cancelled' },
};

const PAYMENT_STATUS_MAP = {
  PAID: { label: 'Paid' },
  PENDING: { label: 'Pending' },
  FAILED: { label: 'Failed' },
  REFUNDED: { label: 'Refunded' },
};

export default function AdminOrdersPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialStatus = searchParams.get('status') || 'ALL';

  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState(initialStatus);
  const [searchQuery, setSearchQuery] = useState('');
  const [paymentFilter, setPaymentFilter] = useState('ALL');
  const [methodFilter, setMethodFilter] = useState('ALL');

  // Pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);

  // Selected Order Detail Drawer State
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [actionLoading, setActionLoading] = useState(false);
  const [statusChangeValue, setStatusChangeValue] = useState('');
  const [statusChangeReason, setStatusChangeReason] = useState('');
  const [statusFeedback, setStatusFeedback] = useState(null);

  // Copy Feedback States
  const [copiedOrderId, setCopiedOrderId] = useState(false);
  const [copiedAddress, setCopiedAddress] = useState(false);
  const [copiedTxnRef, setCopiedTxnRef] = useState(false);

  const fetchOrders = async () => {
    try {
      setError(null);
      setLoading(true);
      const res = await getAdminOrders();
      setOrders(res.results || res || []);
    } catch {
      setError('Unable to load platform order oversight records.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, []);

  // Keyboard Escape listener to close drawer
  const handleKeyDown = useCallback((e) => {
    if (e.key === 'Escape') {
      if (selectedOrder) {
        setSelectedOrder(null);
      }
    }
  }, [selectedOrder]);

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [handleKeyDown]);

  // Lock background scroll when drawer is open
  useEffect(() => {
    if (selectedOrder) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = 'unset';
    }
    return () => {
      document.body.style.overflow = 'unset';
    };
  }, [selectedOrder]);

  const handleCopyOrderId = (text) => {
    navigator.clipboard.writeText(text);
    setCopiedOrderId(true);
    setTimeout(() => setCopiedOrderId(false), 2000);
  };

  const handleCopyAddress = (text) => {
    navigator.clipboard.writeText(text);
    setCopiedAddress(true);
    setTimeout(() => setCopiedAddress(false), 2000);
  };

  const handleCopyTxnRef = (text) => {
    navigator.clipboard.writeText(text);
    setCopiedTxnRef(true);
    setTimeout(() => setCopiedTxnRef(false), 2000);
  };

  const handleStatusSubmit = async (e) => {
    e.preventDefault();
    if (!statusChangeValue || !selectedOrder) return;
    if (!statusChangeReason.trim()) {
      alert('Please provide a mandatory operational reason for administrative intervention.');
      return;
    }

    if (!window.confirm(`Are you sure you want to transition order #${selectedOrder.order_number} to "${statusChangeValue}"?`)) {
      return;
    }

    setActionLoading(true);
    setStatusFeedback(null);
    try {
      await updateOrderStatus(selectedOrder.id, {
        status: statusChangeValue,
        reason: statusChangeReason.trim()
      });
      await fetchOrders();

      const newHistoryItem = {
        id: `audit-${Date.now()}`,
        from_status: selectedOrder.status,
        to_status: statusChangeValue,
        changed_by_name: 'Administrator',
        notes: statusChangeReason.trim(),
        created_at: new Date().toISOString()
      };

      setSelectedOrder((prev) => ({
        ...prev,
        status: statusChangeValue,
        status_history: [...(prev.status_history || []), newHistoryItem]
      }));

      setStatusFeedback({
        type: 'success',
        message: `Order status successfully transitioned to ${statusChangeValue}.`
      });
      setStatusChangeValue('');
      setStatusChangeReason('');
    } catch (err) {
      setStatusFeedback({
        type: 'error',
        message: err.response?.data?.error || 'Failed to execute status intervention.'
      });
    } finally {
      setActionLoading(false);
    }
  };

  const filteredOrders = useMemo(() => {
    return orders.filter((o) => {
      if (activeTab === 'AWAITING_PAYMENT') {
        if (o.status !== 'PENDING_PAYMENT') return false;
      } else if (activeTab !== 'ALL' && o.status !== activeTab) {
        return false;
      }

      if (paymentFilter !== 'ALL' && o.payment_status !== paymentFilter) return false;
      if (methodFilter !== 'ALL' && o.payment_method !== methodFilter) return false;

      if (!searchQuery.trim()) return true;
      const q = searchQuery.toLowerCase().trim();
      const orderNum = (o.order_number || o.id || '').toLowerCase();
      const customer = (o.customer_name || (o.customer ? `${o.customer.first_name} ${o.customer.last_name}` : '')).toLowerCase();
      const kitchen = (o.restaurant?.name || '').toLowerCase();
      return orderNum.includes(q) || customer.includes(q) || kitchen.includes(q);
    });
  }, [orders, activeTab, paymentFilter, methodFilter, searchQuery]);

  const totalRecords = filteredOrders.length;
  const totalPages = Math.max(1, Math.ceil(totalRecords / pageSize));
  const paginatedOrders = useMemo(() => {
    const startIndex = (currentPage - 1) * pageSize;
    return filteredOrders.slice(startIndex, startIndex + pageSize);
  }, [filteredOrders, currentPage, pageSize]);

  const counts = useMemo(() => {
    return {
      ALL: orders.length,
      PLACED: orders.filter((o) => o.status === 'PLACED').length,
      ACCEPTED: orders.filter((o) => o.status === 'ACCEPTED').length,
      PREPARING: orders.filter((o) => o.status === 'PREPARING').length,
      READY_FOR_PICKUP: orders.filter((o) => o.status === 'READY_FOR_PICKUP').length,
      OUT_FOR_DELIVERY: orders.filter((o) => o.status === 'OUT_FOR_DELIVERY').length,
      DELIVERED: orders.filter((o) => o.status === 'DELIVERED').length,
      CANCELLED: orders.filter((o) => o.status === 'CANCELLED').length,
      AWAITING_PAYMENT: orders.filter((o) => o.status === 'PENDING_PAYMENT').length,
    };
  }, [orders]);

  // Valid status transitions
  const getAllowedNextStatuses = (current) => {
    switch (current) {
      case 'PENDING_PAYMENT':
        return ['CANCELLED'];
      case 'PLACED':
        return ['ACCEPTED', 'CANCELLED'];
      case 'ACCEPTED':
        return ['PREPARING', 'CANCELLED'];
      case 'PREPARING':
        return ['READY_FOR_PICKUP', 'CANCELLED'];
      case 'READY_FOR_PICKUP':
        return ['OUT_FOR_DELIVERY', 'CANCELLED'];
      case 'OUT_FOR_DELIVERY':
        return ['DELIVERED', 'CANCELLED'];
      default:
        return []; // DELIVERED and CANCELLED are terminal
    }
  };

  // Status Badge Helper
  const renderFulfillmentBadge = (status) => {
    const info = FULFILLMENT_STATUS_MAP[status] || { label: status, shortLabel: status };
    let borderClass = 'border-[#E1E4E9] bg-[#F5F6F8] text-[#202433]';
    if (status === 'CANCELLED') {
      borderClass = 'border-[#FECACA] bg-[#FEF2F2] text-[#991B1B]';
    } else if (status === 'DELIVERED') {
      borderClass = 'border-[#E1E4E9] bg-[#F5F6F8] text-[#202433]';
    } else if (status === 'PENDING_PAYMENT') {
      borderClass = 'border-[#E1E4E9] bg-white text-[#667085]';
    }

    return (
      <span className={`inline-flex items-center px-2.5 py-0.5 rounded text-[11.5px] font-semibold border ${borderClass}`}>
        {info.shortLabel}
      </span>
    );
  };

  const renderPaymentBadge = (status) => {
    const info = PAYMENT_STATUS_MAP[status] || { label: status };
    let borderClass = 'border-[#E1E4E9] bg-[#F5F6F8] text-[#202433]';
    if (status === 'FAILED') {
      borderClass = 'border-[#FECACA] bg-[#FEF2F2] text-[#991B1B]';
    } else if (status === 'PAID') {
      borderClass = 'border-[#BBF7D0] bg-[#F0FDF4] text-[#166534]';
    } else if (status === 'PENDING') {
      borderClass = 'border-[#FED7AA] bg-[#FFF7ED] text-[#9A3412]';
    }

    return (
      <span className={`inline-flex items-center px-2.5 py-0.5 rounded text-[11.5px] font-semibold border ${borderClass}`}>
        {info.label}
      </span>
    );
  };

  return (
    <div className="space-y-6 font-sans">
      {/* 1. HEADER & CONTROLS */}
      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
        <div>
          <div className="text-[11px] font-semibold tracking-wider text-[#667085] uppercase mb-1">
            FULFILMENT OPERATIONS
          </div>
          <h1 className="font-heading font-extrabold text-[27px] leading-tight text-[#202433] tracking-tight">
            Order Oversight
          </h1>
          <p className="text-[14px] text-[#667085] mt-1 font-normal">
            Real-time fulfillment tracking, payment verification, and administrative interventions
          </p>
        </div>

        <button
          type="button"
          onClick={fetchOrders}
          disabled={loading}
          className="self-start sm:self-auto px-4 py-2 rounded-sm border border-[#E1E4E9] bg-white hover:bg-[#F5F6F8] text-[13px] font-semibold text-[#20213A] hover:text-[#526B8A] flex items-center gap-2 transition-colors shadow-xs cursor-pointer disabled:opacity-50"
        >
          <RefreshCw size={14} className={loading ? 'animate-spin text-[#20213A]' : ''} />
          <span>Refresh Orders</span>
        </button>
      </div>

      {/* 2. FULFILLMENT & PAYMENT TABS */}
      <div className="border-b border-[#E1E4E9] flex items-center gap-1 sm:gap-2 overflow-x-auto pb-px">
        {[
          { key: 'ALL', label: 'All Orders' },
          { key: 'PLACED', label: 'Placed' },
          { key: 'ACCEPTED', label: 'Confirmed' },
          { key: 'PREPARING', label: 'Preparing' },
          { key: 'READY_FOR_PICKUP', label: 'Ready' },
          { key: 'OUT_FOR_DELIVERY', label: 'In Transit' },
          { key: 'DELIVERED', label: 'Delivered' },
          { key: 'CANCELLED', label: 'Cancelled' },
          { key: 'AWAITING_PAYMENT', label: 'Payment Pending' },
        ].map((tab) => {
          const isActive = activeTab === tab.key;
          const count = counts[tab.key] || 0;

          return (
            <button
              key={tab.key}
              type="button"
              role="tab"
              aria-selected={isActive}
              onClick={() => {
                setActiveTab(tab.key);
                setCurrentPage(1);
                setSearchParams(tab.key === 'ALL' ? {} : { status: tab.key });
              }}
              className={`flex items-center gap-2 px-3.5 py-2.5 text-[13px] border-b-2 transition-colors whitespace-nowrap cursor-pointer ${
                isActive
                  ? 'border-[#20213A] text-[#20213A] font-semibold'
                  : 'border-transparent text-[#667085] hover:text-[#202433] font-medium'
              }`}
            >
              <span>{tab.label}</span>
              <span className="text-[11px] font-semibold tabular-nums px-2 py-0.5 rounded-sm bg-[#F5F6F8] text-[#667085] border border-[#E1E4E9]">
                {count}
              </span>
            </button>
          );
        })}
      </div>

      {/* 3. FILTERS & SEARCH */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3 flex-wrap">
        <div className="relative flex-1 min-w-[280px] max-w-md">
          <Search size={15} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#667085]" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => {
              setSearchQuery(e.target.value);
              setCurrentPage(1);
            }}
            placeholder="Search by order ID, customer name, or kitchen..."
            className="w-full h-[42px] pl-10 pr-9 text-[13px] rounded-sm border border-[#E1E4E9] bg-white text-[#202433] placeholder-[#A0AEC0] focus:outline-hidden focus:border-[#20213A] focus:ring-1 focus:ring-[#20213A] transition-colors"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => {
                setSearchQuery('');
                setCurrentPage(1);
              }}
              className="absolute right-3 top-1/2 -translate-y-1/2 text-[#667085] hover:text-[#202433] p-1"
              aria-label="Clear search"
            >
              <X size={14} />
            </button>
          )}
        </div>

        <div className="flex items-center gap-2">
          <select
            value={paymentFilter}
            onChange={(e) => {
              setPaymentFilter(e.target.value);
              setCurrentPage(1);
            }}
            aria-label="Filter by payment status"
            className="h-[42px] text-[13px] rounded-sm border border-[#E1E4E9] bg-white px-3 text-[#202433] font-medium focus:outline-hidden"
          >
            <option value="ALL">All Payment States</option>
            <option value="PAID">Paid</option>
            <option value="PENDING">Pending</option>
            <option value="FAILED">Failed</option>
            <option value="REFUNDED">Refunded</option>
          </select>

          <select
            value={methodFilter}
            onChange={(e) => {
              setMethodFilter(e.target.value);
              setCurrentPage(1);
            }}
            aria-label="Filter by payment method"
            className="h-[42px] text-[13px] rounded-sm border border-[#E1E4E9] bg-white px-3 text-[#202433] font-medium focus:outline-hidden"
          >
            <option value="ALL">All Payment Methods</option>
            <option value="MOCK_ONLINE">Simulated Gateway</option>
            <option value="COD">Cash on Delivery</option>
          </select>

          <span className="text-[12.5px] font-medium text-[#667085] tabular-nums shrink-0 ml-2">
            Showing {filteredOrders.length} of {orders.length} orders
          </span>
        </div>
      </div>

      {/* 4. ORDERS DATA TABLE */}
      <div className="bg-white rounded-xl border border-[#E1E4E9] overflow-hidden shadow-xs">
        {loading ? (
          <div className="p-6">
            <SkeletonLoader variant="table" count={pageSize} />
          </div>
        ) : error ? (
          <div className="p-6">
            <ErrorState message={error} onRetry={fetchOrders} />
          </div>
        ) : filteredOrders.length === 0 ? (
          <div className="py-12 text-center">
            <EmptyState
              title="No orders found"
              message="No order records match your selected fulfillment status or query."
            />
          </div>
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-[13px] min-w-[980px]">
                <thead>
                  <tr className="border-b border-[#E1E4E9] text-[#667085] text-[11.5px] font-semibold bg-[#F5F6F8] h-[48px]">
                    <th className="py-3 px-4 w-[18%]">Order ID &bull; Placed</th>
                    <th className="py-3 px-4 w-[18%]">Customer</th>
                    <th className="py-3 px-4 w-[18%]">Kitchen</th>
                    <th className="py-3 px-4 w-[14%]">Rider Dispatch</th>
                    <th className="py-3 px-4 w-[11%]">Amount</th>
                    <th className="py-3 px-4 w-[11%]">Status</th>
                    <th className="py-3 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E1E4E9]">
                  {paginatedOrders.map((o) => (
                    <tr key={o.id} className="hover:bg-[#F5F6F8] transition-colors h-[64px]">
                      {/* Order Number & Timestamp */}
                      <td className="py-3.5 px-4">
                        <span className="font-bold text-[14px] text-[#202433] tabular-nums block font-mono">
                          {o.order_number}
                        </span>
                        <span className="text-[11.5px] text-[#667085] tabular-nums block mt-0.5">
                          {o.placed_at ? new Date(o.placed_at).toLocaleDateString([], { day: '2-digit', month: 'short', year: 'numeric' }) : '—'}
                          {' · '}
                          {o.placed_at ? new Date(o.placed_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}
                        </span>
                      </td>

                      {/* Customer */}
                      <td className="py-3.5 px-4">
                        <span className="font-medium text-[#202433] text-[13.5px] block truncate">
                          {o.customer_name || 'Customer'}
                        </span>
                        <span className="text-[12px] font-mono text-[#667085] tabular-nums block mt-0.5">
                          {o.customer_phone || '—'}
                        </span>
                      </td>

                      {/* Kitchen */}
                      <td className="py-3.5 px-4">
                        <span className="font-medium text-[#202433] text-[13.5px] block truncate">
                          {o.restaurant?.name || 'Partner Kitchen'}
                        </span>
                        <span className="text-[12px] text-[#667085] block mt-0.5">
                          {o.restaurant?.city || 'Ahmedabad'}
                        </span>
                      </td>

                      {/* Rider */}
                      <td className="py-3.5 px-4">
                        <span className="font-medium text-[#202433] text-[13px] block truncate">
                          {o.delivery_partner_details?.name || 'Unassigned'}
                        </span>
                        <span className="text-[11.5px] text-[#667085] block mt-0.5">
                          {o.delivery_partner_details ? 'Assigned' : 'Pending Allocation'}
                        </span>
                      </td>

                      {/* Amount */}
                      <td className="py-3.5 px-4">
                        <span className="font-bold tabular-nums text-[13.5px] text-[#202433] block">
                          {formatMoney(o.total_amount)}
                        </span>
                        <span className="text-[11px] text-[#667085] block mt-0.5">
                          {o.payment_status === 'PAID' ? 'Paid' : 'Due'}
                        </span>
                      </td>

                      {/* Status */}
                      <td className="py-3.5 px-4">
                        <div className="space-y-1">
                          {renderFulfillmentBadge(o.status)}
                          <div>{renderPaymentBadge(o.payment_status)}</div>
                        </div>
                      </td>

                      {/* Action */}
                      <td className="py-3.5 px-4 text-right">
                        <button
                          type="button"
                          onClick={() => {
                            setSelectedOrder(o);
                            setStatusFeedback(null);
                            setStatusChangeValue('');
                            setStatusChangeReason('');
                          }}
                          className="px-3 py-1.5 rounded-lg border border-[#E1E4E9] bg-white hover:bg-[#F5F6F8] text-[12.5px] font-semibold text-[#20213A] hover:text-[#526B8A] transition-colors cursor-pointer"
                        >
                          Inspect
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination Controls */}
            <div className="flex flex-col sm:flex-row items-center justify-between p-4 border-t border-[#E1E4E9] text-xs text-[#667085] bg-[#F5F6F8] gap-3">
              <div className="flex items-center gap-2">
                <span>
                  Showing {(currentPage - 1) * pageSize + 1}–
                  {Math.min(currentPage * pageSize, totalRecords)} of {totalRecords} orders
                </span>
                <span className="text-[#E1E4E9]">|</span>
                <label className="flex items-center gap-1 text-[12px]">
                  <span>Rows:</span>
                  <select
                    value={pageSize}
                    onChange={(e) => {
                      setPageSize(Number(e.target.value));
                      setCurrentPage(1);
                    }}
                    className="border border-[#E1E4E9] bg-white rounded-sm px-2 py-0.5 text-xs text-[#202433] font-medium focus:outline-hidden"
                  >
                    <option value={10}>10</option>
                    <option value={20}>20</option>
                    <option value={50}>50</option>
                  </select>
                </label>
              </div>

              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  disabled={currentPage === 1}
                  className="px-2.5 py-1.5 rounded-lg border border-[#E1E4E9] bg-white hover:bg-[#F5F6F8] text-[#202433] disabled:opacity-40 disabled:cursor-not-allowed transition-colors font-medium flex items-center gap-1"
                >
                  <ChevronLeft size={13} />
                  <span>Previous</span>
                </button>

                <span className="px-3 font-semibold text-[#202433] tabular-nums">
                  Page {currentPage} of {totalPages}
                </span>

                <button
                  type="button"
                  onClick={() => setCurrentPage((p) => Math.min(totalPages, p + 1))}
                  disabled={currentPage === totalPages}
                  className="px-2.5 py-1.5 rounded-lg border border-[#E1E4E9] bg-white hover:bg-[#F5F6F8] text-[#202433] disabled:opacity-40 disabled:cursor-not-allowed transition-colors font-medium flex items-center gap-1"
                >
                  <span>Next</span>
                  <ChevronRight size={13} />
                </button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* ==================================================================== */}
      {/* 5. REDESIGNED ORDER INSPECT DRAWER (Width: 620–680px, max: 48vw)     */}
      {/* ==================================================================== */}
      {selectedOrder && (() => {
        // Financial calculation verification
        const foodSubtotal = Number(selectedOrder.subtotal || 0);
        const deliveryFee = Number(selectedOrder.delivery_fee || 0);
        const taxes = Number(selectedOrder.tax_amount || 0);
        const platformFee = Number(selectedOrder.platform_fee || 0);
        const discount = Number(selectedOrder.discount_amount || 0);
        const storedTotal = Number(selectedOrder.total_amount || 0);
        const calculatedTotal = foodSubtotal + deliveryFee + taxes + platformFee - discount;
        const hasReconciliationMismatch = Math.abs(calculatedTotal - storedTotal) > 0.05;

        // Address concatenation
        const addr = selectedOrder.address_snapshot || selectedOrder.delivery_address || {};
        const fullAddressText = [
          addr.receiver_name ? `${addr.receiver_name} (${addr.receiver_phone || ''})` : null,
          addr.address_line,
          addr.landmark ? `Near ${addr.landmark}` : null,
          addr.city,
          addr.state,
          addr.postal_code ? `PIN: ${addr.postal_code}` : null
        ].filter(Boolean).join(', ');

        const allowedNext = getAllowedNextStatuses(selectedOrder.status);

        return (
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="order-drawer-title"
            className="fixed inset-0 z-50 overflow-hidden font-sans"
          >
            {/* Backdrop */}
            <div
              onClick={() => setSelectedOrder(null)}
              className="absolute inset-0 bg-black/40 backdrop-blur-xs transition-opacity"
            />

            <div className="fixed inset-y-0 right-0 max-w-full flex pl-6">
              <div className="w-screen w-[640px] max-w-[48vw] md:max-w-[80vw] sm:max-w-full bg-white border-l border-[#E1E4E9] shadow-2xl flex flex-col justify-between h-screen h-[100dvh]">
                
                {/* REGION A: FIXED HEADER */}
                <div className="p-6 border-b border-[#E1E4E9] flex items-start justify-between bg-white shrink-0">
                  <div className="space-y-1.5">
                    <div className="flex items-center gap-2">
                      <h2
                        id="order-drawer-title"
                        className="text-[19px] font-[650] text-[#202433] tracking-tight font-mono"
                      >
                        Order {selectedOrder.order_number}
                      </h2>
                      <button
                        type="button"
                        onClick={() => handleCopyOrderId(selectedOrder.order_number)}
                        className="p-1 rounded text-[#667085] hover:text-[#202433] hover:bg-[#F5F6F8] transition-colors cursor-pointer"
                        title={copiedOrderId ? 'Copied!' : 'Copy Order ID'}
                        aria-label="Copy Order ID"
                      >
                        {copiedOrderId ? (
                          <Check size={13} className="text-[#247A62]" />
                        ) : (
                          <Copy size={13} />
                        )}
                      </button>
                      {copiedOrderId && (
                        <span className="text-[11px] font-medium text-[#247A62]">
                          Copied!
                        </span>
                      )}
                    </div>

                    <p className="text-[12px] text-[#667085] tabular-nums">
                      Placed: {selectedOrder.placed_at
                        ? new Date(selectedOrder.placed_at).toLocaleDateString([], {
                            day: 'numeric',
                            month: 'long',
                            year: 'numeric'
                          }) +
                          ', ' +
                          new Date(selectedOrder.placed_at).toLocaleTimeString([], {
                            hour: 'numeric',
                            minute: '2-digit'
                          })
                        : 'Timestamp unavailable'}
                    </p>

                    {/* Explicit Outlined Statuses */}
                    <div className="flex items-center gap-2 pt-1 flex-wrap">
                      <div className="flex items-center gap-1.5 px-2.5 py-0.5 rounded border border-[#E1E4E9] bg-[#F5F6F8] text-[11.5px] font-medium">
                        <span className="text-[#667085]">Payment:</span>
                        <span className="font-semibold text-[#202433]">
                          {PAYMENT_STATUS_MAP[selectedOrder.payment_status]?.label || selectedOrder.payment_status}
                        </span>
                      </div>

                      <div className="flex items-center gap-1.5 px-2.5 py-0.5 rounded border border-[#E1E4E9] bg-[#F5F6F8] text-[11.5px] font-medium">
                        <span className="text-[#667085]">Fulfilment:</span>
                        <span className="font-semibold text-[#202433]">
                          {FULFILLMENT_STATUS_MAP[selectedOrder.status]?.label || selectedOrder.status}
                        </span>
                      </div>
                    </div>
                  </div>

                  <button
                    type="button"
                    onClick={() => setSelectedOrder(null)}
                    className="p-1.5 rounded-lg border border-[#E1E4E9] bg-white text-[#667085] hover:text-[#202433] hover:bg-[#F5F6F8] transition-colors cursor-pointer"
                    title="Close Drawer"
                    aria-label="Close Drawer"
                  >
                    <X size={16} />
                  </button>
                </div>

                {/* REGION B: INDEPENDENTLY SCROLLABLE ORDER DETAILS */}
                <div className="flex-1 overflow-y-auto p-6 space-y-7 [scrollbar-width:thin] scrollbar-color-[#E1E4E9_transparent]">
                  {/* Feedback Banner */}
                  {statusFeedback && (
                    <div
                      className={`p-3.5 rounded-sm border text-[13px] font-medium flex items-center gap-2 ${
                        statusFeedback.type === 'success'
                          ? 'bg-[#F0FDF4] border-[#BBF7D0] text-[#166534]'
                          : 'bg-[#FEF2F2] border-[#FECACA] text-[#991B1B]'
                      }`}
                    >
                      {statusFeedback.type === 'success' ? (
                        <CheckCircle2 size={16} className="shrink-0" />
                      ) : (
                        <AlertTriangle size={16} className="shrink-0" />
                      )}
                      <span>{statusFeedback.message}</span>
                    </div>
                  )}

                  {/* Financial Discrepancy Warning */}
                  {hasReconciliationMismatch && (
                    <div className="p-3.5 rounded-lg border border-[#FED7AA] bg-[#FFF7ED] text-[#9A3412] text-[12.5px] space-y-1">
                      <div className="flex items-center gap-1.5 font-semibold">
                        <AlertTriangle size={15} />
                        <span>Reconciliation Discrepancy Warning</span>
                      </div>
                      <p className="text-[12px] leading-relaxed">
                        Calculated components (₹{calculatedTotal.toFixed(2)}) differ from stored total (₹{storedTotal.toFixed(2)}). Investigation recommended.
                      </p>
                    </div>
                  )}

                  {/* 3. CUSTOMER, KITCHEN AND DELIVERY INFORMATION */}
                  <div className="space-y-3">
                    <h3 className="text-[12px] font-semibold text-[#667085] uppercase tracking-wider">
                      Stakeholder Entities
                    </h3>
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 border border-[#E1E4E9] rounded-xl p-4 bg-white">
                      {/* Customer */}
                      <div className="space-y-1 min-w-0">
                        <span className="text-[11px] font-semibold text-[#667085] uppercase tracking-wider block">
                          Customer
                        </span>
                        <span className="text-[14px] font-medium text-[#202433] block truncate">
                          {selectedOrder.customer_name || 'Customer'}
                        </span>
                        {selectedOrder.customer_phone ? (
                          <a
                            href={`tel:${selectedOrder.customer_phone}`}
                            className="text-[12px] font-mono text-[#526B8A] hover:underline block truncate"
                          >
                            {selectedOrder.customer_phone}
                          </a>
                        ) : (
                          <span className="text-[12px] text-[#98A2B3] block">No phone recorded</span>
                        )}
                      </div>

                      {/* Kitchen */}
                      <div className="space-y-1 min-w-0 border-t sm:border-t-0 sm:border-l border-[#E1E4E9] sm:pl-4 pt-3 sm:pt-0">
                        <span className="text-[11px] font-semibold text-[#667085] uppercase tracking-wider block">
                          Kitchen
                        </span>
                        <span className="text-[14px] font-medium text-[#202433] block truncate">
                          {selectedOrder.restaurant?.name || 'Selected Kitchen'}
                        </span>
                        <span className="text-[12px] text-[#667085] block truncate">
                          {selectedOrder.restaurant?.city || 'Ahmedabad Hub'}
                        </span>
                      </div>

                      {/* Delivery Partner */}
                      <div className="space-y-1 min-w-0 border-t sm:border-t-0 sm:border-l border-[#E1E4E9] sm:pl-4 pt-3 sm:pt-0">
                        <span className="text-[11px] font-semibold text-[#667085] uppercase tracking-wider block">
                          Delivery Partner
                        </span>
                        {selectedOrder.delivery_partner_details ? (
                          <>
                            <span className="text-[14px] font-medium text-[#202433] block truncate">
                              {selectedOrder.delivery_partner_details.name}
                            </span>
                            <span className="text-[12px] font-mono text-[#526B8A] block truncate">
                              {selectedOrder.delivery_partner_details.phone || 'Assigned'}
                            </span>
                            <span className="text-[11px] font-mono text-[#667085] block truncate">
                              {selectedOrder.delivery_partner_details.vehicle_number || ''}
                            </span>
                          </>
                        ) : (
                          <>
                            <span className="text-[13.5px] font-medium text-[#667085] block">
                              Unassigned
                            </span>
                            <span className="text-[11.5px] text-[#98A2B3] block">
                              Awaiting dispatch allocation
                            </span>
                          </>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* 4. DELIVERY ADDRESS */}
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <h3 className="text-[12px] font-semibold text-[#667085] uppercase tracking-wider">
                        Delivery Destination
                      </h3>
                      {fullAddressText && (
                        <button
                          type="button"
                          onClick={() => handleCopyAddress(fullAddressText)}
                          className="text-[12px] text-[#526B8A] hover:text-[#20213A] flex items-center gap-1 cursor-pointer"
                        >
                          {copiedAddress ? (
                            <>
                              <Check size={12} className="text-[#247A62]" />
                              <span className="text-[#247A62]">Copied!</span>
                            </>
                          ) : (
                            <>
                              <Copy size={12} />
                              <span>Copy Address</span>
                            </>
                          )}
                        </button>
                      )}
                    </div>

                    <div className="p-4 rounded-xl border border-[#E1E4E9] bg-[#F5F6F8] space-y-1 text-[13px]">
                      <div className="flex items-center justify-between gap-2">
                        <div className="font-semibold text-[#202433] flex items-center gap-1.5">
                          <MapPin size={13} className="text-[#526B8A] shrink-0" />
                          <span>{addr.receiver_name || selectedOrder.customer_name || 'Customer'}</span>
                          {addr.receiver_phone && (
                            <span className="text-[12px] font-mono text-[#667085]">
                              &bull; {addr.receiver_phone}
                            </span>
                          )}
                        </div>

                        {addr.latitude && addr.longitude && (
                          <a
                            href={`https://www.google.com/maps?q=${addr.latitude},${addr.longitude}`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-[11.5px] text-[#526B8A] hover:underline flex items-center gap-1 font-medium"
                          >
                            <span>Open Maps</span>
                            <ExternalLink size={11} />
                          </a>
                        )}
                      </div>

                      <p className="text-[#202433] pl-5 pt-0.5">
                        {addr.address_line || 'No street address recorded'}
                        {addr.landmark ? `, Near ${addr.landmark}` : ''}
                      </p>

                      <p className="text-[#667085] pl-5 text-[12px] tabular-nums">
                        {addr.city || 'Ahmedabad'}, {addr.state || 'Gujarat'}
                        {addr.postal_code ? ` · PIN: ${addr.postal_code}` : ''}
                      </p>
                    </div>
                  </div>

                  {/* 5. ORDERED ITEMS AND FINANCIAL BREAKDOWN */}
                  <div className="space-y-3">
                    <h3 className="text-[12px] font-semibold text-[#667085] uppercase tracking-wider">
                      Ordered Items &amp; Accounting Breakdown
                    </h3>
                    
                    <div className="border border-[#E1E4E9] rounded-xl overflow-hidden bg-white">
                      <table className="w-full text-left text-[13px]">
                        <thead className="bg-[#F5F6F8] border-b border-[#E1E4E9] text-[#667085] text-[11.5px] font-semibold">
                          <tr>
                            <th className="py-2.5 px-3.5">Item Description</th>
                            <th className="py-2.5 px-3 text-center">Qty</th>
                            <th className="py-2.5 px-3 text-right">Unit Price</th>
                            <th className="py-2.5 px-3.5 text-right">Line Total</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-[#E1E4E9]">
                          {selectedOrder.items && selectedOrder.items.length > 0 ? (
                            selectedOrder.items.map((it, idx) => {
                              // Critical fix: map actual unit_price and line_total
                              const unitPrice = Number(it.unit_price ?? it.price ?? 0);
                              const qty = Number(it.quantity || 1);
                              const lineTotal = Number(it.line_total ?? (unitPrice * qty));

                              return (
                                <tr key={it.id || idx} className="hover:bg-[#F5F6F8] transition-colors">
                                  <td className="py-2.5 px-3.5 font-medium text-[#202433]">
                                    <div>{it.item_name || it.name || 'Dish Item'}</div>
                                    {it.special_instructions && (
                                      <span className="text-[11px] text-[#667085] italic block">
                                        Note: {it.special_instructions}
                                      </span>
                                    )}
                                  </td>
                                  <td className="py-2.5 px-3 text-center tabular-nums font-mono text-[#202433]">
                                    {qty}
                                  </td>
                                  <td className="py-2.5 px-3 text-right tabular-nums text-[#667085]">
                                    {formatMoney(unitPrice)}
                                  </td>
                                  <td className="py-2.5 px-3.5 text-right font-semibold tabular-nums text-[#202433]">
                                    {formatMoney(lineTotal)}
                                  </td>
                                </tr>
                              );
                            })
                          ) : (
                            <tr>
                              <td colSpan={4} className="py-4 text-center text-[#667085] italic text-[12.5px]">
                                No line items recorded in order snapshot.
                              </td>
                            </tr>
                          )}
                        </tbody>
                      </table>

                      {/* Financial Reconciliation Breakdown */}
                      <div className="p-4 bg-[#F5F6F8] border-t border-[#E1E4E9] space-y-2 text-[12.5px]">
                        <div className="flex justify-between text-[#667085]">
                          <span>Food Subtotal</span>
                          <span className="font-semibold tabular-nums text-[#202433]">
                            {formatMoney(foodSubtotal)}
                          </span>
                        </div>

                        <div className="flex justify-between text-[#667085]">
                          <span>Delivery Fleet Fee</span>
                          <span className="font-medium tabular-nums text-[#202433]">
                            {formatMoney(deliveryFee)}
                          </span>
                        </div>

                        <div className="flex justify-between text-[#667085]">
                          <span>Taxes &amp; Statutory GST (5%)</span>
                          <span className="font-medium tabular-nums text-[#202433]">
                            {formatMoney(taxes)}
                          </span>
                        </div>

                        <div className="flex justify-between text-[#667085]">
                          <span>Platform Convenience Fee</span>
                          <span className="font-medium tabular-nums text-[#202433]">
                            {formatMoney(platformFee)}
                          </span>
                        </div>

                        {discount > 0 && (
                          <div className="flex justify-between text-[#16866A] font-medium">
                            <span>Promo Voucher Discount</span>
                            <span className="tabular-nums">−{formatMoney(discount)}</span>
                          </div>
                        )}

                        <div className="flex justify-between items-center pt-2.5 border-t border-[#E1E4E9]">
                          <span className="font-bold text-[14px] text-[#202433]">
                            {selectedOrder.payment_status === 'PAID' ? 'Total Paid' : 'Amount Due'}
                          </span>
                          <span className="text-[18px] font-[650] text-[#202433] tabular-nums">
                            {formatMoney(storedTotal)}
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>

                  {/* 6. PAYMENT GATEWAY DETAILS */}
                  <div className="space-y-3">
                    <h3 className="text-[12px] font-semibold text-[#667085] uppercase tracking-wider">
                      Payment Gateway Details
                    </h3>

                    <div className="p-4 rounded-xl border border-[#E1E4E9] bg-white grid grid-cols-2 gap-4 text-[13px]">
                      <div>
                        <span className="text-[11.5px] text-[#667085] font-normal block">
                          Payment Method
                        </span>
                        <span className="font-semibold text-[#202433] block mt-0.5">
                          {selectedOrder.payment_method === 'COD'
                            ? 'Cash on Delivery (Doorstep)'
                            : 'Simulated Gateway (UPI / Card)'}
                        </span>
                      </div>

                      <div>
                        <span className="text-[11.5px] text-[#667085] font-normal block">
                          Settlement Status
                        </span>
                        <span className="font-semibold text-[#202433] block mt-0.5">
                          {selectedOrder.payment_status === 'PAID' ? 'Settled (Authorized)' : 'Pending Settlement'}
                        </span>
                      </div>

                      <div>
                        <span className="text-[11.5px] text-[#667085] font-normal block">
                          Transaction Reference
                        </span>
                        <div className="flex items-center gap-1.5 mt-0.5">
                          <span className="font-mono text-[12px] text-[#202433] truncate max-w-[170px]">
                            {selectedOrder.payment_transaction?.transaction_id || `MOCK-TX-${selectedOrder.id.slice(0, 8).toUpperCase()}`}
                          </span>
                          <button
                            type="button"
                            onClick={() => handleCopyTxnRef(selectedOrder.payment_transaction?.transaction_id || `MOCK-TX-${selectedOrder.id.slice(0, 8).toUpperCase()}`)}
                            className="p-0.5 text-[#667085] hover:text-[#202433] cursor-pointer"
                            title={copiedTxnRef ? 'Copied!' : 'Copy Reference'}
                          >
                            {copiedTxnRef ? <Check size={12} className="text-[#247A62]" /> : <Copy size={12} />}
                          </button>
                        </div>
                      </div>

                      <div>
                        <span className="text-[11.5px] text-[#667085] font-normal block">
                          Gateway Provider
                        </span>
                        <span className="text-[12.5px] text-[#202433] font-medium block mt-0.5">
                          BiteMint Sandbox Gateway
                        </span>
                      </div>

                      <div className="col-span-2 pt-2 border-t border-[#E1E4E9]">
                        <span className="text-[11px] text-[#667085] block font-medium">
                          Gateway Environment:
                        </span>
                        <span className="text-[11.5px] text-[#B7791F] font-medium block mt-0.5">
                          Sandbox Environment — Zero real funds transferred.
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* 7. FULFILMENT AUDIT TIMELINE */}
                  <div className="space-y-3">
                    <h3 className="text-[12px] font-semibold text-[#667085] uppercase tracking-wider">
                      Fulfilment Audit Timeline
                    </h3>

                    <div className="p-4 rounded-xl border border-[#E1E4E9] bg-white">
                      {selectedOrder.status_history && selectedOrder.status_history.length > 0 ? (
                        <div className="relative pl-5 space-y-5 before:absolute before:left-2 before:top-2 before:bottom-2 before:w-0.5 before:bg-[#E1E4E9]">
                          {selectedOrder.status_history.map((h, i) => {
                            const eventTime = new Date(h.created_at);
                            const label = FULFILLMENT_STATUS_MAP[h.to_status]?.label || h.to_status;

                            return (
                              <div key={h.id || i} className="relative text-[13px]">
                                {/* Dot indicator */}
                                <div className="absolute -left-5 top-1.5 w-2.5 h-2.5 rounded-full bg-[#20213A] ring-4 ring-white" />
                                
                                <div className="flex items-center justify-between gap-2">
                                  <span className="font-semibold text-[#202433]">
                                    {label}
                                  </span>
                                  <span className="text-[11.5px] tabular-nums text-[#667085] shrink-0 font-mono">
                                    {eventTime.toLocaleDateString([], { month: 'short', day: 'numeric' })}{' '}
                                    {eventTime.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                  </span>
                                </div>

                                <p className="text-[12px] text-[#667085] mt-0.5">
                                  {h.notes || `Transitioned from ${h.from_status || 'Initial'}`}
                                  {h.changed_by_name && (
                                    <span> &bull; Actor: {h.changed_by_name}</span>
                                  )}
                                </p>
                              </div>
                            );
                          })}
                        </div>
                      ) : (
                        <div className="text-[12.5px] text-[#667085] flex items-center gap-2">
                          <Clock size={13} />
                          <span>Order snapshot initialized &bull; No intermediate transitions recorded</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>

                {/* REGION C: FIXED ADMINISTRATIVE ACTION FOOTER */}
                <div className="p-5 border-t border-[#E1E4E9] bg-white shrink-0">
                  {allowedNext.length > 0 ? (
                    <form onSubmit={handleStatusSubmit} className="space-y-3">
                      <div className="flex items-center gap-2">
                        <ShieldAlert size={15} className="text-[#20213A]" />
                        <span className="font-semibold text-[13px] text-[#202433]">
                          Administrative Status Intervention
                        </span>
                      </div>

                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                        <select
                          value={statusChangeValue}
                          onChange={(e) => setStatusChangeValue(e.target.value)}
                          className="h-[38px] text-[13px] rounded-sm border border-[#E1E4E9] bg-white text-[#202433] px-3 focus:outline-hidden focus:border-[#20213A]"
                        >
                          <option value="">Select Allowed Target Status...</option>
                          {allowedNext.map((st) => (
                            <option key={st} value={st}>
                              {FULFILLMENT_STATUS_MAP[st]?.label || st}
                            </option>
                          ))}
                        </select>

                        <input
                          type="text"
                          value={statusChangeReason}
                          onChange={(e) => setStatusChangeReason(e.target.value)}
                          placeholder="Reason for intervention *"
                          required
                          className="h-[38px] text-[13px] rounded-sm border border-[#E1E4E9] bg-white text-[#202433] px-3 placeholder-[#A0AEC0] focus:outline-hidden focus:border-[#20213A]"
                        />
                      </div>

                      <div className="flex items-center justify-end pt-1">
                        <button
                          type="submit"
                          disabled={actionLoading || !statusChangeValue || !statusChangeReason.trim()}
                          className="px-4 py-2 rounded-sm bg-[#20213A] hover:bg-[#344C68] text-white text-[13px] font-semibold transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
                        >
                          {actionLoading ? 'Executing...' : 'Execute Status Intervention'}
                        </button>
                      </div>
                    </form>
                  ) : (
                    <div className="text-[12.5px] text-[#667085] italic">
                      Order is in a terminal state ({selectedOrder.status}). No further interventions permitted.
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        );
      })()}
    </div>
  );
}
