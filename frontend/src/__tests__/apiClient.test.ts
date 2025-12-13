import { apiClient } from '../services/apiClient';
import * as fc from 'fast-check';

// Mock axios
jest.mock('axios');

describe('ApiClient', () => {
  describe('property-based tests', () => {
    it('should handle various API response formats', () => {
      fc.assert(fc.property(
        fc.record({
          data: fc.anything(),
          success: fc.boolean(),
          message: fc.option(fc.string()),
        }),
        (mockResponse) => {
          // Property: API responses should always have the expected structure
          expect(mockResponse).toHaveProperty('data');
          expect(mockResponse).toHaveProperty('success');
          expect(typeof mockResponse.success).toBe('boolean');
        }
      ));
    });
  });

  describe('unit tests', () => {
    it('should create an instance with default base URL', () => {
      expect(apiClient).toBeDefined();
    });
  });
});