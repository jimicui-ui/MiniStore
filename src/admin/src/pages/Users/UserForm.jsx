import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { userService } from '../../services/users';
import { roleService } from '../../services/roles';
import { validateEmail, validatePassword } from '../../utils/validation';
import { USER_STATUS } from '../../utils/constants';
import Input from '../../components/common/Input';
import Select from '../../components/common/Select';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import './UserForm.css';

const UserForm = () => {
  const { id } = useParams();
  const { user: currentUser } = useAuth();
  const { showSuccess, showError } = useToast();
  const navigate = useNavigate();
  const storeId = currentUser?.store_id || 1;
  const isEdit = !!id && id !== 'new';

  // Initialize form data - always start blank
  const getInitialFormData = () => ({
    email: '',
    display_name: '',
    password: '',
    confirm_password: '',
    status: USER_STATUS.ACTIVE,
    role_ids: [],
  });
  
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [roles, setRoles] = useState([]);
  const [formData, setFormData] = useState(getInitialFormData());
  const [errors, setErrors] = useState({});

  useEffect(() => {
    // Always reset form first when id changes
    setFormData({
      email: '',
      display_name: '',
      password: '',
      confirm_password: '',
      status: USER_STATUS.ACTIVE,
      role_ids: [],
    });
    setErrors({});
    
    loadRoles();
    
    if (isEdit) {
      setLoading(true);
      loadUser();
    } else {
      setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const loadRoles = async () => {
    try {
      const rolesData = await roleService.listRoles(storeId);
      setRoles(rolesData);
    } catch (error) {
      console.error('Error loading roles:', error);
      showError('Failed to load roles');
    }
  };

  const loadUser = async () => {
    setLoading(true);
    try {
      const [userData, userRolesResponse] = await Promise.all([
        userService.getUser(id),
        userService.getUserRoles(id),
      ]);

      // Backend returns {data: [roles...]}, API interceptor extracts data, so userRolesResponse is the array
      const userRoles = Array.isArray(userRolesResponse) ? userRolesResponse : [];

      setFormData({
        email: userData.email || '',
        display_name: userData.display_name || '',
        password: '',
        confirm_password: '',
        status: userData.status || USER_STATUS.ACTIVE,
        role_ids: userRoles.map((r) => r.id),
      });
    } catch (error) {
      showError('Failed to load user');
      navigate('/users');
    } finally {
      setLoading(false);
    }
  };

  const validate = () => {
    const newErrors = {};

    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!validateEmail(formData.email)) {
      newErrors.email = 'Invalid email format';
    }

    if (!isEdit && !formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password) {
      const passwordValidation = validatePassword(formData.password);
      if (!passwordValidation.isValid) {
        newErrors.password = passwordValidation.message;
      }
    }

    if (formData.password && formData.password !== formData.confirm_password) {
      newErrors.confirm_password = 'Passwords do not match';
    }

    if (!formData.display_name.trim()) {
      newErrors.display_name = 'Display name is required';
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
      if (isEdit) {
        const submitData = {
          email: formData.email,
          display_name: formData.display_name,
          status: formData.status,
        };

        if (formData.password) {
          submitData.password = formData.password;
        }

        await userService.updateUser(id, submitData);
        if (formData.role_ids.length > 0) {
          await userService.assignUserRoles(id, { role_ids: formData.role_ids });
        }
        showSuccess('User updated successfully');
      } else {
        // For new user, store_id and password are required
        const submitData = {
          store_id: parseInt(storeId),
          email: formData.email.trim(),
          display_name: formData.display_name.trim(),
          password: formData.password,
          status: formData.status,
        };

        // Remove password from submitData if it's empty (though validation should catch this)
        if (!submitData.password || submitData.password.trim() === '') {
          throw new Error('Password is required');
        }

        const newUser = await userService.createUser(submitData);
        if (formData.role_ids.length > 0) {
          await userService.assignUserRoles(newUser.id, { role_ids: formData.role_ids });
        }
        showSuccess('User created successfully');
      }
      navigate('/users');
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to save user';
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

  const handleRoleToggle = (roleId) => {
    const current = formData.role_ids;
    if (current.includes(roleId)) {
      setFormData({
        ...formData,
        role_ids: current.filter((id) => id !== roleId),
      });
    } else {
      setFormData({
        ...formData,
        role_ids: [...current, roleId],
      });
    }
  };

  if (loading) {
    return <Loading fullScreen message="Loading user..." />;
  }

  return (
    <div className="user-form">
      <div className="page-header">
        <h1 className="page-title">{isEdit ? 'Edit User' : 'Create User'}</h1>
        <Button variant="outline" onClick={() => navigate('/users')}>
          Cancel
        </Button>
      </div>

      <Card>
        <form onSubmit={handleSubmit} className="form" autoComplete="off" key={`user-form-${id || 'new'}`}>
          {/* Hidden dummy fields to prevent browser autofill */}
          <input type="text" name="fake-email" style={{ display: 'none' }} tabIndex="-1" autoComplete="off" />
          <input type="password" name="fake-password" style={{ display: 'none' }} tabIndex="-1" autoComplete="off" />
          <div className="form-row">
            <Input
              label="Email"
              type="email"
              name={`email-${id || 'new'}`}
              value={formData.email}
              onChange={(e) => handleChange('email', e.target.value)}
              error={errors.email}
              required
              placeholder="Enter email address"
              autoComplete="off"
            />
            <Input
              label="Display Name"
              value={formData.display_name}
              onChange={(e) => handleChange('display_name', e.target.value)}
              error={errors.display_name}
              required
              placeholder="Enter display name"
              autoComplete="off"
            />
          </div>

          <div className="form-row">
            <Input
              label={isEdit ? 'New Password (leave blank to keep current)' : 'Password'}
              type="password"
              name={`password-${id || 'new'}`}
              value={formData.password}
              onChange={(e) => handleChange('password', e.target.value)}
              error={errors.password}
              required={!isEdit}
              placeholder="Enter password"
              autoComplete="new-password"
            />
            {formData.password && (
              <Input
                label="Confirm Password"
                type="password"
                value={formData.confirm_password}
                onChange={(e) => handleChange('confirm_password', e.target.value)}
                error={errors.confirm_password}
                placeholder="Confirm password"
              />
            )}
          </div>

          <Select
            label="Status"
            value={formData.status}
            onChange={(e) => handleChange('status', e.target.value)}
            options={[
              { value: USER_STATUS.ACTIVE, label: 'Active' },
              { value: USER_STATUS.DISABLED, label: 'Disabled' },
            ]}
          />

          <div className="form-group">
            <label className="form-label">Roles</label>
            <div className="roles-checkboxes">
              {roles.map((role) => (
                <label key={role.id} className="role-checkbox">
                  <input
                    type="checkbox"
                    checked={formData.role_ids.includes(role.id)}
                    onChange={() => handleRoleToggle(role.id)}
                  />
                  <span>{role.name}</span>
                </label>
              ))}
              {roles.length === 0 && (
                <p className="text-muted">No roles available</p>
              )}
            </div>
          </div>

          <div className="form-actions">
            <Button type="submit" disabled={saving}>
              {saving ? 'Saving...' : isEdit ? 'Update User' : 'Create User'}
            </Button>
            <Button
              type="button"
              variant="outline"
              onClick={() => navigate('/users')}
            >
              Cancel
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
};

export default UserForm;
