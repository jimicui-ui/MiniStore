import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import ProtectedRoute from './ProtectedRoute';
import Login from '../pages/Login';
import Pos from '../pages/Pos';
import PendingOrders from '../pages/PendingOrders';
import Orders from '../pages/Orders';
import OrderDetail from '../pages/OrderDetail';
import Settings from '../pages/Settings';

const AppRoutes = () => (
  <Routes>
    <Route path="/login" element={<Login />} />
    <Route path="/pos" element={<ProtectedRoute><Pos /></ProtectedRoute>} />
    <Route path="/pending-orders" element={<ProtectedRoute><PendingOrders /></ProtectedRoute>} />
    <Route path="/orders" element={<ProtectedRoute><Orders /></ProtectedRoute>} />
    <Route path="/orders/:id" element={<ProtectedRoute><OrderDetail /></ProtectedRoute>} />
    <Route path="/settings" element={<ProtectedRoute><Settings /></ProtectedRoute>} />
    <Route path="/" element={<Navigate to="/pos" replace />} />
    <Route path="*" element={<Navigate to="/pos" replace />} />
  </Routes>
);

export default AppRoutes;
