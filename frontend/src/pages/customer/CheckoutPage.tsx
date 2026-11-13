import React, { useEffect, useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useSelector, useDispatch } from 'react-redux';
import {
  MapPin,
  CreditCard,
  Banknote,
  ShieldCheck,
  Plus,
  CheckCircle2,
  AlertCircle,
  Loader2,
} from 'lucide-react';
import { RootState } from '../../app/store';
import { setCart } from '../../features/cart/cartSlice';
import { Address } from '../../types';
import axiosClient from '../../api/axiosClient';
import { LeafletMap } from '../../components/maps/LeafletMap';
import { PaymentSimulationModal } from '../../components/modals/PaymentSimulationModal';

export const CheckoutPage: React.FC = () => {
  const navigate = useNavigate();
  const dispatch = useDispatch();
  const { cart } = useSelector((state: RootState) => state.cart);
  const { user } = useSelector((state: RootState) => state.auth);

  const [addresses, setAddresses] = useState<Address[]>([]);
  const [selectedAddressId, setSelectedAddressId] = useState<string>('');
  const [paymentMethod, setPaymentMethod] = useState<'COD' | 'MOCK_ONLINE'>('MOCK_ONLINE');
  const [specialInstructions, setSpecialInstructions] = useState('');
  
  // New Address Form State
  const [showAddressForm, setShowAddressForm] = useState(false);
  const [newReceiverName, setNewReceiverName] = useState(user?.first_name || '');
  const [newReceiverPhone, setNewReceiverPhone] = useState(user?.phone || '+91');
  const [newAddressLine, setNewAddressLine] = useState('');
  const [newCity, setNewCity] = useState('Ahmedabad');
  const [newState, setNewState] = useState('Gujarat');
  const [newPostalCode, setNewPostalCode] = useState('380001');
  const [newLatitude, setNewLatitude] = useState<number>(23.0225);
  const [newLongitude, setNewLongitude] = useState<number>(72.5714);

  // Serviceability check state
  const [serviceableInfo, setServiceableInfo] = useState<{ is_serviceable: boolean; message?: string } | null>(null);

  // Payment simulation state
  const [simulationModalOpen, setSimulationModalOpen] = useState(false);
  const [createdOrderDetails, setCreatedOrderDetails] = useState<{
    id: string;
    orderNumber: string;
    amount: number;
    txRef: string;
  } | null>(null);

  const [placingOrder, setPlacingOrder] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    const fetchAddresses = async () => {
      try {
        const res = await axiosClient.get('/addresses/');
        const list: Address[] = res.data.results || res.data || [];
        setAddresses(list);
        const def = list.find((a) => a.is_default) || list[0];
        if (def) {
          setSelectedAddressId(def.id);
          checkServiceability(def.postal_code);
        }
      } catch (err) {
        console.error(err);
      }
    };
    fetchAddresses();
  }, []);

  const checkServiceability = async (pincode: string) => {
    try {
      const res = await axiosClient.get(`/serviceability/check/?pincode=${pincode}`);
      setServiceableInfo(res.data);
    } catch (err: any) {
      setServiceableInfo({
        is_serviceable: false,
        message: err.response?.data?.message || 'Unsupported PIN code.',
      });
    }
  };

  const handleSelectAddress = (addr: Address) => {
    setSelectedAddressId(addr.id);
    checkServiceability(addr.postal_code);
  };

  const handleSaveNewAddress = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await axiosClient.post('/addresses/', {
        receiver_name: newReceiverName,
        receiver_phone: newReceiverPhone,
        address_line: newAddressLine,
        city: newCity,
        state: newState,
        postal_code: newPostalCode,
        latitude: newLatitude,
        longitude: newLongitude,
        is_default: true,
      });
      const createdAddr = res.data;
      setAddresses([createdAddr, ...addresses]);
      setSelectedAddressId(createdAddr.id);
      setShowAddressForm(false);
      checkServiceability(createdAddr.postal_code);
    } catch (err: any) {
      alert(err.response?.data?.message || 'Failed to save address.');
    }
  };

  const handlePlaceOrder = async () => {
    if (!selectedAddressId) {
      setErrorMsg('Please select or add a delivery address.');
      return;
    }
    if (serviceableInfo && !serviceableInfo.is_serviceable) {
      setErrorMsg('Selected delivery address PIN code is outside our serviceable zones.');
      return;
    }

    setPlacingOrder(true);
    setErrorMsg(null);

    const idempotencyKey = `ORDER-${Date.now()}-${Math.random().toString(36).substring(2, 9)}`;

    try {
      const res = await axiosClient.post('/orders/create/', {
        address_id: selectedAddressId,
        payment_method: paymentMethod,
        special_instructions: specialInstructions,
        idempotency_key: idempotencyKey,
      });

      if (res.data.success) {
        const order = res.data.order;
        if (paymentMethod === 'MOCK_ONLINE') {
          // Open branded simulation modal
          setCreatedOrderDetails({
            id: order.id,
            orderNumber: order.order_number,
            amount: order.total_amount,
            txRef: res.data.payment.transaction_reference,
          });
          setSimulationModalOpen(true);
        } else {
          // COD order confirmed directly
          navigate(`/orders/${order.id}/tracking`);
        }
      }
    } catch (err: any) {
      setErrorMsg(err.response?.data?.message || 'Failed to place order.');
    } finally {
      setPlacingOrder(false);
    }
  };

  if (!cart || cart.items.length === 0) {
    return (
      <div className="max-w-md mx-auto text-center py-20">
        <h2 className="text-xl font-bold">Your cart is empty.</h2>
        <Link to="/restaurants" className="text-brand-green mt-2 inline-block">Browse restaurants</Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      <div>
        <h1 className="font-heading font-extrabold text-3xl text-brand-forest dark:text-white">
          Secure Checkout
        </h1>
        <p className="text-xs text-brand-text-secondary mt-0.5">
          Order from <strong className="font-semibold text-brand-green-dark">{cart.restaurant_name}</strong>
        </p>
      </div>

      {errorMsg && (
        <div className="p-4 rounded-2xl bg-red-50 text-red-700 text-xs font-semibold border border-red-200 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 flex-shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        
        {/* Left Column: Addresses & Payment Selection */}
        <div className="lg:col-span-7 space-y-6">
          
          {/* 1. Address Selection */}
          <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <MapPin className="w-5 h-5 text-brand-green-dark" />
                <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">
                  1. Delivery Destination (India Only)
                </h3>
              </div>
              <button
                onClick={() => setShowAddressForm(!showAddressForm)}
                className="text-xs font-bold text-brand-green-dark hover:underline flex items-center gap-1"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>{showAddressForm ? 'Cancel' : 'Add New Address'}</span>
              </button>
            </div>

            {/* Saved Addresses Cards */}
            {!showAddressForm && (
              <div className="space-y-3">
                {addresses.map((addr) => {
                  const isSelected = addr.id === selectedAddressId;
                  return (
                    <div
                      key={addr.id}
                      onClick={() => handleSelectAddress(addr)}
                      className={`p-4 rounded-2xl border cursor-pointer transition-all ${
                        isSelected
                          ? 'border-brand-green bg-brand-mint/40 dark:bg-brand-forest/20 shadow-sm'
                          : 'border-brand-border hover:bg-brand-bg'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-heading font-bold text-xs uppercase px-2 py-0.5 rounded bg-brand-mint text-brand-forest">
                          {addr.label}
                        </span>
                        {isSelected && <CheckCircle2 className="w-4 h-4 text-brand-green-dark" />}
                      </div>
                      <p className="font-semibold text-sm mt-2 text-brand-forest dark:text-white">
                        {addr.receiver_name} • {addr.receiver_phone}
                      </p>
                      <p className="text-xs text-brand-text-secondary mt-0.5">
                        {addr.address_line}, {addr.city}, {addr.state} - {addr.postal_code}
                      </p>
                    </div>
                  );
                })}
              </div>
            )}

            {/* Serviceability Alert */}
            {serviceableInfo && (
              <div
                className={`p-3 rounded-2xl text-xs font-medium border flex items-center gap-2 ${
                  serviceableInfo.is_serviceable
                    ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                    : 'bg-red-50 text-red-800 border-red-200'
                }`}
              >
                {serviceableInfo.is_serviceable ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 flex-shrink-0" />
                ) : (
                  <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0" />
                )}
                <span>{serviceableInfo.message}</span>
              </div>
            )}

            {/* Inline New Address Form with Map Coordinate Preview */}
            {showAddressForm && (
              <form onSubmit={handleSaveNewAddress} className="pt-4 border-t border-brand-border space-y-4">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs font-semibold text-brand-text-secondary">Receiver Name</label>
                    <input
                      type="text"
                      required
                      value={newReceiverName}
                      onChange={(e) => setNewReceiverName(e.target.value)}
                      className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-brand-text-secondary">Mobile Number (+91)</label>
                    <input
                      type="text"
                      required
                      value={newReceiverPhone}
                      onChange={(e) => setNewReceiverPhone(e.target.value)}
                      className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                    />
                  </div>
                </div>

                <div>
                  <label className="text-xs font-semibold text-brand-text-secondary">Address Line (Flat / Building / Street)</label>
                  <input
                    type="text"
                    required
                    value={newAddressLine}
                    onChange={(e) => setNewAddressLine(e.target.value)}
                    className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                  />
                </div>

                <div className="grid grid-cols-3 gap-3">
                  <div>
                    <label className="text-xs font-semibold text-brand-text-secondary">City</label>
                    <input
                      type="text"
                      required
                      value={newCity}
                      onChange={(e) => setNewCity(e.target.value)}
                      className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-brand-text-secondary">State</label>
                    <input
                      type="text"
                      required
                      value={newState}
                      onChange={(e) => setNewState(e.target.value)}
                      className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                    />
                  </div>
                  <div>
                    <label className="text-xs font-semibold text-brand-text-secondary">PIN Code (6 digits)</label>
                    <input
                      type="text"
                      required
                      maxLength={6}
                      value={newPostalCode}
                      onChange={(e) => setNewPostalCode(e.target.value)}
                      className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                    />
                  </div>
                </div>

                {/* Free Leaflet Pin Placement Map */}
                <div>
                  <label className="text-xs font-semibold text-brand-text-secondary block mb-1">
                    Pin Location on OpenStreetMap:
                  </label>
                  <LeafletMap
                    center={[newLatitude, newLongitude]}
                    zoom={14}
                    markers={[{ position: [newLatitude, newLongitude], title: 'Drop-off Pin', iconType: 'customer' }]}
                    className="h-44 w-full rounded-2xl"
                  />
                </div>

                <button
                  type="submit"
                  className="py-2.5 px-6 rounded-2xl bg-brand-forest text-brand-mint text-xs font-bold hover:bg-brand-forest/90"
                >
                  Save Address & Use
                </button>
              </form>
            )}
          </div>

          {/* 2. Payment Method Selector */}
          <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border space-y-4 shadow-soft">
            <div className="flex items-center gap-2">
              <CreditCard className="w-5 h-5 text-brand-green-dark" />
              <h3 className="font-heading font-bold text-base text-brand-forest dark:text-white">
                2. Select Payment Method
              </h3>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <label
                onClick={() => setPaymentMethod('MOCK_ONLINE')}
                className={`p-4 rounded-2xl border cursor-pointer flex items-start gap-3 transition-all ${
                  paymentMethod === 'MOCK_ONLINE'
                    ? 'border-brand-green bg-brand-mint/40 dark:bg-brand-forest/20 shadow-sm'
                    : 'border-brand-border hover:bg-brand-bg'
                }`}
              >
                <input
                  type="radio"
                  name="payment"
                  checked={paymentMethod === 'MOCK_ONLINE'}
                  onChange={() => setPaymentMethod('MOCK_ONLINE')}
                  className="mt-0.5 text-brand-green focus:ring-brand-green"
                />
                <div>
                  <span className="font-bold text-sm text-brand-forest dark:text-white block">
                    Simulated Online Gateway
                  </span>
                  <span className="text-[11px] text-brand-text-secondary block mt-0.5">
                    Cards, UPI, NetBanking simulation (Zero cost)
                  </span>
                </div>
              </label>

              <label
                onClick={() => setPaymentMethod('COD')}
                className={`p-4 rounded-2xl border cursor-pointer flex items-start gap-3 transition-all ${
                  paymentMethod === 'COD'
                    ? 'border-brand-green bg-brand-mint/40 dark:bg-brand-forest/20 shadow-sm'
                    : 'border-brand-border hover:bg-brand-bg'
                }`}
              >
                <input
                  type="radio"
                  name="payment"
                  checked={paymentMethod === 'COD'}
                  onChange={() => setPaymentMethod('COD')}
                  className="mt-0.5 text-brand-green focus:ring-brand-green"
                />
                <div>
                  <span className="font-bold text-sm text-brand-forest dark:text-white block">
                    Cash on Delivery (COD)
                  </span>
                  <span className="text-[11px] text-brand-text-secondary block mt-0.5">
                    Pay in cash upon doorstep OTP delivery
                  </span>
                </div>
              </label>
            </div>
          </div>

          {/* 3. Cooking Instructions */}
          <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border shadow-soft">
            <label className="text-xs font-bold uppercase tracking-wider text-brand-text-secondary block mb-1">
              Cooking / Delivery Instructions (Optional)
            </label>
            <input
              type="text"
              placeholder="e.g. Please leave at front desk, extra spicy, ringing bell once..."
              value={specialInstructions}
              onChange={(e) => setSpecialInstructions(e.target.value)}
              className="w-full p-3 rounded-2xl bg-brand-bg dark:bg-dark-surface border border-brand-border text-xs focus:outline-none"
            />
          </div>

        </div>

        {/* Right Column: Order Summary & Place Button */}
        <div className="lg:col-span-5 rounded-3xl bg-white dark:bg-dark-card border border-brand-border p-6 space-y-6 shadow-card">
          <h3 className="font-heading font-extrabold text-lg text-brand-forest dark:text-white">
            Order Review ({cart.items.length} items)
          </h3>

          <div className="space-y-3 max-h-56 overflow-y-auto pr-1">
            {cart.items.map((i) => (
              <div key={i.id} className="flex justify-between text-xs">
                <span className="text-brand-text-primary dark:text-dark-text-primary">
                  {i.quantity}× {i.food_item_details?.name}
                </span>
                <span className="font-bold text-brand-forest dark:text-brand-green">
                  ₹{i.line_total}
                </span>
              </div>
            ))}
          </div>

          <div className="pt-4 border-t border-brand-border space-y-2 text-xs text-brand-text-secondary">
            <div className="flex justify-between">
              <span>Subtotal</span>
              <span className="font-semibold text-brand-forest dark:text-white">₹{cart.pricing.subtotal}</span>
            </div>
            <div className="flex justify-between">
              <span>GST (5%)</span>
              <span className="font-semibold text-brand-forest dark:text-white">₹{cart.pricing.tax_amount}</span>
            </div>
            <div className="flex justify-between">
              <span>Delivery Fee</span>
              <span className="font-semibold text-brand-forest dark:text-white">₹{cart.pricing.delivery_fee}</span>
            </div>
            <div className="flex justify-between">
              <span>Platform Fee</span>
              <span className="font-semibold text-brand-forest dark:text-white">₹{cart.pricing.platform_fee}</span>
            </div>
            {cart.pricing.discount_amount > 0 && (
              <div className="flex justify-between text-emerald-600 font-bold">
                <span>Discount</span>
                <span>-₹{cart.pricing.discount_amount}</span>
              </div>
            )}
            <div className="pt-3 border-t border-brand-border flex justify-between text-lg font-heading font-black text-brand-forest dark:text-brand-green">
              <span>Total Payable</span>
              <span>₹{cart.pricing.total_amount}</span>
            </div>
          </div>

          <button
            onClick={handlePlaceOrder}
            disabled={placingOrder}
            className="w-full py-4 px-6 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-extrabold text-sm uppercase tracking-wider shadow-soft flex items-center justify-center gap-2 transition-all transform active:scale-95"
          >
            {placingOrder ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Creating Order...</span>
              </>
            ) : (
              <span>Confirm & Place Order (₹{cart.pricing.total_amount})</span>
            )}
          </button>
        </div>

      </div>

      {/* Branded Payment Simulation Modal */}
      {createdOrderDetails && (
        <PaymentSimulationModal
          isOpen={simulationModalOpen}
          orderId={createdOrderDetails.id}
          orderNumber={createdOrderDetails.orderNumber}
          amount={createdOrderDetails.amount}
          transactionReference={createdOrderDetails.txRef}
          onSuccess={() => {
            setSimulationModalOpen(false);
            navigate(`/orders/${createdOrderDetails.id}/tracking`);
          }}
          onFailure={() => {
            setSimulationModalOpen(false);
            setErrorMsg('Payment simulation failed. You can re-attempt or switch payment modes in your order.');
            navigate(`/account/orders`);
          }}
          onClose={() => setSimulationModalOpen(false)}
        />
      )}
    </div>
  );
};
