import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { tableService } from '../../services/tables';
import Input from '../../components/common/Input';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import './TableForm.css';

const TableForm = () => {
  const { id } = useParams();
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = user?.store_id || 1;
  const isEdit = !!id;

  const [loading, setLoading] = useState(isEdit);
  const [saving, setSaving] = useState(false);
  const [formData, setFormData] = useState({
    name_or_number: '',
    area: '',
    capacity: '',
    is_active: true,
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    if (isEdit) {
      loadTable();
    }
  }, [id, storeId]);

  const loadTable = async () => {
    setLoading(true);
    try {
      const table = await tableService.getTable(id);
      setFormData({
        name_or_number: table.name_or_number || '',
        area: table.area || '',
        capacity: table.capacity ? table.capacity.toString() : '',
        is_active: table.is_active !== undefined ? table.is_active : true,
      });
    } catch (error) {
      showError('Failed to load table');
      navigate('/tables');
    } finally {
      setLoading(false);
    }
  };

  const validate = () => {
    const newErrors = {};

    if (!formData.name_or_number.trim()) {
      newErrors.name_or_number = 'Table name/number is required';
    }

    if (formData.capacity && (isNaN(formData.capacity) || parseInt(formData.capacity) < 0)) {
      newErrors.capacity = 'Capacity must be a positive number';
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
        area: formData.area || null,
        capacity: formData.capacity ? parseInt(formData.capacity) : null,
      };

      if (isEdit) {
        await tableService.updateTable(id, submitData);
        showSuccess('Table updated successfully');
      } else {
        await tableService.createTable(storeId, submitData);
        showSuccess('Table created successfully');
      }
      navigate('/tables');
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to save table';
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
    return <Loading fullScreen message="Loading table..." />;
  }

  return (
    <div className="table-form">
      <div className="page-header">
        <h1 className="page-title">{isEdit ? 'Edit Table' : 'Create Table'}</h1>
        <Button variant="outline" onClick={() => navigate('/tables')}>
          Cancel
        </Button>
      </div>

      <Card>
        <form onSubmit={handleSubmit} className="form">
          <Input
            label="Table Name/Number"
            value={formData.name_or_number}
            onChange={(e) => handleChange('name_or_number', e.target.value)}
            error={errors.name_or_number}
            required
            placeholder="e.g., Table 1, Window Seat, etc."
          />

          <div className="form-row">
            <Input
              label="Area (Optional)"
              value={formData.area}
              onChange={(e) => handleChange('area', e.target.value)}
              placeholder="e.g., Main Dining, Patio"
            />
            <Input
              label="Capacity (Optional)"
              type="number"
              min="0"
              value={formData.capacity}
              onChange={(e) => handleChange('capacity', e.target.value)}
              error={errors.capacity}
              placeholder="Number of seats"
            />
          </div>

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
              {saving ? 'Saving...' : isEdit ? 'Update Table' : 'Create Table'}
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={() => navigate('/tables')}
            >
              Cancel
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
};

export default TableForm;
