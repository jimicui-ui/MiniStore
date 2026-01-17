import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { useToast } from '../../context/ToastContext';
import { storeService } from '../../services/stores';
import Button from '../../components/common/Button';
import Loading from '../../components/common/Loading';
import Card from '../../components/common/Card';
import { Link } from 'react-router-dom';
import './StoreHours.css';

const StoreHours = () => {
  const { user } = useAuth();
  const { showSuccess, showError } = useToast();
  const storeId = user?.store_id || 1;

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [hours, setHours] = useState({
    monday: { open_time: '09:00', close_time: '17:00', is_closed: false },
    tuesday: { open_time: '09:00', close_time: '17:00', is_closed: false },
    wednesday: { open_time: '09:00', close_time: '17:00', is_closed: false },
    thursday: { open_time: '09:00', close_time: '17:00', is_closed: false },
    friday: { open_time: '09:00', close_time: '17:00', is_closed: false },
    saturday: { open_time: '10:00', close_time: '16:00', is_closed: false },
    sunday: { open_time: '09:00', close_time: '17:00', is_closed: true },
  });

  const dayNames = [
    { key: 'monday', label: 'Monday', dayOfWeek: 0 },
    { key: 'tuesday', label: 'Tuesday', dayOfWeek: 1 },
    { key: 'wednesday', label: 'Wednesday', dayOfWeek: 2 },
    { key: 'thursday', label: 'Thursday', dayOfWeek: 3 },
    { key: 'friday', label: 'Friday', dayOfWeek: 4 },
    { key: 'saturday', label: 'Saturday', dayOfWeek: 5 },
    { key: 'sunday', label: 'Sunday', dayOfWeek: 6 },
  ];

  useEffect(() => {
    loadStoreHours();
  }, [storeId]);

  const loadStoreHours = async () => {
    setLoading(true);
    try {
      const storeHours = await storeService.getStoreHours(storeId);
      
      // Convert API response to our format
      const hoursData = {};
      dayNames.forEach((day) => {
        const dayHours = storeHours.find((h) => h.day_of_week === day.dayOfWeek);
        if (dayHours) {
          hoursData[day.key] = {
            open_time: dayHours.open_time || '09:00',
            close_time: dayHours.close_time || '17:00',
            is_closed: dayHours.is_closed || false,
          };
        } else {
          hoursData[day.key] = {
            open_time: '09:00',
            close_time: '17:00',
            is_closed: false,
          };
        }
      });
      
      setHours(hoursData);
    } catch (error) {
      console.error('Error loading store hours:', error);
      showError('Failed to load store hours');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    setSaving(true);
    try {
      // Convert our format to API format
      const hoursData = dayNames.map((day) => ({
        day_of_week: day.dayOfWeek,
        open_time: hours[day.key].is_closed ? null : hours[day.key].open_time,
        close_time: hours[day.key].is_closed ? null : hours[day.key].close_time,
        is_closed: hours[day.key].is_closed,
      }));

      await storeService.updateStoreHours(storeId, { hours: hoursData });
      showSuccess('Store hours updated successfully');
    } catch (error) {
      const errorMessage =
        error.response?.data?.error?.message ||
        error.response?.data?.message ||
        'Failed to update store hours';
      showError(errorMessage);
    } finally {
      setSaving(false);
    }
  };

  const handleDayChange = (dayKey, field, value) => {
    setHours({
      ...hours,
      [dayKey]: {
        ...hours[dayKey],
        [field]: value,
      },
    });
  };

  const handleToggleClosed = (dayKey) => {
    setHours({
      ...hours,
      [dayKey]: {
        ...hours[dayKey],
        is_closed: !hours[dayKey].is_closed,
      },
    });
  };

  if (loading) {
    return <Loading fullScreen message="Loading store hours..." />;
  }

  return (
    <div className="store-hours">
      <div className="page-header">
        <div>
          <Link to="/settings">
            <Button variant="outline" size="small">← Back to Settings</Button>
          </Link>
          <h1 className="page-title">Store Hours</h1>
        </div>
      </div>

      <Card>
        <form onSubmit={handleSubmit}>
          <div className="hours-list">
            {dayNames.map((day) => (
              <div key={day.key} className="hours-row">
                <div className="day-name">
                  <label className="day-checkbox">
                    <input
                      type="checkbox"
                      checked={!hours[day.key].is_closed}
                      onChange={() => handleToggleClosed(day.key)}
                    />
                    <span>{day.label}</span>
                  </label>
                </div>
                {!hours[day.key].is_closed && (
                  <div className="time-inputs">
                    <input
                      type="time"
                      value={hours[day.key].open_time}
                      onChange={(e) => handleDayChange(day.key, 'open_time', e.target.value)}
                      className="time-input"
                    />
                    <span className="time-separator">to</span>
                    <input
                      type="time"
                      value={hours[day.key].close_time}
                      onChange={(e) => handleDayChange(day.key, 'close_time', e.target.value)}
                      className="time-input"
                    />
                  </div>
                )}
                {hours[day.key].is_closed && (
                  <span className="closed-label">Closed</span>
                )}
              </div>
            ))}
          </div>

          <div className="form-actions">
            <Button type="submit" disabled={saving}>
              {saving ? 'Saving...' : 'Save Hours'}
            </Button>
          </div>
        </form>
      </Card>
    </div>
  );
};

export default StoreHours;
