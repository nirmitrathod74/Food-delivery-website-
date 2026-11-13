import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { Cart, FoodItem } from '../../types';

interface CartConflictDetails {
  existingRestaurant: { id: string; name: string };
  newRestaurant: { id: string; name: string };
  pendingItem: { food_item_id: string; quantity: number };
}

interface CartState {
  cart: Cart | null;
  loading: boolean;
  conflictModalOpen: boolean;
  conflictDetails: CartConflictDetails | null;
  selectedAddressPincode: string;
}

const initialState: CartState = {
  cart: null,
  loading: false,
  conflictModalOpen: false,
  conflictDetails: null,
  selectedAddressPincode: '380001',
};

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    setCart: (state, action: PayloadAction<Cart | null>) => {
      state.cart = action.payload;
    },
    setCartLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
    showConflictModal: (state, action: PayloadAction<CartConflictDetails>) => {
      state.conflictModalOpen = true;
      state.conflictDetails = action.payload;
    },
    closeConflictModal: (state) => {
      state.conflictModalOpen = false;
      state.conflictDetails = null;
    },
    setPincode: (state, action: PayloadAction<string>) => {
      state.selectedAddressPincode = action.payload;
    },
    clearCartState: (state) => {
      state.cart = null;
    },
  },
});

export const {
  setCart,
  setCartLoading,
  showConflictModal,
  closeConflictModal,
  setPincode,
  clearCartState,
} = cartSlice.actions;

export default cartSlice.reducer;
