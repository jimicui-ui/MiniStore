import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { useLanguage } from '../context/LanguageContext';
import { orderService } from '../services/orders';
import { fulfillmentService } from '../services/fulfillment';
import { orderItemService } from '../services/orderItems';
import { formatTime } from '../utils/formatting';
import OrderCard from '../components/queue/OrderCard';
import './PrepQueue.css';

const ORDER_TYPE_LABEL = {
  'walk-in': 'Walk-in',
  'dine-in': 'Dine-in',
  'takeaway': 'Takeaway',
  'pickup': 'Pickup',
};

const PrepQueue = ({ filterAssignedToMe = false }) => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const { language } = useLanguage();
  const storeId = user?.store_id;

  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(null);
  const [filters, setFilters] = useState({
    status: ['New', 'Preparing'], // Default: show New and Preparing orders
    prepStation: 'all',
    assignedUser: filterAssignedToMe ? 'me' : 'all',
    orderType: 'all',
    dateFrom: '',
    dateTo: '',
    sortBy: 'time', // 'time', 'table'
  });
  const [prepStations, setPrepStations] = useState(['kitchen', 'bar']); // Will be populated from orders
  const [lastRefresh, setLastRefresh] = useState(new Date());

  const loadOrders = useCallback(async () => {
    if (!storeId) return;
    setLoading(true);
    try {
      // Build order params
      const orderParams = {
        store_id: storeId,
        status_in: filters.status.join(','), // e.g., "New,Preparing"
        include_items: true,
        limit: 100,
        language,
      };

      // Add date range if provided
      if (filters.dateFrom) orderParams.from_date = filters.dateFrom;
      if (filters.dateTo) orderParams.to_date = filters.dateTo;
      if (filters.orderType && filters.orderType !== 'all') orderParams.order_type = filters.orderType;

      // Fetch orders
      // apiClient interceptor returns res.data, so response is the parsed JSON body
      // Backend returns paginated: { data: [...], pagination: {...} }
      const response = await orderService.listPrepQueue(orderParams);
      
      // Handle response - same pattern as cashier portal (PendingOrders.jsx line 47)
      // apiClient interceptor returns res.data, so response is already { data: [...], pagination: {...} }
      // Backend returns: PaginatedResponse(data=[...], pagination={...})
      // After interceptor: response = { data: [...], pagination: {...} }
      let ordersList = [];
      if (response) {
        if (Array.isArray(response)) {
          // Direct array (shouldn't happen with paginated endpoint)
          ordersList = response;
        } else if (response.data && Array.isArray(response.data)) {
          // Paginated response: { data: [...], pagination: {...} }
          ordersList = response.data;
        } else if (Array.isArray(response)) {
          ordersList = response;
        }
      }
      
      // Filter out empty or invalid order objects
      ordersList = ordersList.filter(
        (order) =>
          order &&
          Object.keys(order).length > 0 &&
          (order.id || order.order_number) &&
          order.status != null &&
          order.store_id != null
      );

      // Fetch fulfillment tasks to get assigned user info
      const taskParams = { store_id: storeId };
      if (filterAssignedToMe || filters.assignedUser === 'me') {
        taskParams.assigned_to_user_id = user?.id;
      }
      
      let tasksMap = {};
      try {
        const tasksResponse = await fulfillmentService.getQueue(taskParams);
        const tasks = Array.isArray(tasksResponse?.data) ? tasksResponse.data : tasksResponse || [];
        tasks.forEach((task) => {
          tasksMap[task.order_id] = task;
        });
      } catch (_e) {
        // If fulfillment tasks fail, continue without assignment info
      }

      // Merge fulfillment task info (assigned user) with orders
      // Filter out empty objects first (backend serialization issue)
      ordersList = ordersList.filter((order) => order && (order.id || order.order_number));
      
      ordersList = ordersList.map((order) => {
        const task = tasksMap[order.id];
        if (task) {
          return {
            ...order,
            fulfillment_task_id: task.id,
            assigned_to_user_id: task.assigned_to_user_id,
            assigned_user: task.assigned_user || (task.assigned_to_user_id ? { id: task.assigned_to_user_id } : null),
          };
        }
        return order;
      }).filter(Boolean); // Remove any null entries

      // Filter by assigned user if needed
      let filteredOrders = ordersList;
      if (filterAssignedToMe || filters.assignedUser === 'me') {
        // For "My Orders", only show orders assigned to current user
        // New orders (not yet assigned) should also show if status is "New"
        filteredOrders = filteredOrders.filter((order) => {
          // Show if assigned to me OR if status is "New" (not yet assigned)
          return order.assigned_to_user_id === user?.id || 
                 (order.status === 'New' && !order.assigned_to_user_id);
        });
      } else if (filters.assignedUser === 'others' && user?.id) {
        filteredOrders = filteredOrders.filter(
          (order) => order.assigned_to_user_id && order.assigned_to_user_id !== user?.id
        );
      } else if (filters.assignedUser === 'unassigned') {
        filteredOrders = filteredOrders.filter((order) => !order.assigned_to_user_id);
      }

      // Filter by prep station if needed
      if (filters.prepStation !== 'all') {
        filteredOrders = filteredOrders.filter((order) =>
          order.items?.some((item) => item.prep_station === filters.prepStation)
        );
      }

      // Sort orders (default: oldest first - FIFO)
      filteredOrders.sort((a, b) => {
        if (filters.sortBy === 'table') {
          // Sort by table number (dine-in orders first)
          if (a.table_id && b.table_id) return a.table_id - b.table_id;
          if (a.table_id) return -1;
          if (b.table_id) return 1;
        }
        // Default: sort by created_at (oldest first)
        return new Date(a.created_at) - new Date(b.created_at);
      });

      // Extract unique prep stations from orders for filter dropdown
      const stations = new Set();
      filteredOrders.forEach((order) => {
        order.items?.forEach((item) => {
          if (item.prep_station) stations.add(item.prep_station);
        });
      });
      setPrepStations(Array.from(stations).sort());

      setOrders(filteredOrders);
      setLastRefresh(new Date());
    } catch (error) {
      const errorMsg = error.response?.data?.error?.message || error.response?.data?.message || error.message || 'Failed to load orders';
      showError(errorMsg);
    } finally {
      setLoading(false);
    }
  }, [storeId, filters, language, user, filterAssignedToMe, showError]);

  useEffect(() => {
    loadOrders();
    // Auto-refresh every 10 seconds
    const interval = setInterval(loadOrders, 10000);
    return () => clearInterval(interval);
  }, [loadOrders]);

  const handleMarkWorking = async (orderId) => {
    const key = `order-${orderId}`;
    setUpdating(key);
    try {
      await fulfillmentService.startFulfillment(orderId);
      showSuccess('Order marked as working');
      loadOrders();
    } catch (error) {
      showError(error.response?.data?.error?.message || error.message || 'Failed to mark order as working');
    } finally {
      setUpdating(null);
    }
  };

  const handleItemStatusChange = async (itemId, newStatus) => {
    const key = `item-${itemId}`;
    setUpdating(key);
    try {
      await orderItemService.updateItemStatus(itemId, newStatus);
      showSuccess('Item status updated');
      loadOrders();
    } catch (error) {
      showError(error.response?.data?.error?.message || error.message || 'Failed to update item status');
    } finally {
      setUpdating(null);
    }
  };

  const handleRefresh = () => {
    loadOrders();
  };

  if (!storeId) {
    return <div className="prep-queue-loading">Loading...</div>;
  }

  return (
    <div className="prep-queue-page">
      <header className="prep-queue-header">
        <h1 className="page-title">Prep Queue</h1>
        <div className="header-actions">
          <Link to="/my-orders" className="btn-link">My Orders</Link>
          <Link to="/settings" className="btn-link">Settings</Link>
          <span className="refresh-time">Last updated: {formatTime(lastRefresh)}</span>
          <button onClick={handleRefresh} className="btn-refresh" disabled={loading}>
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </header>

      <div className="filters-bar">
        <div className="filter-group">
          <label>Status:</label>
          <div className="filter-checkboxes">
            <label>
              <input
                type="checkbox"
                checked={filters.status.includes('New')}
                onChange={(e) => {
                  if (e.target.checked) {
                    setFilters({ ...filters, status: [...filters.status, 'New'] });
                  } else {
                    setFilters({ ...filters, status: filters.status.filter((s) => s !== 'New') });
                  }
                }}
              />
              New
            </label>
            <label>
              <input
                type="checkbox"
                checked={filters.status.includes('Preparing')}
                onChange={(e) => {
                  if (e.target.checked) {
                    setFilters({ ...filters, status: [...filters.status, 'Preparing'] });
                  } else {
                    setFilters({ ...filters, status: filters.status.filter((s) => s !== 'Preparing') });
                  }
                }}
              />
              Preparing
            </label>
          </div>
        </div>

        <div className="filter-group">
          <label>Prep Station:</label>
          <select
            value={filters.prepStation}
            onChange={(e) => setFilters({ ...filters, prepStation: e.target.value })}
          >
            <option value="all">All Stations</option>
            {prepStations.map((station) => (
              <option key={station} value={station}>
                {station.charAt(0).toUpperCase() + station.slice(1)}
              </option>
            ))}
          </select>
        </div>

        <div className="filter-group">
          <label>Assigned:</label>
          <select
            value={filters.assignedUser}
            onChange={(e) => setFilters({ ...filters, assignedUser: e.target.value })}
          >
            <option value="all">All Orders</option>
            <option value="me">My Orders</option>
            <option value="others">Others' Orders</option>
            <option value="unassigned">Unassigned</option>
          </select>
        </div>

        <div className="filter-group">
          <label>Order Type:</label>
          <select
            value={filters.orderType}
            onChange={(e) => setFilters({ ...filters, orderType: e.target.value })}
          >
            <option value="all">All Types</option>
            <option value="walk-in">Walk-in</option>
            <option value="dine-in">Dine-in</option>
            <option value="takeaway">Takeaway</option>
          </select>
        </div>

        <div className="filter-group">
          <label>Date From:</label>
          <input
            type="date"
            value={filters.dateFrom}
            onChange={(e) => setFilters({ ...filters, dateFrom: e.target.value })}
            style={{ padding: '0.4rem', border: '1px solid #e5e7eb', borderRadius: '0.25rem' }}
          />
        </div>

        <div className="filter-group">
          <label>Date To:</label>
          <input
            type="date"
            value={filters.dateTo}
            onChange={(e) => setFilters({ ...filters, dateTo: e.target.value })}
            style={{ padding: '0.4rem', border: '1px solid #e5e7eb', borderRadius: '0.25rem' }}
          />
        </div>

        <div className="filter-group">
          <label>Sort By:</label>
          <select
            value={filters.sortBy}
            onChange={(e) => setFilters({ ...filters, sortBy: e.target.value })}
          >
            <option value="time">Time (Oldest First)</option>
            <option value="table">Table Number</option>
          </select>
        </div>
      </div>

      {loading && orders.length === 0 ? (
        <div className="prep-queue-loading">Loading orders...</div>
      ) : orders.length === 0 ? (
        <div className="prep-queue-empty">
          <p>No orders to prepare.</p>
          <p>New orders will appear here when they are placed.</p>
          <button onClick={handleRefresh} className="btn-refresh" type="button">
            Retry
          </button>
        </div>
      ) : (
        <div className="prep-queue-grid">
          {orders.map((order) => (
            <OrderCard
              key={order.id}
              order={order}
              onMarkWorking={handleMarkWorking}
              onItemStatusChange={handleItemStatusChange}
              updating={updating}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export default PrepQueue;
