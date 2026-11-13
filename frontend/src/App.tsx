import React, { useEffect } from 'react';
import { BrowserRouter } from 'react-router-dom';
import { Provider, useSelector } from 'react-redux';
import { store, RootState } from './app/store';
import { AppRoutes } from './app/routes';

const ThemeApplier: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const theme = useSelector((state: RootState) => state.auth.theme);

  useEffect(() => {
    if (theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [theme]);

  return <>{children}</>;
};

export const App: React.FC = () => {
  return (
    <Provider store={store}>
      <ThemeApplier>
        <BrowserRouter>
          <AppRoutes />
        </BrowserRouter>
      </ThemeApplier>
    </Provider>
  );
};

export default App;
