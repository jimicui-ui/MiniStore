import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { productService } from '../../services/products';
import { categoryService } from '../../services/categories';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import ProductImageUpload from './ProductImageUpload';
import ProductOptions from './ProductOptions';
import './ProductForm.css';

const ProductForm = () => {
  const { id } = useParams();
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;
  const isEdit = !!id;

  const [loading, setLoading] = useState(isEdit);
  const [saving, setSaving] = useState(false);
  const [categories, setCategories] = useState([]);
  const [formData, setFormData] = useState({
    name: '',
    description: '',
    base_price: '',
    sku: '',
    category_id: '',
    is_active: true,
    image_url: null,
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    loadCategories();
    if (isEdit) {
      loadProduct();
    }
  }, [id, storeId]);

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

  const loadProduct = async () => {
    setLoading(true);
    try {
      const product = await productService.getProduct(id);
      setFormData({
        name: product.name || '',
        description: product.description || '',
        base_price: product.base_price || '',
        sku: product.sku || '',
        category_id: product.category_id || '',
        is_active: product.is_active !== undefined ? product.is_active : true,
        image_url: product.image_url || null,
      });
    } catch (error) {
      showError('Failed to load product');
      navigate('/products');
    } finally {
      setLoading(false);
    }
  };

  const validate = () => {
    const newErrors = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Product name is required';
    }

    if (!formData.base_price || parseFloat(formData.base_price) < 0) {
      newErrors.base_price = 'Valid price is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validate()) {
      return;
    }

    setSaving(true);
    try {
      const submitData = {
        name: formData.name,
        description: formData.description || null,
        base_price: parseFloat(formData.base_price),
        store_id: storeId,
        category_id: formData.category_id && formData.category_id !== '' ? parseInt(formData.category_id) : null,
        sku: formData.sku && formData.sku.trim() !== '' ? formData.sku.trim() : null,
        is_active: formData.is_active,
        image_url: formData.image_url || '',
      };

      if (isEdit) {
        await productService.updateProduct(id, submitData);
        showSuccess('Product updated successfully');
      } else {
        await productService.createProduct(submitData);
        showSuccess('Product created successfully');
      }
      navigate('/products');
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to save product';
      showError(errorMessage);
    } finally {
      setSaving(false);
    }
  };

  const handleChange = (field, value) => {
    setFormData({ ...formData, [field]: value });
    if (errors[field]) {
      setErrors({ ...errors, [field]: '' });
    }
  };

  if (loading) {
    return <Loading fullScreen message="Loading product..." />;
  }

  return (
    <div className="product-form">
      <div className="page-header">
        <h1 className="page-title">{isEdit ? 'Edit Product' : 'Create Product'}</h1>
        <Button variant="outline" onClick={() => navigate('/products')}>
          Cancel
        </Button>
      </div>

      <Card>
        <form onSubmit={handleSubmit} className="form">
          <div className="form-row">
          <ProductImageUpload
            productId={id || 'new'}
            currentImageUrl={formData.image_url}
            onImageUploaded={(imageUrl) => handleChange('image_url', imageUrl)}
          />

          <Input
            label="Product Name"
            value={formData.name}
            onChange={(e) => handleChange('name', e.target.value)}
            error={errors.name}
            required
            placeholder="Enter product name"
          />
            <Input
              label="SKU (Optional)"
              value={formData.sku}
              onChange={(e) => handleChange('sku', e.target.value)}
              placeholder="Enter SKU"
            />
          </div>

          <div className="form-group">
            <label className="form-label">Description</label>
            <textarea
              className="form-input"
              value={formData.description}
              onChange={(e) => handleChange('description', e.target.value)}
              placeholder="Enter product description"
              rows={4}
            />
          </div>

          <div className="form-row">
            <Input
              label="Base Price"
              type="number"
              step="0.01"
              min="0"
              value={formData.base_price}
              onChange={(e) => handleChange('base_price', e.target.value)}
              error={errors.base_price}
              required
              placeholder="0.00"
            />
            <Select
              label="Category"
              value={formData.category_id}
              onChange={(e) => handleChange('category_id', e.target.value)}
              options={[
                { value: '', label: 'Uncategorized' },
                ...categories.map((cat) => ({ value: cat.id, label: cat.name })),
              ]}
            />
          </div>

          <Select
            label="Status"
            value={formData.is_active ? 'true' : 'false'}
            onChange={(e) => handleChange('is_active', e.target.value === 'true')}
            options={[
              { value: 'true', label: 'Active' },
              { value: 'false', label: 'Inactive' },
            ]}
          />

          <div className="form-actions">
            <Button type="submit" disabled={saving}>
              {saving ? 'Saving...' : isEdit ? 'Update Product' : 'Create Product'}
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={() => navigate('/products')}
            >
              Cancel
            </Button>
          </div>
        </form>
      </Card>

      {isEdit && (
        <ProductOptions productId={id} />
      )}
    </div>
  );
};

export default ProductForm;
