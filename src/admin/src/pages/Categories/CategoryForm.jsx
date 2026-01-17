import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { categoryService } from '../../services/categories';
import Input from '../../components/common/Input';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import './CategoryForm.css';

const CategoryForm = () => {
  const { id } = useParams();
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;
  const isEdit = !!id;

  const [loading, setLoading] = useState(isEdit);
  const [saving, setSaving] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    sort_order: 0,
    is_active: true,
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    if (isEdit) {
      loadCategory();
    }
  }, [id, storeId]);

  const loadCategory = async () => {
    setLoading(true);
    try {
      const category = await categoryService.getCategory(id);
      setFormData({
        name: category.name || '',
        sort_order: category.sort_order || 0,
        is_active: category.is_active !== undefined ? category.is_active : true,
      });
    } catch (error) {
      showError('Failed to load category');
      navigate('/categories');
    } finally {
      setLoading(false);
    }
  };

  const validate = () => {
    const newErrors = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Category name is required';
    }

    if (formData.sort_order < 0) {
      newErrors.sort_order = 'Sort order must be 0 or greater';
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
        ...formData,
        store_id: storeId,
        sort_order: parseInt(formData.sort_order) || 0,
      };

      if (isEdit) {
        await categoryService.updateCategory(id, submitData);
        showSuccess('Category updated successfully');
      } else {
        await categoryService.createCategory(submitData);
        showSuccess('Category created successfully');
      }
      navigate('/categories');
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to save category';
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
    return <Loading fullScreen message="Loading category..." />;
  }

  return (
    <div className="category-form">
      <div className="page-header">
        <h1 className="page-title">{isEdit ? 'Edit Category' : 'Create Category'}</h1>
        <Button variant="outline" onClick={() => navigate('/categories')}>
          Cancel
        </Button>
      </div>

      <Card>
        <form onSubmit={handleSubmit} className="form">
          <Input
            label="Category Name"
            value={formData.name}
            onChange={(e) => handleChange('name', e.target.value)}
            error={errors.name}
            required
            placeholder="Enter category name"
          />

          <Input
            label="Sort Order"
            type="number"
            min="0"
            value={formData.sort_order}
            onChange={(e) => handleChange('sort_order', e.target.value)}
            error={errors.sort_order}
            helperText="Lower numbers appear first"
            placeholder="0"
          />

          <div className="form-group">
            <label className="form-label">Status</label>
            <select
              className="form-select"
              value={formData.is_active ? 'true' : 'false'}
              onChange={(e) => handleChange('is_active', e.target.value === 'true')}
            >
              <option value="true">Active</option>
              <option value="false">Inactive</option>
            </select>
          </div>

          <div className="form-actions">
            <Button type="submit" disabled={saving}>
              {saving ? 'Saving...' : isEdit ? 'Update Category' : 'Create Category'}
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={() => navigate('/categories')}
            >
              Cancel
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
};

export default CategoryForm;
