import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { User, Role } from '../../types';

interface AuthState {
  user: User | null;
  tokens: {
    access: string | null;
    refresh: string | null;
  };
  activeRole: Role;
  isAuthenticated: boolean;
  theme: 'light' | 'dark' | 'system';
}

const savedUser = localStorage.getItem('bitemint_user');
const savedAccess = localStorage.getItem('bitemint_access_token');
const savedRefresh = localStorage.getItem('bitemint_refresh_token');
const savedTheme = (localStorage.getItem('bitemint_theme') as 'light' | 'dark' | 'system') || 'light';

const initialUser: User | null = savedUser ? JSON.parse(savedUser) : null;
const initialRole: Role = initialUser?.roles?.includes('ADMIN')
  ? 'ADMIN'
  : initialUser?.roles?.includes('RESTAURANT_OWNER')
  ? 'RESTAURANT_OWNER'
  : initialUser?.roles?.includes('DELIVERY_PARTNER')
  ? 'DELIVERY_PARTNER'
  : 'CUSTOMER';

const initialState: AuthState = {
  user: initialUser,
  tokens: {
    access: savedAccess,
    refresh: savedRefresh,
  },
  activeRole: initialRole,
  isAuthenticated: !!savedAccess,
  theme: savedTheme,
};

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setCredentials: (
      state,
      action: PayloadAction<{ user: User; tokens: { access: string; refresh: string } }>
    ) => {
      state.user = action.payload.user;
      state.tokens = action.payload.tokens;
      state.isAuthenticated = true;
      if (action.payload.user.roles.includes('ADMIN')) {
        state.activeRole = 'ADMIN';
      } else if (action.payload.user.roles.includes('RESTAURANT_OWNER')) {
        state.activeRole = 'RESTAURANT_OWNER';
      } else if (action.payload.user.roles.includes('DELIVERY_PARTNER')) {
        state.activeRole = 'DELIVERY_PARTNER';
      } else {
        state.activeRole = 'CUSTOMER';
      }

      localStorage.setItem('bitemint_user', JSON.stringify(action.payload.user));
      localStorage.setItem('bitemint_access_token', action.payload.tokens.access);
      localStorage.setItem('bitemint_refresh_token', action.payload.tokens.refresh);
    },
    setActiveRole: (state, action: PayloadAction<Role>) => {
      state.activeRole = action.payload;
    },
    setTheme: (state, action: PayloadAction<'light' | 'dark' | 'system'>) => {
      state.theme = action.payload;
      localStorage.setItem('bitemint_theme', action.payload);
      if (action.payload === 'dark') {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
    },
    logout: (state) => {
      state.user = null;
      state.tokens = { access: null, refresh: null };
      state.isAuthenticated = false;
      state.activeRole = 'CUSTOMER';
      localStorage.removeItem('bitemint_user');
      localStorage.removeItem('bitemint_access_token');
      localStorage.removeItem('bitemint_refresh_token');
    },
  },
});

export const { setCredentials, setActiveRole, setTheme, logout } = authSlice.actions;
export default authSlice.reducer;
