import React from 'react';
import { BrowserRouter, useLocation } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { LanguageProvider } from './context/LanguageContext';
import { ToastProvider } from './context/ToastContext';
import { UiLabelsProvider } from './context/UiLabelsContext';
import ErrorBoundary from './components/common/ErrorBoundary';
import Layout from './components/layout/Layout';
import AppRoutes from './routes/AppRoutes';
import './styles/toast.css';

const AppContent = () => {
  const loc = useLocation();
  const isLogin = loc.pathname === '/login' || loc.pathname.startsWith('/login?');
  if (isLogin) return <AppRoutes />;
  return (
    <Layout>
      <AppRoutes />
    </Layout>
  );
};

function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <AuthProvider>
          <LanguageProvider>
            <UiLabelsProvider>
              <ToastProvider>
                <AppContent />
              </ToastProvider>
            </UiLabelsProvider>
          </LanguageProvider>
        </AuthProvider>
      </BrowserRouter>
    </ErrorBoundary>
  );
}

export default App;
