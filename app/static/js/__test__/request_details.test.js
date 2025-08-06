/**
 * @vitest-environment jsdom
 */

import { describe, it, expect } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Request Details Page', () => {
    let document;

    const course = {
        course_code: 'COSC101',
        title: 'Intro to CS',
        section: '001',
        term: '2025W1',
        id: 42
    };
    const instructor = { firstname: 'Jane', lastname: 'Doe', email: 'jane.doe@example.com' };
    const requestTrue = {
        num_tas: 3,
        must_have_taken: true,
        min_grade: 'B+',
        how_recent: '2 years',
        academic_level: 'Undergraduate',
        has_tad_before: 'yes',
        preferred_students: 'Alice, Bob',
        min_rating: '4.5'
    };
    const requestFalse = {
        ...requestTrue,
        must_have_taken: false,
        has_tad_before: 'no'
    };

    function renderHtml(ctx) {
        const { user_role, course, instructor, request } = ctx;

        return `
      <div class="course-container compact">
        <p><strong>Course:</strong> ${course.course_code} - ${course.title}</p>
        <p><strong>Section:</strong> ${course.section}</p>
        <p><strong>Instructor:</strong> ${instructor.firstname} ${instructor.lastname}</p>
        <p><strong>Term:</strong> ${course.term}</p>
      </div>

      <div class="course-container">
        <p><strong>Number of Requested TAs:</strong> ${request.num_tas}</p>
        <p><strong>Student must have taken course before:</strong>
            ${['True','true','yes',true].includes(request.must_have_taken) ? 'Yes' : 'No'}
        </p>
        <p><strong>Minimum Grade in Course:</strong> ${request.min_grade}</p>
        <p><strong>Recency (taken within):</strong> ${request.how_recent}</p>
        <p><strong>Academic Level:</strong> ${request.academic_level}</p>
        <p><strong>TA Experience Preferred:</strong>
            ${['True','true','yes',true].includes(request.has_tad_before) ? 'Yes' : 'No'}
        </p>
        <p><strong>Preferred Students:</strong> ${request.preferred_students}</p>
        <p><strong>Minimum TA Rating:</strong> ${request.min_rating}</p>
      </div>

      ${user_role === 'scheduler' ? `
      <div class="button-group">
        <form method="POST" action="/delete/${course.id}">
          <button type="submit">Delete Request</button>
        </form>
        <a href="mailto:${instructor.email}">Contact Professor</a>
        <a href="/edit/${course.id}">Edit Request</a>
        <a href="/schedule/${course.id}">Assign TAs</a>
      </div>
      ` : ''}
    `;
    }

    it('displays course and instructor info correctly', () => {
        const html = renderHtml({ user_role: 'student', course, instructor, request: requestTrue });
        const dom = new JSDOM(html);
        document = dom.window.document;

        const compact = document.querySelector('.course-container.compact');
        expect(compact.textContent).toContain(`Course: ${course.course_code} - ${course.title}`);
        expect(compact.textContent).toContain(`Section: ${course.section}`);
        expect(compact.textContent).toContain(`Instructor: ${instructor.firstname} ${instructor.lastname}`);
        expect(compact.textContent).toContain(`Term: ${course.term}`);
    });

    it('renders TA requirements with Yes/No correctly when true', () => {
        const html = renderHtml({ user_role: 'student', course, instructor, request: requestTrue });
        const dom = new JSDOM(html);
        document = dom.window.document;

        const reqSection = document.querySelectorAll('.course-container')[1];
        const lines = Array.from(reqSection.querySelectorAll('p')).map(p => p.textContent.trim());

        expect(lines).toContain(`Number of Requested TAs: ${requestTrue.num_tas}`);
        expect(lines.some(l => /Student must have taken course before:\s*Yes/.test(l))).toBe(true);
        expect(lines).toContain(`Minimum Grade in Course: ${requestTrue.min_grade}`);
        expect(lines).toContain(`Recency (taken within): ${requestTrue.how_recent}`);
        expect(lines).toContain(`Academic Level: ${requestTrue.academic_level}`);
        expect(lines.some(l => /TA Experience Preferred:\s*Yes/.test(l))).toBe(true);
    });

    it('renders TA requirements with Yes/No correctly when false', () => {
        const html = renderHtml({ user_role: 'student', course, instructor, request: requestFalse });
        const dom = new JSDOM(html);
        document = dom.window.document;

        const reqSection = document.querySelectorAll('.course-container')[1];
        const lines = Array.from(reqSection.querySelectorAll('p')).map(p => p.textContent.trim());

        expect(lines.some(l => /Student must have taken course before:\s*No/.test(l))).toBe(true);
        expect(lines.some(l => /TA Experience Preferred:\s*No/.test(l))).toBe(true);
    });

    it('shows action buttons only for scheduler role', () => {
        const htmlSched = renderHtml({ user_role: 'scheduler', course, instructor, request: requestTrue });
        let dom = new JSDOM(htmlSched);
        document = dom.window.document;
        expect(document.querySelector('.button-group')).toBeTruthy();

        const htmlNon = renderHtml({ user_role: 'student', course, instructor, request: requestTrue });
        dom = new JSDOM(htmlNon);
        document = dom.window.document;
        expect(document.querySelector('.button-group')).toBeNull();
    });
});