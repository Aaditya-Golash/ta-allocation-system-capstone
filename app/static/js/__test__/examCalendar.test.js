import { describe, it, beforeEach, expect, vi } from 'vitest';
import { initializeExamCalendar } from '../examCalendar';

describe('initializeExamCalendar', () => {
  beforeEach(() => {
    document.body.innerHTML = `
      <div id="calendar-days"></div>
      <div id="current-month"></div>
      <button id="prev-month">Prev</button>
      <button id="next-month">Next</button>
      <input id="exam_availability_data" value='[]' />
    `;
  });

  it('renders 42 calendar days', () => {
    initializeExamCalendar();
    const days = document.querySelectorAll('.calendar-day');
    expect(days.length).toBe(42);
  });

  it('marks exam-period dates in December 2025', () => {
    // Set to December 2025
    const originalDate = Date;
    global.Date = class extends Date {
      constructor(...args) {
        if (args.length === 0) {
          return new originalDate(2025, 11, 1); // 12/1, 2025
        }
        return new originalDate(...args);
      }
      static now() {
        return new originalDate(2025, 11, 1).getTime();
      }
    };

    initializeExamCalendar();
    const examDays = document.querySelectorAll('.calendar-day.exam-period');
    expect(examDays.length).toBeGreaterThan(0);

    // Cleanup Date override
    global.Date = originalDate;
  });

  it('toggles availability on click and updates input', () => {
    const OriginalDate = global.Date; // Save original

    global.Date = class extends OriginalDate {
        constructor(...args) {
        if (args.length === 0) {
            return new OriginalDate(2025, 11, 8); // 12/8, 2025
        }
        return new OriginalDate(...args);
        }
    };

    const input = document.getElementById('exam_availability_data');
    input.value = '[]';
    initializeExamCalendar();

    const target = document.querySelector('.calendar-day.exam-period');
    expect(target.classList.contains('unavailable')).toBe(true);

    target.click();
    expect(target.classList.contains('available')).toBe(true);
    expect(JSON.parse(input.value)).toContain(target.dataset.date);

    target.click();
    expect(target.classList.contains('unavailable')).toBe(true);
    expect(JSON.parse(input.value)).not.toContain(target.dataset.date);

    global.Date = OriginalDate; // Restore
    });


  it('does not add listeners to non-exam days', () => {
    initializeExamCalendar();
    const nonExamDay = [...document.querySelectorAll('.calendar-day')].find(
      d => !d.classList.contains('exam-period')
    );
    expect(nonExamDay).toBeDefined();

    const before = nonExamDay.className;
    nonExamDay.click(); // should not toggle anything
    expect(nonExamDay.className).toBe(before);
  });
});
