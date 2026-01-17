import React from 'react'
import { BrowserRouter, useLocation } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { LanguageProvider } from './context/LanguageContext'
import { ToastProvider } from './context/ToastContext'
import ErrorBoundary from './components/common/ErrorBoundary'
import AppRoutes from './routes/AppRoutes'
import Layout from './components/layout/Layout'
import './styles/toast.css'

const AppContent = () => {
  const location = useLocation()
  // Only exclude Layout for login page, all other pages should have Layout
  const isLoginPage = location.pathname === '/login' || location.pathname.startsWith('/login?')

  if (isLoginPage) {
    return <AppRoutes />
  }

  // All other routes (including dashboard, products, etc.) should have Layout
  return (
    <Layout>
      <AppRoutes />
    </Layout>
  )
}

function App() {
  return (
    <ErrorBoundary>
      <BrowserRouter>
        <AuthProvider>
          <LanguageProvider>
            <ToastProvider>
              <AppContent />
            </ToastProvider>
          </LanguageProvider>
        </AuthProvider>
      </BrowserRouter>
    </ErrorBoundary>
  )
}

export default App
