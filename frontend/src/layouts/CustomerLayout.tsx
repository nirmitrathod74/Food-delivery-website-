import React, { useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { Navbar } from '../components/common/Navbar';
import { Footer } from '../components/common/Footer';
import { CartConflictModal } from '../components/modals/CartConflictModal';
import { CookieBanner } from '../components/common/CookieBanner';
import { RootState } from '../app/store';
import { setCart } from '../features/cart/cartSlice';
import axiosClient from '../api/axiosClient';

export const CustomerLayout: React.FC = () => {
  const dispatch = useDispatch();
  const { isAuthenticated } = useSelector((state: RootState) => state.auth);

  useEffect(() => {
    // Fetch user cart on initial layout mount if logged in
    if (isAuthenticated) {
      axiosClient
        .get('/cart/')
        .then((res) => {
          if (res.data) {
            dispatch(setCart(res.data));
          }
        })
        .catch(() => {});
    }
  }, [isAuthenticated, dispatch]);

  return (
    <div className="min-h-screen flex flex-col bg-brand-bg dark:bg-dark-bg text-brand-text-primary dark:text-dark-text-primary">
      <Navbar />
      <main className="flex-1">
        <Outlet />
      </main>
      <Footer />
      <CartConflictModal />
      <CookieBanner />
    </div>
  );
};
