import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { useNavigate } from 'react-router-dom';
import { useToast } from '../context/ToastContext';
import './Settings.css';

const BOH_NEW_ORDER_SOUND_KEY = 'boh_new_order_sound';

const Settings = () => {
  const { user, logout } = useAuth();
  const { language, setLanguage } = useLanguage();
  const navigate = useNavigate();
  const { showSuccess } = useToast();
  const [newOrderSound, setNewOrderSound] = useState(() => {
    const stored = localStorage.getItem(BOH_NEW_ORDER_SOUND_KEY);
    return stored === null ? true : stored === 'true';
  });

  useEffect(() => {
    localStorage.setItem(BOH_NEW_ORDER_SOUND_KEY, String(newOrderSound));
  }, [newOrderSound]);

  const handleLogout = async () => {
    await logout();
    showSuccess('Logged out successfully');
    navigate('/login');
  };

  return (
    <div className="settings-page">
      <h1>Settings</h1>
      
      <div className="settings-section">
        <h2>Prep Queue</h2>
        <label className="settings-toggle">
          <input
            type="checkbox"
            checked={newOrderSound}
            onChange={(e) => setNewOrderSound(e.target.checked)}
          />
          <span>Play sound when new orders arrive</span>
        </label>
      </div>

      <div className="settings-section">
        <h2>Language</h2>
        <select value={language} onChange={(e) => setLanguage(e.target.value)} className="language-select">
          <option value="en">English</option>
          <option value="fr">Français</option>
          <option value="zh">中文</option>
        </select>
      </div>

      <div className="settings-section">
        <h2>User Information</h2>
        <div className="user-info">
          <p><strong>Name:</strong> {user?.name || 'N/A'}</p>
          <p><strong>Email:</strong> {user?.email || 'N/A'}</p>
        </div>
      </div>

      <div className="settings-section">
        <button onClick={handleLogout} className="btn-logout">
          Logout
        </button>
      </div>
    </div>
  );
};

export default Settings;
