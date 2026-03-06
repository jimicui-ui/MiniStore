import React from 'react';
import PrepQueue from './PrepQueue';
import { useAuth } from '../context/AuthContext';

const MyOrders = () => {
  const { user } = useAuth();
  
  // MyOrders is essentially PrepQueue filtered to current user
  // We can reuse PrepQueue component with a prop or filter
  return <PrepQueue filterAssignedToMe={true} />;
};

export default MyOrders;
