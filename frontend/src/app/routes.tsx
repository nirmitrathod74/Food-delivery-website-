import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';

// Layouts
import { CustomerLayout } from '../layouts/CustomerLayout';
import { RestaurantLayout } from '../layouts/RestaurantLayout';
import { DeliveryLayout } from '../layouts/DeliveryLayout';
import { AdminLayout } from '../layouts/AdminLayout';

// Customer Pages
import { HomePage } from '../pages/customer/HomePage';
import { RestaurantsPage } from '../pages/customer/RestaurantsPage';
import { RestaurantDetailPage } from '../pages/customer/RestaurantDetailPage';
import { ProductsPage } from '../pages/customer/ProductsPage';
import { CartPage } from '../pages/customer/CartPage';
import { CheckoutPage } from '../pages/customer/CheckoutPage';
import { OrderTrackingPage } from '../pages/customer/OrderTrackingPage';
import { OrderHistoryPage } from '../pages/customer/OrderHistoryPage';
import { AccountPage } from '../pages/customer/AccountPage';
import { SearchPage } from '../pages/customer/SearchPage';

// Auth Pages
import { LoginPage } from '../pages/auth/LoginPage';
import { RegisterPage } from '../pages/auth/RegisterPage';
import { RestaurantOnboardingPage } from '../pages/auth/RestaurantOnboardingPage';
import { DeliveryOnboardingPage } from '../pages/auth/DeliveryOnboardingPage';

// Restaurant Pages
import { RestaurantOrdersPage } from '../pages/restaurant/RestaurantOrdersPage';
import { RestaurantMenuPage } from '../pages/restaurant/RestaurantMenuPage';
import { RestaurantAnalyticsPage } from '../pages/restaurant/RestaurantAnalyticsPage';

// Delivery Pages
import { DeliveryActiveTripPage } from '../pages/delivery/DeliveryActiveTripPage';
import { DeliveryAssignmentsPage } from '../pages/delivery/DeliveryAssignmentsPage';
import { DeliveryEarningsPage } from '../pages/delivery/DeliveryEarningsPage';

// Admin Pages
import { AdminDashboardPage } from '../pages/admin/AdminDashboardPage';
import { AdminRestaurantsPage } from '../pages/admin/AdminRestaurantsPage';
import { AdminDriversPage } from '../pages/admin/AdminDriversPage';
import { AdminOrdersPage } from '../pages/admin/AdminOrdersPage';
import { AdminRefundsPage } from '../pages/admin/AdminRefundsPage';
import { AdminPincodesPage } from '../pages/admin/AdminPincodesPage';
import { AdminAuditLogsPage } from '../pages/admin/AdminAuditLogsPage';

// Legal Pages
import { PrivacyPolicyPage } from '../pages/legal/PrivacyPolicyPage';
import { TermsConditionsPage } from '../pages/legal/TermsConditionsPage';
import { RefundPolicyPage } from '../pages/legal/RefundPolicyPage';
import { CookiePolicyPage } from '../pages/legal/CookiePolicyPage';
import { ContactPage } from '../pages/legal/ContactPage';
import { NotFoundPage } from '../pages/NotFoundPage';

export const AppRoutes: React.FC = () => {
  return (
    <Routes>
      {/* 1. Customer Storefront Routes */}
      <Route element={<CustomerLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/restaurants" element={<RestaurantsPage />} />
        <Route path="/restaurants/:slug" element={<RestaurantDetailPage />} />
        <Route path="/products" element={<ProductsPage />} />
        <Route path="/cart" element={<CartPage />} />
        <Route path="/checkout" element={<CheckoutPage />} />
        <Route path="/orders/:id/tracking" element={<OrderTrackingPage />} />
        <Route path="/account" element={<AccountPage />} />
        <Route path="/account/orders" element={<OrderHistoryPage />} />
        <Route path="/search" element={<SearchPage />} />
        
        {/* Onboarding & Public Gateway */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/restaurant/onboarding" element={<RestaurantOnboardingPage />} />
        <Route path="/delivery/onboarding" element={<DeliveryOnboardingPage />} />
        
        {/* Legal & Policy Routes */}
        <Route path="/privacy-policy" element={<PrivacyPolicyPage />} />
        <Route path="/terms-and-conditions" element={<TermsConditionsPage />} />
        <Route path="/refund-policy" element={<RefundPolicyPage />} />
        <Route path="/cookie-policy" element={<CookiePolicyPage />} />
        <Route path="/contact" element={<ContactPage />} />

        {/* 404 Catch All */}
        <Route path="*" element={<NotFoundPage />} />
      </Route>

      {/* 2. Restaurant Owner Portal */}
      <Route path="/restaurant" element={<RestaurantLayout />}>
        <Route index element={<Navigate to="/restaurant/orders" replace />} />
        <Route path="orders" element={<RestaurantOrdersPage />} />
        <Route path="menu" element={<RestaurantMenuPage />} />
        <Route path="analytics" element={<RestaurantAnalyticsPage />} />
      </Route>

      {/* 3. Delivery Partner Portal */}
      <Route path="/delivery" element={<DeliveryLayout />}>
        <Route index element={<DeliveryActiveTripPage />} />
        <Route path="assignments" element={<DeliveryAssignmentsPage />} />
        <Route path="earnings" element={<DeliveryEarningsPage />} />
      </Route>

      {/* 4. Super Admin Portal */}
      <Route path="/admin" element={<AdminLayout />}>
        <Route index element={<AdminDashboardPage />} />
        <Route path="restaurants" element={<AdminRestaurantsPage />} />
        <Route path="delivery-partners" element={<AdminDriversPage />} />
        <Route path="orders" element={<AdminOrdersPage />} />
        <Route path="refunds" element={<AdminRefundsPage />} />
        <Route path="pincodes" element={<AdminPincodesPage />} />
        <Route path="audit-logs" element={<AdminAuditLogsPage />} />
      </Route>
    </Routes>
  );
};
