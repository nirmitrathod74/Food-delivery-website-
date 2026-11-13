export type Role = 'CUSTOMER' | 'RESTAURANT_OWNER' | 'DELIVERY_PARTNER' | 'ADMIN';

export interface User {
  id: string;
  email: string;
  phone?: string;
  first_name: string;
  last_name: string;
  roles: Role[];
  is_email_verified: boolean;
  created_at: string;
}

export interface Address {
  id: string;
  label: 'Home' | 'Work' | 'Other';
  receiver_name: string;
  receiver_phone: string;
  address_line: string;
  landmark?: string;
  city: string;
  state: string;
  postal_code: string;
  latitude?: number;
  longitude?: number;
  is_default: boolean;
}

export interface ServiceabilityInfo {
  is_serviceable: boolean;
  pincode: string;
  city?: string;
  state?: string;
  delivery_fee?: number;
  minimum_order_amount?: number;
  estimated_delivery_time?: number;
  message?: string;
}

export interface Cuisine {
  id: string;
  name: string;
  slug: string;
  image?: string;
}

export interface Restaurant {
  id: string;
  name: string;
  slug: string;
  description: string;
  logo?: string;
  cover_image?: string;
  phone: string;
  email: string;
  address: string;
  city: string;
  postal_code: string;
  latitude: number;
  longitude: number;
  estimated_delivery_time: number;
  minimum_order_amount: number;
  delivery_fee: number;
  approval_status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'SUSPENDED';
  is_open: boolean;
  is_accepting_orders: boolean;
  rating: number;
  total_reviews: number;
  cuisines: string[];
}

export interface FoodItem {
  id: string;
  restaurant: string;
  restaurant_name?: string;
  restaurant_slug?: string;
  category: string;
  category_name?: string;
  name: string;
  slug: string;
  description: string;
  image?: string;
  price: number;
  is_vegetarian: boolean;
  is_vegan: boolean;
  is_available: boolean;
  preparation_time: number;
  delivery_fee?: number;
  estimated_delivery_time?: number;
}

export interface MenuCategory {
  id: string;
  name: string;
  description?: string;
  display_order: number;
  items?: FoodItem[];
}

export interface CartItem {
  id: string;
  food_item_id: string;
  food_item_details: FoodItem;
  quantity: number;
  special_instructions?: string;
  line_total: number;
}

export interface CartPricing {
  subtotal: number;
  tax_amount: number;
  platform_fee: number;
  delivery_fee: number;
  discount_amount: number;
  total_amount: number;
  item_count: number;
  is_serviceable?: boolean;
}

export interface Cart {
  id: string;
  restaurant_id?: string;
  restaurant_name?: string;
  restaurant_slug?: string;
  items: CartItem[];
  pricing: CartPricing;
}

export type OrderStatus =
  | 'PENDING_PAYMENT'
  | 'PLACED'
  | 'ACCEPTED'
  | 'PREPARING'
  | 'READY_FOR_PICKUP'
  | 'PICKED_UP'
  | 'OUT_FOR_DELIVERY'
  | 'DELIVERED'
  | 'REJECTED'
  | 'CANCELLED';

export interface OrderItem {
  id: string;
  item_name: string;
  item_image?: string;
  quantity: number;
  unit_price: number;
  line_total: number;
  special_instructions?: string;
}

export interface Order {
  id: string;
  order_number: string;
  customer_name: string;
  customer_phone?: string;
  restaurant: Restaurant;
  delivery_address?: Address;
  address_snapshot: {
    receiver_name: string;
    receiver_phone: string;
    address_line: string;
    landmark?: string;
    city: string;
    state: string;
    postal_code: string;
    latitude?: number;
    longitude?: number;
  };
  status: OrderStatus;
  subtotal: number;
  tax_amount: number;
  delivery_fee: number;
  platform_fee: number;
  discount_amount: number;
  total_amount: number;
  payment_method: 'COD' | 'MOCK_ONLINE';
  payment_status: 'PENDING' | 'PAID' | 'FAILED' | 'REFUNDED';
  special_instructions?: string;
  cancellation_reason?: string;
  items: OrderItem[];
  delivery_partner_details?: {
    id: string;
    name: string;
    phone: string;
    vehicle_type: string;
    vehicle_number: string;
    rating: number;
    assignment_status: string;
  };
  placed_at: string;
  updated_at: string;
}

export interface DeliveryPartnerProfile {
  id: string;
  name: string;
  email: string;
  phone?: string;
  vehicle_type: 'BICYCLE' | 'SCOOTER' | 'MOTORCYCLE';
  vehicle_number: string;
  verification_status: 'PENDING' | 'VERIFIED' | 'REJECTED';
  is_available: boolean;
  current_latitude?: number;
  current_longitude?: number;
  last_location_update?: string;
  total_deliveries: number;
  rating: number;
}

export interface DeliveryAssignment {
  id: string;
  order: string;
  order_details: Order;
  status: 'OFFERED' | 'ACCEPTED' | 'REJECTED' | 'PICKED_UP' | 'DELIVERED' | 'CANCELLED';
  offered_at: string;
  accepted_at?: string;
  picked_up_at?: string;
  delivered_at?: string;
}

export interface Coupon {
  id: string;
  code: string;
  discount_type: 'PERCENTAGE' | 'FIXED';
  discount_value: number;
  max_discount: number;
  minimum_order_amount: number;
  description: string;
}

export interface CookiePreferences {
  necessary: boolean;
  functional: boolean;
  analytics: boolean;
  marketing: boolean;
  decided: boolean;
}
