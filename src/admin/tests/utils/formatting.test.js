import { describe, it, expect } from 'vitest';
import { formatCurrency, formatDate, formatTime, formatNumber } from '../../src/utils/formatting';

describe('formatting utilities', () => {
  describe('formatCurrency', () => {
    it('should format positive numbers correctly', () => {
      expect(formatCurrency(100)).toBe('$100.00');
      expect(formatCurrency(1234.56)).toBe('$1,234.56');
      expect(formatCurrency(0)).toBe('$0.00');
    });

    it('should format negative numbers correctly', () => {
      expect(formatCurrency(-100)).toBe('-$100.00');
      expect(formatCurrency(-1234.56)).toBe('-$1,234.56');
    });

    it('should handle null and undefined', () => {
      expect(formatCurrency(null)).toBe('$0.00');
      expect(formatCurrency(undefined)).toBe('$0.00');
    });

    it('should accept custom currency', () => {
      expect(formatCurrency(100, 'EUR')).toContain('100');
    });
  });

  describe('formatDate', () => {
    it('should format date in short format', () => {
      const date = new Date('2024-01-15');
      const formatted = formatDate(date, 'short');
      expect(formatted).toContain('Jan');
      expect(formatted).toContain('2024');
    });

    it('should format date in medium format', () => {
      const date = new Date('2024-01-15');
      const formatted = formatDate(date, 'medium');
      expect(formatted).toContain('January');
      expect(formatted).toContain('2024');
    });

    it('should format date in long format', () => {
      const date = new Date('2024-01-15T10:30:00');
      const formatted = formatDate(date, 'long');
      expect(formatted).toContain('January');
      expect(formatted).toContain('2024');
    });

    it('should handle string dates', () => {
      const formatted = formatDate('2024-01-15', 'short');
      expect(formatted).toContain('Jan');
    });

    it('should return empty string for null/undefined', () => {
      expect(formatDate(null)).toBe('');
      expect(formatDate(undefined)).toBe('');
    });
  });

  describe('formatTime', () => {
    it('should format time correctly', () => {
      const date = new Date('2024-01-15T14:30:00');
      const formatted = formatTime(date);
      expect(formatted).toMatch(/\d{1,2}:\d{2}/);
    });

    it('should handle string dates', () => {
      const formatted = formatTime('2024-01-15T14:30:00');
      expect(formatted).toMatch(/\d{1,2}:\d{2}/);
    });

    it('should return empty string for null/undefined', () => {
      expect(formatTime(null)).toBe('');
      expect(formatTime(undefined)).toBe('');
    });
  });

  describe('formatNumber', () => {
    it('should format numbers with commas', () => {
      expect(formatNumber(1000)).toBe('1,000');
      expect(formatNumber(1234567)).toBe('1,234,567');
      expect(formatNumber(0)).toBe('0');
    });

    it('should handle null and undefined', () => {
      expect(formatNumber(null)).toBe('0');
      expect(formatNumber(undefined)).toBe('0');
    });
  });
});
