import { describe, it, expect, beforeEach } from 'vitest';
import { initializeAvailabilityCalendar } from '../initializeAvailabilityCalendar';

describe('initializeAvailabilityCalendar', () => {
  let calendarBody, availabilityInput, assignmentInput;

  beforeEach(() => {
    document.body.innerHTML = `
      <input id="availability_data" value='{"monday_9:00 AM": true}' />
      <input id="assignment_data" value='[{"time": "tuesday_9:00 AM"}]' />
      <div id="calendar_body"></div>
    `;

    calendarBody = document.getElementById('calendar_body');
    availabilityInput = document.getElementById('availability_data');
    assignmentInput = document.getElementById('assignment_data');
  });

  it('should populate calendar with blocked and assigned cells', () => {
    initializeAvailabilityCalendar();

    const blockedCell = calendarBody.querySelector('[data-day="monday"][data-time="9:00 AM"]');
    const assignedCell = calendarBody.querySelector('[data-day="tuesday"][data-time="9:00 AM"]');
    expect(blockedCell.classList.contains('blocked')).toBe(true);
    expect(assignedCell.classList.contains('assigned')).toBe(true);
  });

  it('should toggle blocked class and update input value on click', () => {
    initializeAvailabilityCalendar();

    const targetCell = calendarBody.querySelector('[data-day="wednesday"][data-time="9:00 AM"]');
    expect(targetCell.classList.contains('blocked')).toBe(false);

    targetCell.click();

    expect(targetCell.classList.contains('blocked')).toBe(true);

    const saved = JSON.parse(availabilityInput.value);
    expect(saved['wednesday_9:00 AM']).toBe(true);

    targetCell.click();

    expect(targetCell.classList.contains('blocked')).toBe(false);
    const updated = JSON.parse(availabilityInput.value);
    expect(updated['wednesday_9:00 AM']).toBeUndefined();
  });

  it('should not toggle assigned cells', () => {
    initializeAvailabilityCalendar();

    const assignedCell = calendarBody.querySelector('[data-day="tuesday"][data-time="9:00 AM"]');
    assignedCell.click();

    // Should remain assigned and not gain 'blocked'
    expect(assignedCell.classList.contains('assigned')).toBe(true);
    expect(assignedCell.classList.contains('blocked')).toBe(false);
  });
});
