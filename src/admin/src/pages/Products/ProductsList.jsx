import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { productService } from '../../services/products';
import { categoryService } from '../../services/categories';
import { formatCurrency } from '../../utils/formatting';
import Table from '../../components/common/Table';
import Button from '../../components/common/Button';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Loading from '../../components/common/Loading';
import Modal from '../../components/common/Modal';
import Card from '../../components/common/Card';
import './ProductsList.css';

const ProductsList = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;

  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    category_id: '',
    is_active: '',
    search: '',
  });
  const [pagination, setPagination] = useState({
    page: 1,
    limit: 20,
    total: 0,
    total_pages: 0,
  });
  const [deleteModal, setDeleteModal] = useState({ isOpen: false, product: null });

  useEffect(() => {
    loadCategories();
    loadProducts();
  }, [storeId, filters, pagination.page]);

  const loadCategories = async () => {
    try {
      const response = await categoryService.listCategories({
        store_id: storeId,
        is_active: true,
      });
      setCategories(response.data || []);
    } catch (error) {
      console.error('Error loading categories:', error);
    }
  };

  const loadProducts = async () => {
    setLoading(true);
    try {
      const params = {
        store_id: storeId,
        page: pagination.page,
        limit: pagination.limit,
      };

      if (filters.category_id) params.category_id = filters.category_id;
      if (filters.is_active !== '') params.is_active = filters.is_active === 'true';
      if (filters.search) params.search = filters.search;

      const response = await productService.listProducts(params);
      setProducts(response.data || []);
      setPagination({
        ...pagination,
        total: response.pagination?.total || 0,
        total_pages: response.pagination?.total_pages || 0,
      });
    } catch (error) {
      console.error('Error loading products:', error);
      showError('Failed to load products');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteModal.product) return;

    try {
      await productService.deleteProduct(deleteModal.product.id);
      showSuccess('Product deleted successfully');
      setDeleteModal({ isOpen: false, product: null });
      loadProducts();
    } catch (error) {
      showError('Failed to delete product');
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters({ ...filters, [key]: value });
    setPagination({ ...pagination, page: 1 }); // Reset to first page
  };

  const columns = [
    {
      key: 'image_url',
      header: 'Image',
      width: '80px',
      render: (value) => (
        <div className="product-image">
          {value ? (
            <img src={value} alt="Product" onError={(e) => { e.target.src = '/placeholder.png'; }} />
          ) : (
            <div className="image-placeholder">No Image</div>
          )}
        </div>
      ),
    },
    {
      key: 'name',
      header: 'Name',
      render: (value, row) => (
        <div>
          <div className="product-name">{value}</div>
          {row.sku && <div className="product-sku">SKU: {row.sku}</div>}
        </div>
      ),
    },
    {
      key: 'category_name',
      header: 'Category',
      render: (value) => value || 'Uncategorized',
    },
    {
      key: 'base_price',
      header: 'Price',
      render: (value) => formatCurrency(value),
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
      width: '150px',
      render: (_, row) => (
        <div className="table-actions">
          <Button
            size="small"
            variant="outline"
            onClick={() => navigate(`/products/${row.id}`)}
          >
            Edit
          </Button>
          <Button
            size="small"
            variant="danger"
            onClick={() => setDeleteModal({ isOpen: true, product: row })}
          >
            Delete
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div className="products-list">
      <div className="page-header">
        <h1 className="page-title">Products</h1>
        <Button onClick={() => navigate('/products/new')}>
          + Add Product
        </Button>
      </div>

      <Card>
        <div className="filters-section">
          <Input
            placeholder="Search products..."
            value={filters.search}
            onChange={(e) => handleFilterChange('search', e.target.value)}
            className="search-input"
          />
          <Select
            placeholder="All Categories"
            value={filters.category_id}
            onChange={(e) => handleFilterChange('category_id', e.target.value)}
            options={[
              { value: '', label: 'All Categories' },
              ...categories.map((cat) => ({ value: cat.id, label: cat.name })),
            ]}
          />
          <Select
            placeholder="All Status"
            value={filters.is_active}
            onChange={(e) => handleFilterChange('is_active', e.target.value)}
            options={[
              { value: '', label: 'All Status' },
              { value: 'true', label: 'Active' },
              { value: 'false', label: 'Inactive' },
            ]}
          />
        </div>

        {loading ? (
          <Loading message="Loading products..." />
        ) : (
          <>
            <Table
              columns={columns}
              data={products}
              emptyMessage="No products found"
            />
            {pagination.total_pages > 1 && (
              <div className="pagination">
                <Button
                  size="small"
                  variant="outline"
                  disabled={pagination.page === 1}
                  onClick={() => setPagination({ ...pagination, page: pagination.page - 1 })}
                >
                  Previous
                </Button>
                <span className="pagination-info">
                  Page {pagination.page} of {pagination.total_pages} ({pagination.total} total)
                </span>
                <Button
                  size="small"
                  variant="outline"
                  disabled={pagination.page >= pagination.total_pages}
                  onClick={() => setPagination({ ...pagination, page: pagination.page + 1 })}
                >
                  Next
                </Button>
              </div>
            )}
          </>
        )}
      </Card>

      <Modal
        isOpen={deleteModal.isOpen}
        onClose={() => setDeleteModal({ isOpen: false, product: null })}
        title="Delete Product"
        footer={
          <>
            <Button
              variant="outline"
              onClick={() => setDeleteModal({ isOpen: false, product: null })}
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
          Are you sure you want to delete "{deleteModal.product?.name}"? This action cannot be undone.
        </p>
      </Modal>
    </div>
  );
};

export default ProductsList;
