import React from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Login from '../pages/Login';
import Dashboard from '../pages/Dashboard';
import ProtectedRoute from './ProtectedRoute';

// Import page components
import ProductsList from '../pages/Products/ProductsList';
import ProductForm from '../pages/Products/ProductForm';
import CategoriesList from '../pages/Categories/CategoriesList';
import CategoryForm from '../pages/Categories/CategoryForm';
import OrdersList from '../pages/Orders/OrdersList';
import OrderDetails from '../pages/Orders/OrderDetails';
import StoreSettings from '../pages/Settings/StoreSettings';
import StoreHours from '../pages/Settings/StoreHours';
import StoreBranding from '../pages/Settings/StoreBranding';
import UsersList from '../pages/Users/UsersList';
import UserForm from '../pages/Users/UserForm';
import DiscountsList from '../pages/Discounts/DiscountsList';
import DiscountForm from '../pages/Discounts/DiscountForm';
import TablesList from '../pages/Tables/TablesList';
import TableForm from '../pages/Tables/TableForm';
import BackOfHouseList from '../pages/BackOfHouse/BackOfHouseList';
import PaymentsList from '../pages/Payments/PaymentsList';
import Reports from '../pages/Reports/Reports';
import UILabelsList from '../pages/UILabels/UILabelsList';
import Status from '../pages/Status';

const AppRoutes = () => {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  return (
    <Routes>
      <Route
        path="/login"
        element={
          isLoading ? (
            <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
              Loading...
            </div>
          ) : isAuthenticated ? (
            <Navigate to="/dashboard" replace />
          ) : (
            <Login />
          )
        }
      />
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/products"
        element={
          <ProtectedRoute>
            <ProductsList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/products/new"
        element={
          <ProtectedRoute>
            <ProductForm />
          </ProtectedRoute>
        }
      />
      <Route
        path="/products/:id"
        element={
          <ProtectedRoute>
            <ProductForm />
          </ProtectedRoute>
        }
      />
      <Route
        path="/categories"
        element={
          <ProtectedRoute>
            <CategoriesList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/categories/new"
        element={
          <ProtectedRoute>
            <CategoryForm />
          </ProtectedRoute>
        }
      />
      <Route
        path="/categories/:id"
        element={
          <ProtectedRoute>
            <CategoryForm />
          </ProtectedRoute>
        }
      />
      <Route
        path="/orders"
        element={
          <ProtectedRoute>
            <OrdersList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/orders/:id"
        element={
          <ProtectedRoute>
            <OrderDetails />
          </ProtectedRoute>
        }
      />
      <Route
        path="/users"
        element={
          <ProtectedRoute>
            <UsersList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/users/new"
        element={
          <ProtectedRoute>
            <UserForm key={location.pathname} />
          </ProtectedRoute>
        }
      />
      <Route
        path="/users/:id"
        element={
          <ProtectedRoute>
            <UserForm key={location.pathname} />
          </ProtectedRoute>
        }
      />
      <Route
        path="/settings"
        element={
          <ProtectedRoute>
            <StoreSettings />
          </ProtectedRoute>
        }
      />
      <Route
        path="/settings/hours"
        element={
          <ProtectedRoute>
            <StoreHours />
          </ProtectedRoute>
        }
      />
      <Route
        path="/settings/branding"
        element={
          <ProtectedRoute>
            <StoreBranding />
          </ProtectedRoute>
        }
      />
      <Route
        path="/discounts"
        element={
          <ProtectedRoute>
            <DiscountsList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/discounts/new"
        element={
          <ProtectedRoute>
            <DiscountForm />
          </ProtectedRoute>
        }
      />
      <Route
        path="/discounts/:id"
        element={
          <ProtectedRoute>
            <DiscountForm />
          </ProtectedRoute>
        }
      />
      <Route
        path="/tables"
        element={
          <ProtectedRoute>
            <TablesList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/tables/new"
        element={
          <ProtectedRoute>
            <TableForm />
          </ProtectedRoute>
        }
      />
      <Route
        path="/tables/:id"
        element={
          <ProtectedRoute>
            <TableForm />
          </ProtectedRoute>
        }
      />
      <Route
        path="/backofhouse"
        element={
          <ProtectedRoute>
            <BackOfHouseList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/payments"
        element={
          <ProtectedRoute>
            <PaymentsList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/reports"
        element={
          <ProtectedRoute>
            <Reports />
          </ProtectedRoute>
        }
      />
      <Route
        path="/ui-labels"
        element={
          <ProtectedRoute>
            <UILabelsList />
          </ProtectedRoute>
        }
      />
      <Route
        path="/status"
        element={
          <ProtectedRoute>
            <Status />
          </ProtectedRoute>
        }
      />
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route
        path="*"
        element={
          <ProtectedRoute>
            <div style={{ padding: '2rem', textAlign: 'center' }}>
              <h1>404 - Page Not Found</h1>
              <p>The page you're looking for doesn't exist.</p>
            </div>
          </ProtectedRoute>
        }
      />
    </Routes>
  );
};

export default AppRoutes;
