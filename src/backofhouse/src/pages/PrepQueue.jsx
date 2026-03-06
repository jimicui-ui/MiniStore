import React, { useState, useEffect, useCallback, useRef } from 'react';
import { useAuth } from '../context/AuthContext';
import { useToast } from '../context/ToastContext';
import { useLanguage } from '../context/LanguageContext';
import { orderService } from '../services/orders';
import { fulfillmentService } from '../services/fulfillment';
import { orderItemService } from '../services/orderItems';
import OrderCard from '../components/queue/OrderCard';
import './PrepQueue.css';

const BOH_NEW_ORDER_SOUND_KEY = 'boh_new_order_sound';

function getSoundEnabled() {
  return localStorage.getItem(BOH_NEW_ORDER_SOUND_KEY) !== 'false';
}

function playNewOrderBeep() {
  try {
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gain = audioContext.createGain();
    oscillator.connect(gain);
    gain.connect(audioContext.destination);
    oscillator.frequency.value = 880;
    oscillator.type = 'sine';
    gain.gain.setValueAtTime(0.15, audioContext.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.15);
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.15);
  } catch (_) {
    // Ignore if AudioContext not supported or user gesture required
  }
}

const PrepQueue = ({ filterAssignedToMe = false }) => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const { language } = useLanguage();
  const storeId = user?.store_id;

  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(null);
  const [updating, setUpdating] = useState(null);
  const [lastRefresh, setLastRefresh] = useState(new Date());
  const [newOrderFlash, setNewOrderFlash] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [soundEnabled, setSoundEnabled] = useState(getSoundEnabled);
  const previousOrderIdsRef = useRef(new Set());
  const initialLoadRef = useRef(true);

  const loadOrders = useCallback(async () => {
    if (!storeId) return;
    setLoading(true);
    setLoadError(null);
    try {
      // BOH prep queue: New, Preparing, and Paid (Paid may still have items not ready). Exclude only Pending for Bill.
      // _t prevents browser/proxy cache so new POS orders appear without manual refresh.
      const orderParams = {
        store_id: storeId,
        status_in: 'New,Preparing,Paid',
        include_items: true,
        limit: 100,
        language,
        _t: Date.now(),
      };
      // Optional: pass assigned_to_user_id for strict "only my orders" (would exclude New unassigned); current "My Orders" keeps client-side filter to include New unassigned.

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
      if (filterAssignedToMe) {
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
      ordersList = ordersList.filter((order) => order && (order.id || order.order_number));
      
      let filteredOrders = ordersList.map((order) => {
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
      }).filter(Boolean);

      // For "My Orders" page: only show orders assigned to me or New (unassigned)
      if (filterAssignedToMe) {
        filteredOrders = filteredOrders.filter((order) => {
          return order.assigned_to_user_id === user?.id || 
                 (order.status === 'New' && !order.assigned_to_user_id);
        });
      }

      // Sort by created_at (oldest first - FIFO)
      filteredOrders.sort((a, b) => new Date(a.created_at) - new Date(b.created_at));

      // New order alert: compare with previous load (skip first load)
      const currentIds = new Set(filteredOrders.map((o) => o.id));
      if (!initialLoadRef.current && currentIds.size > 0) {
        const previousIds = previousOrderIdsRef.current;
        const hasNewOrders = [...currentIds].some((id) => !previousIds.has(id));
        if (hasNewOrders) {
          if (getSoundEnabled()) playNewOrderBeep();
          setNewOrderFlash(true);
          const t = setTimeout(() => setNewOrderFlash(false), 800);
          return () => clearTimeout(t);
        }
      }
      initialLoadRef.current = false;
      previousOrderIdsRef.current = currentIds;

      setOrders(filteredOrders);
      setLastRefresh(new Date());
    } catch (error) {
      const errorMsg = error.response?.data?.error?.message || error.response?.data?.message || error.message || 'Failed to load orders';
      setLoadError(errorMsg);
      showError(errorMsg);
    } finally {
      setLoading(false);
    }
  }, [storeId, language, user, filterAssignedToMe, showError]);

  useEffect(() => {
    loadOrders();
    // Auto-refresh every 5 seconds so new POS orders appear quickly without manual refresh
    const interval = setInterval(loadOrders, 5000);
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

  const handleSoundToggle = (e) => {
    const checked = e.target.checked;
    localStorage.setItem(BOH_NEW_ORDER_SOUND_KEY, checked ? 'true' : 'false');
    setSoundEnabled(checked);
  };

  if (!storeId) {
    return <div className="prep-queue-loading">Loading...</div>;
  }

  return (
    <div className={`prep-queue-page ${newOrderFlash ? 'prep-queue-flash' : ''}`}>
      <div className="prep-queue-header">
        <h1 className="page-title">Prep Queue</h1>
        <div className="header-actions">
          <button
            type="button"
            onClick={() => setShowSettings(!showSettings)}
            className="btn-link"
            aria-expanded={showSettings}
            aria-label="Settings"
          >
            Settings
          </button>
          <button type="button" onClick={handleRefresh} className="btn-refresh" disabled={loading}>
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </div>
      {showSettings && (
        <div className="prep-queue-settings" role="region" aria-label="Prep queue settings">
          <label className="prep-queue-settings-label">
            <input
              type="checkbox"
              checked={soundEnabled}
              onChange={handleSoundToggle}
              aria-describedby="boh-sound-desc"
            />
            <span id="boh-sound-desc">Play sound when new order arrives</span>
          </label>
        </div>
      )}
      {loadError ? (
        <div className="prep-queue-empty prep-queue-error">
          <p>Could not load orders.</p>
          <p className="prep-queue-error-message">{loadError}</p>
          <button onClick={handleRefresh} className="btn-refresh" type="button">
            Retry
          </button>
        </div>
      ) : loading && orders.length === 0 ? (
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
