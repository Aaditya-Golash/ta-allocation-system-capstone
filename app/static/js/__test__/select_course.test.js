/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Select Course Page', () => {
    let dom, document;

    // Sample courses context
    const courses = [
        { id: 101, course_code: 'COSC101', title: 'Intro to CS' },
        { id: 202, course_code: 'MATH201', title: 'Calculus II' },
    ];

    beforeEach(() => {
        // Render a minimal version of the page
        const optionsHtml = [
            `<option value="">-- select a course --</option>`,
            ...courses.map(c =>
                `<option value="${c.id}">${c.course_code} – ${c.title}</option>`
            )
        ].join('');

        const html = `
      <!DOCTYPE html>
      <html>
        <body>
          <h2 class="form-title">Choose Course to Schedule</h2>
          <form method="POST">
            <label class="form-label">Course</label>
            <select name="course_id" class="form-select" required>
              ${optionsHtml}
            </select>
            <button type="submit" class="submit-button">Next →</button>
          </form>
        </body>
      </html>
    `;

        dom = new JSDOM(html, { url: 'http://localhost' });
        document = dom.window.document;
    });

    it('renders the form title', () => {
        const title = document.querySelector('.form-title').textContent.trim();
        expect(title).toBe('Choose Course to Schedule');
    });

    it('includes a select with the correct number of options', () => {
        const select = document.querySelector('select[name="course_id"]');
        const opts = Array.from(select.options).map(o => o.value);
        // first is empty, then one per course
        expect(opts).toEqual(['', ...courses.map(c => String(c.id))]);
    });

    it('renders each course option with code and title', () => {
        const options = document.querySelectorAll('select[name="course_id"] option');
        // skip the first placeholder
        courses.forEach((course, idx) => {
            const opt = options[idx + 1];
            expect(opt.value).toBe(String(course.id));
            expect(opt.textContent.trim()).toBe(`${course.course_code} – ${course.title}`);
        });
    });

    it('has a submit button with the correct label', () => {
        const btn = document.querySelector('button[type="submit"]');
        expect(btn).toBeTruthy();
        expect(btn.textContent.trim()).toBe('Next →');
    });
});