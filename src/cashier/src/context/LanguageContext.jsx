import React, { createContext, useContext, useState, useEffect } from 'react';

const LanguageContext = createContext();

export const useLanguage = () => {
  const c = useContext(LanguageContext);
  if (!c) throw new Error('useLanguage must be used within LanguageProvider');
  return c;
};

export const LanguageProvider = ({ children }) => {
  const [language, setLanguage] = useState(localStorage.getItem('cashier_language') || 'en');

  useEffect(() => {
    localStorage.setItem('cashier_language', language);
  }, [language]);

  return (
    <LanguageContext.Provider value={{ language, setLanguage }}>
      {children}
    </LanguageContext.Provider>
  );
};
