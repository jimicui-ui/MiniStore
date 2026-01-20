import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { backofhouseService } from '../../services/backofhouse';
import { formatCurrency } from '../../utils/formatting';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './BackOfHouseList.css';

const BackOfHouseList = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const storeId = user?.store_id || 1;

  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [adjustModal, setAdjustModal] = useState({ isOpen: false, item: null });
  const [adjustForm, setAdjustForm] = useState({
    quantity: '',
    reason: '',
    type: 'adjustment',
  });
  const [filters, setFilters] = useState({
    low_stock: '',
    search: '',
  });

  useEffect(() => {
    loadItems();
  }, [storeId, filters]);

  const loadItems = async () => {
    setLoading(true);
    try {
      const params = { store_id: storeId };
      if (filters.low_stock === 'true') params.low_stock = true;
      if (filters.search) params.search = filters.search;
      const response = await backofhouseService.listBackOfHouse(params);
      setItems(Array.isArray(response) ? response : []);
    } catch (error) {
      console.error('Error loading BackOfHouse items:', error);
      showError('Failed to load BackOfHouse items');
    } finally {
      setLoading(false);
    }
  };

  const handleOpenAdjust = (item) => {
    setAdjustModal({ isOpen: true, item });
    setAdjustForm({ quantity: '', reason: '', type: 'adjustment' });
  };

  const handleAdjust = async () => {
    if (!adjustModal.item) return;
    const quantity = parseFloat(adjustForm.quantity);
    if (isNaN(quantity) || quantity === 0) {
      showError('Please enter a valid quantity');
      return;
    }
    try {
      await backofhouseService.adjustBackOfHouse(adjustModal.item.id, {
        quantity_change: quantity,
        reason: adjustForm.reason || 'Manual adjustment',
        movement_type: adjustForm.type,
      });
      showSuccess('BackOfHouse adjusted successfully');
      setAdjustModal({ isOpen: false, item: null });
      loadItems();
    } catch (error) {
      showError('Failed to adjust BackOfHouse');
    }
  };

  const getStockStatus = (item) => {
    if (!item.reorder_level) return { label: 'N/A', class: 'status-na' };
    if (item.current_quantity <= 0) return { label: 'Out of Stock', class: 'status-out' };
    if (item.current_quantity <= item.reorder_level) return { label: 'Low Stock', class: 'status-low' };
    return { label: 'In Stock', class: 'status-ok' };
  };

  const columns = [
    { key: 'product_name', header: 'Product', render: (value) => <div className="product-name">{value || 'N/A'}</div> },
    { key: 'current_quantity', header: 'Current Quantity', render: (value) => <div className="quantity">{value || 0}</div> },
    { key: 'reorder_level', header: 'Reorder Level', render: (value) => value || '-' },
    { key: 'unit_cost', header: 'Unit Cost', render: (value) => (value ? formatCurrency(value) : '-') },
    {
      key: 'status',
      header: 'Stock Status',
      render: (_, row) => {
        const status = getStockStatus(row);
        return <span className={`badge ${status.class}`}>{status.label}</span>;
      },
    },
    {
      key: 'actions',
      header: 'Actions',
      width: '150px',
      render: (_, row) => (
        <div className="table-actions">
          <Button size="small" variant="outline" onClick={() => handleOpenAdjust(row)}>Adjust</Button>
        </div>
      ),
    },
  ];

  return (
    <div className="backofhouse-list">
      <div className="page-header">
        <h1 className="page-title">BackOfHouse (BOH) Management</h1>
        <Button onClick={loadItems} variant="outline">Refresh</Button>
      </div>
      <Card>
        <div className="filters-section">
          <Input
            placeholder="Search products..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            className="search-input"
          />
          <Select
            placeholder="All Items"
            value={filters.low_stock}
            onChange={(e) => setFilters({ ...filters, low_stock: e.target.value })}
            options={[
              { value: '', label: 'All Items' },
              { value: 'true', label: 'Low Stock Only' },
            ]}
          />
        </div>
        {loading ? (
          <Loading message="Loading BackOfHouse items..." />
        ) : (
          <Table
            columns={columns}
            data={items}
            emptyMessage="No BackOfHouse items found"
          />
        )}
      </Card>
      <Modal
        isOpen={adjustModal.isOpen}
        onClose={() => setAdjustModal({ isOpen: false, item: null })}
        title="Adjust BackOfHouse"
        footer={
          <>
            <Button variant="outline" onClick={() => setAdjustModal({ isOpen: false, item: null })}>Cancel</Button>
            <Button onClick={handleAdjust}>Apply Adjustment</Button>
          </>
        }
      >
        {adjustModal.item && (
          <div className="adjust-form">
            <div className="adjust-info">
              <p><strong>Product:</strong> {adjustModal.item.product_name || 'N/A'}</p>
              <p><strong>Current Quantity:</strong> {adjustModal.item.current_quantity || 0}</p>
            </div>
            <Input
              label="Quantity Change"
              type="number"
              step="0.01"
              value={adjustForm.quantity}
              onChange={(e) => setAdjustForm({ ...adjustForm, quantity: e.target.value })}
              placeholder="Enter positive or negative number"
              helperText="Use positive number to add, negative to subtract"
            />
            <Input
              label="Reason (Optional)"
              value={adjustForm.reason}
              onChange={(e) => setAdjustForm({ ...adjustForm, reason: e.target.value })}
              placeholder="e.g., Stock count, Damaged items, etc."
            />
            <Select
              label="Movement Type"
              value={adjustForm.type}
              onChange={(e) => setAdjustForm({ ...adjustForm, type: e.target.value })}
              options={[
                { value: 'adjustment', label: 'Manual Adjustment' },
                { value: 'received', label: 'Stock Received' },
                { value: 'damaged', label: 'Damaged/Lost' },
                { value: 'returned', label: 'Returned to Supplier' },
              ]}
            />
          </div>
        )}
      </Modal>
    </div>
  );
};

export default BackOfHouseList;
