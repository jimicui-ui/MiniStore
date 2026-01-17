import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { categoryService } from '../../services/categories';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './CategoriesList.css';

const CategoriesList = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;

  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    is_active: '',
    search: '',
  });
  const [deleteModal, setDeleteModal] = useState({ isOpen: false, category: null });

  useEffect(() => {
    loadCategories();
  }, [storeId, filters]);

  const loadCategories = async () => {
    setLoading(true);
    try {
      const params = {
        store_id: storeId,
      };

      if (filters.is_active !== '') params.is_active = filters.is_active === 'true';
      if (filters.search) params.search = filters.search;

      const response = await categoryService.listCategories(params);
      setCategories(response.data || []);
    } catch (error) {
      console.error('Error loading categories:', error);
      showError('Failed to load categories');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteModal.category) return;

    try {
      await categoryService.deleteCategory(deleteModal.category.id);
      showSuccess('Category deleted successfully');
      setDeleteModal({ isOpen: false, category: null });
      loadCategories();
    } catch (error) {
      showError('Failed to delete category');
    }
  };

  const handleToggleActive = async (category) => {
    try {
      await categoryService.updateCategory(category.id, {
        ...category,
        is_active: !category.is_active,
      });
      showSuccess(`Category ${!category.is_active ? 'activated' : 'deactivated'}`);
      loadCategories();
    } catch (error) {
      showError('Failed to update category');
    }
  };

  const columns = [
    {
      key: 'name',
      header: 'Name',
      render: (value) => <div className="category-name">{value}</div>,
    },
    {
      key: 'sort_order',
      header: 'Sort Order',
      render: (value) => value || 0,
    },
    {
      key: 'is_active',
      header: 'Status',
      render: (value) => (
        <span className={`badge ${value ? 'badge-active' : 'badge-inactive'}`}>
          {value ? 'Active' : 'Inactive'}
        </span>
      ),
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
            onClick={() => navigate(`/categories/${row.id}`)}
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
            onClick={() => setDeleteModal({ isOpen: true, category: row })}
          >
            Delete
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div className="categories-list">
      <div className="page-header">
        <h1 className="page-title">Categories</h1>
        <Button onClick={() => navigate('/categories/new')}>
          + Add Category
        </Button>
      </div>

      <Card>
        <div className="filters-section">
          <Input
            placeholder="Search categories..."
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
          <Loading message="Loading categories..." />
        ) : (
          <Table
            columns={columns}
            data={categories}
            emptyMessage="No categories found"
          />
        )}
      </Card>

      <Modal
        isOpen={deleteModal.isOpen}
        onClose={() => setDeleteModal({ isOpen: false, category: null })}
        title="Delete Category"
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setDeleteModal({ isOpen: false, category: null })}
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
          Are you sure you want to delete "{deleteModal.category?.name}"? This action cannot be undone.
        </p>
      </Modal>
    </div>
  );
};

export default CategoriesList;
