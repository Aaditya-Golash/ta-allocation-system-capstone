import { describe, it, expect, beforeEach, vi } from 'vitest';
import { validatePreferencesAndAvailability } from '../validateProfile';

describe('validatePreferencesAndAvailability', () => {
  beforeEach(() => {
    // Set up DOM
    document.body.innerHTML = `
      <select id="first_preference"><option value="COSC101" selected>COSC101</option></select>
      <select id="second_preference"><option value="COSC102" selected>COSC102</option></select>
      <select id="third_preference"><option value="COSC103" selected>COSC103</option></select>
      <input id="availability_data" value='{"monday_9:00 AM": true}' />
    `;
    vi.spyOn(window, 'alert').mockImplementation(() => {});
  });

  it('returns true if all preferences are unique and availability is set', () => {
    expect(validatePreferencesAndAvailability()).toBe(true);
  });

  it('returns false if preferences are not unique', () => {
  document.body.innerHTML = `
    <select id="first_preference">
      <option value="COSC101" selected>COSC101</option>
    </select>
    <select id="second_preference">
      <option value="COSC101" selected>COSC101</option>
    </select>
    <input type="hidden" id="availability_data" value='[]' />
  `;

  window.alert = vi.fn(); // Mock alert

  expect(validatePreferencesAndAvailability()).toBe(false);
  expect(window.alert).toHaveBeenCalledWith("Please select different courses for each preference.");
});

  it('returns false if availability is empty object', () => {
    document.getElementById('availability_data').value = '{}';
    expect(validatePreferencesAndAvailability()).toBe(false);
    expect(window.alert).toHaveBeenCalledWith("Please set your weekly availability before submitting your profile.");
  });

  it('returns false if availability is empty array', () => {
    document.getElementById('availability_data').value = '[]';
    expect(validatePreferencesAndAvailability()).toBe(false);
    expect(window.alert).toHaveBeenCalledWith("Please set your weekly availability before submitting your profile.");
  });

  it('returns false if availability is missing', () => {
    document.getElementById('availability_data').value = '';
    expect(validatePreferencesAndAvailability()).toBe(false);
    expect(window.alert).toHaveBeenCalledWith("Please set your weekly availability before submitting your profile.");
  });

  it('handles missing preferences gracefully', () => {
    document.getElementById('first_preference').remove();
    document.getElementById('second_preference').remove();
    expect(validatePreferencesAndAvailability()).toBe(true);
  });
});
