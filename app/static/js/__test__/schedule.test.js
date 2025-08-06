/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach, vi } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Schedule Page JS Logic', () => {
    let window, document, dom, saveBanner;

    // Replicate the core JS functions from schedule.html
    function getSpan(day, hour) {
        let up = 0, down = 0;
        while (window.availableSlots.some(([d,h]) => d===day && h===hour-up-1)) up++;
        while (window.availableSlots.some(([d,h]) => d===day && h===hour+down+1)) down++;
        const hours = [];
        for (let h = hour - up; h <= hour + down; h++) {
            hours.push(h);
        }
        return hours;
    }

    function hasStudentConflict(student_id, day, hour) {
        const slots = window.studentSchedules[student_id] || [];
        for (const s of slots) {
            const slotDay = ['Monday','Tuesday','Wednesday','Thursday','Friday'].indexOf(s.day);
            if (slotDay !== day) continue;
            const start = +s.start.split(':')[0];
            const end = +s.end.split(':')[0];
            if (hour >= start && hour < end) {
                return { start, end };
            }
        }
        return null;
    }

    function studentHasConflictInSpan(student_id, day, baseHour) {
        const spanHours = getSpan(day, baseHour);
        for (const h of spanHours) {
            if (hasStudentConflict(student_id, day, h)) {
                return true;
            }
        }
        return false;
    }

    function showFlash(text, isSuccess = true, duration = 100) {
        saveBanner.textContent = text;
        saveBanner.className = 'flash-message ' + (isSuccess ? 'flash-success' : 'flash-error');
        saveBanner.style.display = 'block';
        clearTimeout(saveBanner._timeout);
        saveBanner._timeout = setTimeout(() => {
            saveBanner.style.display = 'none';
        }, duration);
    }

    beforeEach(() => {
        const html = `
      <div id="saveBanner" class="flash-message flash-success" style="display:none"></div>
      <!-- schedule cell -->
      <div class="schedule-cell droppable available" data-day="0" data-hour="9" style="height:20px;"></div>
      <!-- applicant list -->
      <ul id="firstChoices">
        <li class="draggable" data-id="1">Alice — 2 year</li>
      </ul>
    `;
        dom = new JSDOM(html, { runScripts: 'dangerously', resources: 'usable' });
        window = dom.window;
        document = window.document;
        global.window = window;
        global.document = document;
        saveBanner = document.getElementById('saveBanner');

        // Set up data
        window.availableSlots = [[0, 9], [0, 10]];
        window.studentSchedules = {
            1: [ { day: 'Monday', start: '9:00', end: '11:00' } ]
        };
    });

    it('getSpan returns correct contiguous hours', () => {
        // availableSlots [0,9],[0,10] so getSpan(0,9) => [9,10]
        expect(getSpan(0, 9)).toEqual([9, 10]);
        // for 10: availableSlots: prev and next nonexistent
        expect(getSpan(0, 10)).toEqual([9, 10]);
    });

    it('hasStudentConflict detects conflict', () => {
        // studentSchedules[1] has 9-11 on Monday (day=0)
        const conflict = hasStudentConflict(1, 0, 9);
        expect(conflict).toEqual({ start: 9, end: 11 });
        const noConflict = hasStudentConflict(1, 0, 8);
        expect(noConflict).toBeNull();
    });

    it('studentHasConflictInSpan uses span', () => {
        // span for (0,9)=>[9,10], both conflict since student is scheduled until 11
        expect(studentHasConflictInSpan(1, 0, 9)).toBe(true);
        // for day=0, hour=11 (span [10,11]), 10 conflicts, 11 no => returns true
        expect(studentHasConflictInSpan(1, 0, 11)).toBe(true);
    });

    it('showFlash displays and hides banner', async () => {
        vi.useFakeTimers();
        showFlash('Test Message', false, 50);
        expect(saveBanner.textContent).toBe('Test Message');
        expect(saveBanner.className).toContain('flash-error');
        expect(saveBanner.style.display).toBe('block');
        // advance timers
        vi.advanceTimersByTime(50);
        expect(saveBanner.style.display).toBe('none');
        vi.useRealTimers();
    });
});