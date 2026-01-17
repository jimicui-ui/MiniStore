import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { discountService } from '../../services/discounts';
import { formatCurrency, formatDate } from '../../utils/formatting';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './DiscountsList.css';

const DiscountsList = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;

  const [discounts, setDiscounts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    is_active: '',
    search: '',
  });
  const [deleteModal, setDeleteModal] = useState({ isOpen: false, discount: null });

  useEffect(() => {
    loadDiscounts();
  }, [storeId, filters]);

  const loadDiscounts = async () => {
    setLoading(true);
    try {
      const params = {
        store_id: storeId,
      };

      if (filters.is_active !== '') params.is_active = filters.is_active === 'true';
      if (filters.search) params.search = filters.search;

      const response = await discountService.listDiscounts(params);
      setDiscounts(response.data || []);
    } catch (error) {
      console.error('Error loading discounts:', error);
      showError('Failed to load discounts');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteModal.discount) return;

    try {
      await discountService.deleteDiscount(deleteModal.discount.id);
      showSuccess('Discount deleted successfully');
      setDeleteModal({ isOpen: false, discount: null });
      loadDiscounts();
    } catch (error) {
      showError('Failed to delete discount');
    }
  };

  const handleToggleActive = async (discount) => {
    try {
      await discountService.updateDiscount(discount.id, {
        ...discount,
        is_active: !discount.is_active,
      });
      showSuccess(`Discount ${!discount.is_active ? 'activated' : 'deactivated'}`);
      loadDiscounts();
    } catch (error) {
      showError('Failed to update discount');
    }
  };

  const getDiscountStatus = (discount) => {
    const now = new Date();
    if (!discount.is_active) return { label: 'Inactive', class: 'status-inactive' };
    if (discount.start_at && new Date(discount.start_at) > now) {
      return { label: 'Upcoming', class: 'status-upcoming' };
    }
    if (discount.end_at && new Date(discount.end_at) < now) {
      return { label: 'Expired', class: 'status-expired' };
    }
    return { label: 'Active', class: 'status-active' };
  };

  const formatDiscountValue = (discount) => {
    if (discount.type === 'percent') {
      return `${discount.value}%`;
    }
    return formatCurrency(discount.value);
  };

  const columns = [
    {
      key: 'name',
      header: 'Discount Name',
      render: (value) => <div className="discount-name">{value}</div>,
    },
    {
      key: 'type',
      header: 'Type',
      render: (value, row) => (
        <div>
          <span className="discount-type">{value === 'percent' ? 'Percentage' : 'Fixed Amount'}</span>
          <div className="discount-value">{formatDiscountValue(row)}</div>
        </div>
      ),
    },
    {
      key: 'start_at',
      header: 'Date Range',
      render: (value, row) => (
        <div className="date-range">
          {row.start_at ? formatDate(row.start_at, 'short') : 'No start date'}
          {row.end_at && (
            <>
              <span className="date-separator">to</span>
              {formatDate(row.end_at, 'short')}
            </>
          )}
        </div>
      ),
    },
    {
      key: 'status',
      header: 'Status',
      render: (_, row) => {
        const status = getDiscountStatus(row);
        return <span className={`badge ${status.class}`}>{status.label}</span>;
      },
    },
    {
      key: 'actions',
      header: 'Actions',
      width: '200px',
      render: (_, row) => (
        <div className="table-actions">
          <Button
            size="small"
            variant="outline"
            onClick={() => navigate(`/discounts/${row.id}`)}
          >
            Edit
          </Button>
          <Button
            size="small"
            variant={row.is_active ? 'secondary' : 'success'}
            onClick={() => handleToggleActive(row)}
          >
            {row.is_active ? 'Deactivate' : 'Activate'}
          </Button>
          <Button
            size="small"
            variant="danger"
            onClick={() => setDeleteModal({ isOpen: true, discount: row })}
          >
            Delete
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div className="discounts-list">
      <div className="page-header">
        <h1 className="page-title">Discounts</h1>
        <Button onClick={() => navigate('/discounts/new')}>
          + Add Discount
        </Button>
      </div>

      <Card>
        <div className="filters-section">
          <Input
            placeholder="Search discounts..."
            value={filters.search}
            onChange={(e) => setFilters({ ...filters, search: e.target.value })}
            className="search-input"
          />
          <Select
            placeholder="All Status"
            value={filters.is_active}
            onChange={(e) => setFilters({ ...filters, is_active: e.target.value })}
            options={[
              { value: '', label: 'All Status' },
              { value: 'true', label: 'Active' },
              { value: 'false', label: 'Inactive' },
            ]}
          />
        </div>

        {loading ? (
          <Loading message="Loading discounts..." />
        ) : (
          <Table
            columns={columns}
            data={discounts}
            emptyMessage="No discounts found"
          />
        )}
      </Card>

      <Modal
        isOpen={deleteModal.isOpen}
        onClose={() => setDeleteModal({ isOpen: false, discount: null })}
        title="Delete Discount"
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setDeleteModal({ isOpen: false, discount: null })}
            >
              Cancel
            </Button>
            <Button variant="danger" onClick={handleDelete}>
              Delete
            </Button>
          </>
        }
      >
        <p>
          Are you sure you want to delete "{deleteModal.discount?.name}"? This action cannot be undone.
        </p>
      </Modal>
    </div>
  );
};

export default DiscountsList;
