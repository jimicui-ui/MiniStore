import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { discountService } from '../../services/discounts';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import './DiscountForm.css';

const DiscountForm = () => {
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
    type: 'percent',
    value: '',
    is_active: true,
    start_at: '',
    end_at: '',
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    if (isEdit) {
      loadDiscount();
    }
  }, [id, storeId]);

  const loadDiscount = async () => {
    setLoading(true);
    try {
      const discount = await discountService.getDiscount(id);
      setFormData({
        name: discount.name || '',
        type: discount.type || 'percent',
        value: discount.value || '',
        is_active: discount.is_active !== undefined ? discount.is_active : true,
        start_at: discount.start_at ? discount.start_at.split('T')[0] : '',
        end_at: discount.end_at ? discount.end_at.split('T')[0] : '',
      });
    } catch (error) {
      showError('Failed to load discount');
      navigate('/discounts');
    } finally {
      setLoading(false);
    }
  };

  const validate = () => {
    const newErrors = {};

    if (!formData.name.trim()) {
      newErrors.name = 'Discount name is required';
    }

    const value = parseFloat(formData.value);
    if (isNaN(value) || value <= 0) {
      newErrors.value = 'Discount value must be greater than 0';
    }

    if (formData.type === 'percent' && value > 100) {
      newErrors.value = 'Percentage discount cannot exceed 100%';
    }

    if (formData.start_at && formData.end_at) {
      if (new Date(formData.start_at) > new Date(formData.end_at)) {
        newErrors.end_at = 'End date must be after start date';
      }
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
        value: parseFloat(formData.value),
        start_at: formData.start_at || null,
        end_at: formData.end_at || null,
      };

      if (isEdit) {
        await discountService.updateDiscount(id, submitData);
        showSuccess('Discount updated successfully');
      } else {
        await discountService.createDiscount(submitData);
        showSuccess('Discount created successfully');
      }
      navigate('/discounts');
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to save discount';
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
    return <Loading fullScreen message="Loading discount..." />;
  }

  return (
    <div className="discount-form">
      <div className="page-header">
        <h1 className="page-title">{isEdit ? 'Edit Discount' : 'Create Discount'}</h1>
        <Button variant="outline" onClick={() => navigate('/discounts')}>
          Cancel
        </Button>
      </div>

      <Card>
        <form onSubmit={handleSubmit} className="form">
          <Input
            label="Discount Name"
            value={formData.name}
            onChange={(e) => handleChange('name', e.target.value)}
            error={errors.name}
            required
            placeholder="Enter discount name"
          />

          <div className="form-row">
            <Select
              label="Discount Type"
              value={formData.type}
              onChange={(e) => handleChange('type', e.target.value)}
              options={[
                { value: 'percent', label: 'Percentage (%)' },
                { value: 'fixed', label: 'Fixed Amount' },
              ]}
            />
            <Input
              label={formData.type === 'percent' ? 'Discount Percentage' : 'Discount Amount'}
              type="number"
              step={formData.type === 'percent' ? '0.01' : '0.01'}
              min="0"
              max={formData.type === 'percent' ? '100' : undefined}
              value={formData.value}
              onChange={(e) => handleChange('value', e.target.value)}
              error={errors.value}
              required
              placeholder={formData.type === 'percent' ? '10' : '5.00'}
              helperText={
                formData.type === 'percent'
                  ? 'Enter percentage (e.g., 10 for 10%)'
                  : 'Enter amount in store currency'
              }
            />
          </div>

          <div className="form-row">
            <Input
              label="Start Date (Optional)"
              type="date"
              value={formData.start_at}
              onChange={(e) => handleChange('start_at', e.target.value)}
              helperText="Leave empty for immediate start"
            />
            <Input
              label="End Date (Optional)"
              type="date"
              value={formData.end_at}
              onChange={(e) => handleChange('end_at', e.target.value)}
              error={errors.end_at}
              helperText="Leave empty for no expiration"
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
              {saving ? 'Saving...' : isEdit ? 'Update Discount' : 'Create Discount'}
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={() => navigate('/discounts')}
            >
              Cancel
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
};

export default DiscountForm;
