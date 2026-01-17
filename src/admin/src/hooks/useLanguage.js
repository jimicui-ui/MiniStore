import { useLanguage as useLanguageContext } from '../context/LanguageContext';

/**
 * Custom hook for language management
 * Re-exports useLanguage from LanguageContext for convenience
 */
export const useLanguage = useLanguageContext;
