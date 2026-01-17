import React, { createContext, useContext, useState, useEffect } from 'react';

const LanguageContext = createContext();

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};

export const LanguageProvider = ({ children }) => {
  const [language, setLanguage] = useState(
    localStorage.getItem('language') || 'en'
  );
  const [labels, setLabels] = useState({});

  useEffect(() => {
    localStorage.setItem('language', language);
    // Load UI labels when language changes
    // This will be implemented when UI label service is ready
  }, [language]);

  const value = {
    language,
    setLanguage,
    labels,
    setLabels,
  };

  return (
    <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>
  );
};
