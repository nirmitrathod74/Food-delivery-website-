import React, { Suspense, lazy } from 'react';
import { Routes, Route } from 'react-router-dom';
import { LoadingSpinner } from '../components/common/UIStates';

// Layouts
import CustomerLayout from '../layouts/CustomerLayout';
import AuthLayout from '../layouts/AuthLayout';
const RestaurantLayout = lazy(() => import('../layouts/RestaurantLayout'));
const DeliveryLayout = lazy(() => import('../layouts/DeliveryLayout'));
const AdminLayout = lazy(() => import('../layouts/AdminLayout'));

// Critical Customer Pages (Loaded eagerly for rapid FCP/LCP)
import HomePage from '../pages/customer/HomePage';
import RestaurantsPage from '../pages/customer/RestaurantsPage';
import RestaurantDetailPage from '../pages/customer/RestaurantDetailPage';

// Secondary Customer Pages (Lazy loaded with Suspense)
const ProductsPage = lazy(() => import('../pages/customer/ProductsPage'));
const CartPage = lazy(() => import('../pages/customer/CartPage'));
const CheckoutPage = lazy(() => import('../pages/customer/CheckoutPage'));
const OrderTrackingPage = lazy(() => import('../pages/customer/OrderTrackingPage'));
const OrderHistoryPage = lazy(() => import('../pages/customer/OrderHistoryPage'));
const AccountPage = lazy(() => import('../pages/customer/AccountPage'));
const SearchPage = lazy(() => import('../pages/customer/SearchPage'));

// Auth & Onboarding Pages
const LoginPage = lazy(() => import('../pages/auth/LoginPage'));
const RegisterPage = lazy(() => import('../pages/auth/RegisterPage'));
const ForgotPasswordPage = lazy(() => import('../pages/auth/ForgotPasswordPage'));
const ResetPasswordPage = lazy(() => import('../pages/auth/ResetPasswordPage'));
const RestaurantOnboardingPage = lazy(() => import('../pages/auth/RestaurantOnboardingPage'));
const DeliveryOnboardingPage = lazy(() => import('../pages/auth/DeliveryOnboardingPage'));

// Restaurant Owner Pages
const RestaurantOverviewPage = lazy(() => import('../pages/restaurant/RestaurantOverviewPage'));
const RestaurantOrdersPage = lazy(() => import('../pages/restaurant/RestaurantOrdersPage'));
const RestaurantMenuPage = lazy(() => import('../pages/restaurant/RestaurantMenuPage'));
const RestaurantCategoriesPage = lazy(() => import('../pages/restaurant/RestaurantCategoriesPage'));
const RestaurantAvailabilityPage = lazy(() => import('../pages/restaurant/RestaurantAvailabilityPage'));
const RestaurantSettlementsPage = lazy(() => import('../pages/restaurant/RestaurantSettlementsPage'));
const RestaurantReviewsPage = lazy(() => import('../pages/restaurant/RestaurantReviewsPage'));
const RestaurantProfilePage = lazy(() => import('../pages/restaurant/RestaurantProfilePage'));
const RestaurantAnalyticsPage = lazy(() => import('../pages/restaurant/RestaurantAnalyticsPage'));

// Delivery Pages
const DeliveryActiveTripPage = lazy(() => import('../pages/delivery/DeliveryActiveTripPage'));
const DeliveryAssignmentsPage = lazy(() => import('../pages/delivery/DeliveryAssignmentsPage'));
const DeliveryEarningsPage = lazy(() => import('../pages/delivery/DeliveryEarningsPage'));

// Admin Pages
const AdminDashboardPage = lazy(() => import('../pages/admin/AdminDashboardPage'));
const AdminRestaurantsPage = lazy(() => import('../pages/admin/AdminRestaurantsPage'));
const AdminDriversPage = lazy(() => import('../pages/admin/AdminDriversPage'));
const AdminOrdersPage = lazy(() => import('../pages/admin/AdminOrdersPage'));
const AdminCustomersPage = lazy(() => import('../pages/admin/AdminCustomersPage'));
const AdminSupportPage = lazy(() => import('../pages/admin/AdminSupportPage'));
const AdminPaymentsPage = lazy(() => import('../pages/admin/AdminPaymentsPage'));
const AdminRefundsPage = lazy(() => import('../pages/admin/AdminRefundsPage'));
const AdminSettlementsPage = lazy(() => import('../pages/admin/AdminSettlementsPage'));
const AdminReportsPage = lazy(() => import('../pages/admin/AdminReportsPage'));
const AdminPincodesPage = lazy(() => import('../pages/admin/AdminPincodesPage'));
const AdminPromotionsPage = lazy(() => import('../pages/admin/AdminPromotionsPage'));
const AdminNotificationsPage = lazy(() => import('../pages/admin/AdminNotificationsPage'));
const AdminSettingsPage = lazy(() => import('../pages/admin/AdminSettingsPage'));
const AdminUsersPermissionsPage = lazy(() => import('../pages/admin/AdminUsersPermissionsPage'));
const AdminAuditLogsPage = lazy(() => import('../pages/admin/AdminAuditLogsPage'));
const AdminSystemHealthPage = lazy(() => import('../pages/admin/AdminSystemHealthPage'));

// Legal Pages
const PrivacyPolicyPage = lazy(() => import('../pages/legal/PrivacyPolicyPage'));
const TermsConditionsPage = lazy(() => import('../pages/legal/TermsConditionsPage'));
const RefundPolicyPage = lazy(() => import('../pages/legal/RefundPolicyPage'));
const CookiePolicyPage = lazy(() => import('../pages/legal/CookiePolicyPage'));
const ContactPage = lazy(() => import('../pages/legal/ContactPage'));
const NotFoundPage = lazy(() => import('../pages/NotFoundPage'));

// Route Guard
import ProtectedRoute from '../components/common/ProtectedRoute';

export default function AppRoutes() {
  return (
    <Suspense fallback={<LoadingSpinner center message="Loading page..." />}>
      <Routes>
        {/* 1. Dedicated Authentication Routes */}
        <Route element={<AuthLayout />}>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
          <Route path="/reset-password" element={<ResetPasswordPage />} />
        </Route>

        {/* 2. Customer Storefront Routes */}
        <Route element={<CustomerLayout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/restaurants" element={<RestaurantsPage />} />
          <Route path="/restaurants/:slug" element={<RestaurantDetailPage />} />
          <Route path="/restaurants/:slug/items/:id" element={<RestaurantDetailPage />} />
          <Route path="/products" element={<ProductsPage />} />
          <Route path="/cart" element={<CartPage />} />
          <Route path="/checkout" element={<CheckoutPage />} />
          <Route path="/orders/:id" element={<OrderTrackingPage />} />
          <Route path="/orders/:id/tracking" element={<OrderTrackingPage />} />
          <Route path="/account" element={<AccountPage />} />
          <Route path="/account/orders" element={<OrderHistoryPage />} />
          <Route path="/search" element={<SearchPage />} />

          {/* Onboarding */}
          <Route path="/onboarding/restaurant" element={<RestaurantOnboardingPage />} />
          <Route path="/onboarding/delivery" element={<DeliveryOnboardingPage />} />
          <Route path="/restaurant/onboarding" element={<RestaurantOnboardingPage />} />
          <Route path="/delivery/onboarding" element={<DeliveryOnboardingPage />} />

          {/* Legal & Compliance */}
          <Route path="/legal/privacy" element={<PrivacyPolicyPage />} />
          <Route path="/legal/terms" element={<TermsConditionsPage />} />
          <Route path="/legal/refund-policy" element={<RefundPolicyPage />} />
          <Route path="/legal/cookies" element={<CookiePolicyPage />} />
          <Route path="/legal/contact" element={<ContactPage />} />
          <Route path="/privacy-policy" element={<PrivacyPolicyPage />} />
          <Route path="/privacy" element={<PrivacyPolicyPage />} />
          <Route path="/terms-and-conditions" element={<TermsConditionsPage />} />
          <Route path="/terms" element={<TermsConditionsPage />} />
          <Route path="/refund-policy" element={<RefundPolicyPage />} />
          <Route path="/cookie-policy" element={<CookiePolicyPage />} />
          <Route path="/cookies" element={<CookiePolicyPage />} />
          <Route path="/contact" element={<ContactPage />} />

          {/* 404 Catch All */}
          <Route path="*" element={<NotFoundPage />} />
        </Route>

        {/* 2. Restaurant Owner Portal (Protected) */}
        <Route
          path="/restaurant"
          element={
            <ProtectedRoute allowedRoles={['RESTAURANT_OWNER', 'ADMIN']}>
              <RestaurantLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<RestaurantOverviewPage />} />
          <Route path="overview" element={<RestaurantOverviewPage />} />
          <Route path="orders" element={<RestaurantOrdersPage />} />
          <Route path="menu" element={<RestaurantMenuPage />} />
          <Route path="categories" element={<RestaurantCategoriesPage />} />
          <Route path="availability" element={<RestaurantAvailabilityPage />} />
          <Route path="earnings" element={<RestaurantSettlementsPage />} />
          <Route path="settlements" element={<RestaurantSettlementsPage />} />
          <Route path="reviews" element={<RestaurantReviewsPage />} />
          <Route path="profile" element={<RestaurantProfilePage />} />
          <Route path="analytics" element={<RestaurantAnalyticsPage />} />
        </Route>

        {/* 3. Delivery Fleet Portal (Protected) */}
        <Route
          path="/delivery"
          element={
            <ProtectedRoute allowedRoles={['DELIVERY_PARTNER', 'ADMIN']}>
              <DeliveryLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<DeliveryActiveTripPage />} />
          <Route path="trip" element={<DeliveryActiveTripPage />} />
          <Route path="assignments" element={<DeliveryAssignmentsPage />} />
          <Route path="earnings" element={<DeliveryEarningsPage />} />
        </Route>

        {/* 4. Super Admin Portal (Protected) */}
        <Route
          path="/admin"
          element={
            <ProtectedRoute allowedRoles={['ADMIN']}>
              <AdminLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<AdminDashboardPage />} />
          <Route path="restaurants" element={<AdminRestaurantsPage />} />
          <Route path="drivers" element={<AdminDriversPage />} />
          <Route path="orders" element={<AdminOrdersPage />} />
          <Route path="customers" element={<AdminCustomersPage />} />
          <Route path="support" element={<AdminSupportPage />} />
          <Route path="payments" element={<AdminPaymentsPage />} />
          <Route path="refunds" element={<AdminRefundsPage />} />
          <Route path="settlements" element={<AdminSettlementsPage />} />
          <Route path="reports" element={<AdminReportsPage />} />
          <Route path="pincodes" element={<AdminPincodesPage />} />
          <Route path="promotions" element={<AdminPromotionsPage />} />
          <Route path="notifications" element={<AdminNotificationsPage />} />
          <Route path="settings" element={<AdminSettingsPage />} />
          <Route path="users" element={<AdminUsersPermissionsPage />} />
          <Route path="audit-logs" element={<AdminAuditLogsPage />} />
          <Route path="system-health" element={<AdminSystemHealthPage />} />
        </Route>
      </Routes>
    </Suspense>
  );
}
