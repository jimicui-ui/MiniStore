import { describe, it, expect } from 'vitest';
import {
  isValidEmail,
  validatePassword,
  validateRequired,
  validateNumberRange,
} from '../../src/utils/validation';

describe('validation utilities', () => {
  describe('isValidEmail', () => {
    it('should validate correct email formats', () => {
      expect(isValidEmail('test@example.com')).toBe(true);
      expect(isValidEmail('user.name@domain.co.uk')).toBe(true);
      expect(isValidEmail('user+tag@example.com')).toBe(true);
    });

    it('should reject invalid email formats', () => {
      expect(isValidEmail('invalid')).toBe(false);
      expect(isValidEmail('@example.com')).toBe(false);
      expect(isValidEmail('test@')).toBe(false);
      expect(isValidEmail('test@.com')).toBe(false);
      expect(isValidEmail('')).toBe(false);
    });
  });

  describe('validatePassword', () => {
    it('should validate passwords with at least 8 characters', () => {
      const result = validatePassword('password123');
      expect(result.isValid).toBe(true);
      expect(result.message).toBe('');
    });

    it('should reject passwords shorter than 8 characters', () => {
      const result = validatePassword('short');
      expect(result.isValid).toBe(false);
      expect(result.message).toContain('8 characters');
    });

    it('should reject empty passwords', () => {
      const result = validatePassword('');
      expect(result.isValid).toBe(false);
      expect(result.message).toContain('required');
    });

    it('should reject null/undefined passwords', () => {
      const result1 = validatePassword(null);
      const result2 = validatePassword(undefined);
      expect(result1.isValid).toBe(false);
      expect(result2.isValid).toBe(false);
    });
  });

  describe('validateRequired', () => {
    it('should validate non-empty values', () => {
      const result = validateRequired('value', 'Field');
      expect(result.isValid).toBe(true);
      expect(result.message).toBe('');
    });

    it('should reject empty strings', () => {
      const result = validateRequired('', 'Field');
      expect(result.isValid).toBe(false);
      expect(result.message).toContain('required');
    });

    it('should reject whitespace-only strings', () => {
      const result = validateRequired('   ', 'Field');
      expect(result.isValid).toBe(false);
    });

    it('should reject null/undefined', () => {
      const result1 = validateRequired(null, 'Field');
      const result2 = validateRequired(undefined, 'Field');
      expect(result1.isValid).toBe(false);
      expect(result2.isValid).toBe(false);
    });

    it('should use default field name', () => {
      const result = validateRequired('');
      expect(result.message).toContain('This field');
    });
  });

  describe('validateNumberRange', () => {
    it('should validate numbers within range', () => {
      const result = validateNumberRange(5, 1, 10);
      expect(result.isValid).toBe(true);
      expect(result.message).toBe('');
    });

    it('should reject numbers below minimum', () => {
      const result = validateNumberRange(0, 1, 10);
      expect(result.isValid).toBe(false);
      expect(result.message).toContain('at least');
    });

    it('should reject numbers above maximum', () => {
      const result = validateNumberRange(11, 1, 10);
      expect(result.isValid).toBe(false);
      expect(result.message).toContain('at most');
    });

    it('should handle only minimum constraint', () => {
      const result1 = validateNumberRange(5, 1, undefined);
      const result2 = validateNumberRange(0, 1, undefined);
      expect(result1.isValid).toBe(true);
      expect(result2.isValid).toBe(false);
    });

    it('should handle only maximum constraint', () => {
      const result1 = validateNumberRange(5, undefined, 10);
      const result2 = validateNumberRange(11, undefined, 10);
      expect(result1.isValid).toBe(true);
      expect(result2.isValid).toBe(false);
    });

    it('should reject non-numeric values', () => {
      const result = validateNumberRange('not a number', 1, 10);
      expect(result.isValid).toBe(false);
      expect(result.message).toContain('valid number');
    });
  });
});
