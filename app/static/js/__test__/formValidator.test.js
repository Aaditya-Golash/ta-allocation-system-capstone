import { describe, it, expect } from 'vitest';
import { validateDates } from '../formValidator';

describe('Date Validation', () => {
  it('returns no error for valid dates', () => {
    const error = validateDates({
      termStart: new Date('2025-09-01'),
      termEnd: new Date('2025-12-31'),
      appStart: new Date('2024-11-01'),
      appEnd: new Date('2025-01-15'),
      selectedYear: 2025
    });

    expect(error).toBe('');
  });

  it('detects term end before start', () => {
    const error = validateDates({
      termStart: new Date('2025-12-01'),
      termEnd: new Date('2025-09-01'),
      appStart: new Date('2024-11-01'),
      appEnd: new Date('2025-01-15'),
      selectedYear: 2025
    });

    expect(error).toContain('Academic term end date must be after start date.');
  });

  it('detects app end before app start', () => {
    const error = validateDates({
      termStart: new Date('2025-09-01'),
      termEnd: new Date('2025-12-31'),
      appStart: new Date('2025-02-01'),
      appEnd: new Date('2025-01-01'),
      selectedYear: 2025
    });

    expect(error).toContain('Application end date must be after start date.');
  });

  it('detects term dates outside selected year', () => {
    const error = validateDates({
      termStart: new Date('2024-09-01'),
      termEnd: new Date('2024-12-31'),
      appStart: new Date('2024-10-01'),
      appEnd: new Date('2025-01-01'),
      selectedYear: 2025
    });

    expect(error).toContain('Academic term dates must be within the selected year (2025).');
  });

  it('detects app dates too early', () => {
    const error = validateDates({
      termStart: new Date('2025-09-01'),
      termEnd: new Date('2025-12-31'),
      appStart: new Date('2023-11-01'),
      appEnd: new Date('2024-01-15'),
      selectedYear: 2025
    });

    expect(error).toContain('Application dates must be in 2025 or 2024.');
  });
});
