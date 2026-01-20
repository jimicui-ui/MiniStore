import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { useLanguage } from '../../context/LanguageContext';
import './Header.css';

const Header = ({ onMenuClick }) => {
  const { user, logout } = useAuth();
  const { language, setLanguage } = useLanguage();

  return (
    <header className="header">
      <div className="header-left">
        <button type="button" className="menu-button" onClick={onMenuClick} aria-label="Menu">☰</button>
        <Link to="/pos" className="logo">MiniStore Cashier</Link>
      </div>
      <div className="header-right">
        <select value={language} onChange={(e) => setLanguage(e.target.value)} className="language-select">
          <option value="en">English</option>
          <option value="fr">Français</option>
          <option value="zh">中文</option>
        </select>
        {user && (
          <div className="user-menu">
            <span className="user-name">{user.display_name || user.email}</span>
            <button type="button" onClick={() => logout()} className="logout-button">Logout</button>
          </div>
        )}
      </div>
    </header>
  );
};

export default Header;
