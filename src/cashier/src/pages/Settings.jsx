import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import { storeService } from '../services/stores';
import './Settings.css';

const LANG_OPTIONS = [{ v: 'en', l: 'English' }, { v: 'fr', l: 'Français' }, { v: 'zh', l: '中文' }];

const Settings = () => {
  const { user } = useAuth();
  const { language, setLanguage } = useLanguage();
  const [storeOpen, setStoreOpen] = useState(null);
  const [supportedLangs, setSupportedLangs] = useState(['en', 'fr', 'zh']);

  useEffect(() => {
    if (!user?.store_id) return;
    storeService.isOpen(user.store_id).then((r) => setStoreOpen(r?.data?.is_open ?? r?.is_open ?? null)).catch(() => setStoreOpen(null));
  }, [user?.store_id]);

  useEffect(() => {
    if (!user?.store_id) return;
    storeService.getLanguages(user.store_id).then((list) => setSupportedLangs(Array.isArray(list) && list.length > 0 ? list : ['en', 'fr', 'zh'])).catch(() => {});
  }, [user?.store_id]);

  return (
    <div className="settings-page">
      <h1 className="page-title">Settings</h1>
      <section className="settings-section">
        <h2>Store status</h2>
        <p className="settings-store-status">
          <span className={`store-badge ${storeOpen === true ? 'store-open' : storeOpen === false ? 'store-closed' : ''}`}>
            {storeOpen === true ? 'Open' : storeOpen === false ? 'Closed' : '—'}
          </span>
        </p>
      </section>
      <section className="settings-section">
        <h2>Language</h2>
        <select value={language} onChange={(e) => setLanguage(e.target.value)}>
          {LANG_OPTIONS.filter((o) => supportedLangs.includes(o.v)).map((o) => (
            <option key={o.v} value={o.v}>{o.l}</option>
          ))}
        </select>
      </section>
      <section className="settings-section">
        <h2>Account</h2>
        <p><strong>{user?.display_name || user?.email}</strong></p>
        <p className="muted">Logout is available in the header.</p>
      </section>
    </div>
  );
};

export default Settings;
