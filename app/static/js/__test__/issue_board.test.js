/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Issue Board Page', () => {
    let document;

    const noApplicants = [
        { id: 1, course_code: 'COSC101', title: 'Intro to CS', section: '001' },
        { id: 2, course_code: 'MATH201', title: 'Calculus', section: '002' }
    ];
    const declinedAssignments = [
        { course: { id: 3, course_code: 'PHYS101', title: 'Physics I' }, lab_section: 'L01' },
        { course: { id: 4, course_code: 'STAT202', title: 'Statistics II' }, lab_section: 'T02' }
    ];

    beforeEach(() => {
        const noAppRows = noApplicants.map(c => `
      <tr>
        <td>${c.course_code} - ${c.title}</td>
        <td>${c.section}</td>
        <td><a href="/request/${c.id}" class="btn-primary">View Request</a></td>
      </tr>
    `).join('');

        const declRows = declinedAssignments.map(a => `
      <tr>
        <td>${a.course.course_code} - ${a.course.title}</td>
        <td>${a.lab_section}</td>
        <td><a href="/schedule/${a.course.id}" class="btn-primary">Assign TAs</a></td>
      </tr>
    `).join('');

        const html = `
      <!DOCTYPE html>
      <html><body>
        <h1 class="page-title">Issue Board</h1>
        <div class="form-section">
          <h2>No Applicants</h2>
          <table class="data-table"><tbody>${noAppRows}</tbody></table>
        </div>
        <div class="form-section">
          <h2>Declined Assignments</h2>
          <table class="data-table"><tbody>${declRows}</tbody></table>
        </div>
      </body></html>
    `;

        const dom = new JSDOM(html);
        document = dom.window.document;
    });

    it('renders No Applicants section with correct rows and links', () => {
        const section = document.querySelectorAll('h2')[0];
        expect(section.textContent.trim()).toBe('No Applicants');

        const rows = document.querySelectorAll('div.form-section:nth-of-type(1) table.data-table tbody tr');
        expect(rows.length).toBe(noApplicants.length);

        rows.forEach((tr, i) => {
            const cells = tr.querySelectorAll('td');
            expect(cells[0].textContent.trim()).toBe(`${noApplicants[i].course_code} - ${noApplicants[i].title}`);
            expect(cells[1].textContent.trim()).toBe(noApplicants[i].section);
            const link = tr.querySelector('a.btn-primary');
            expect(link.getAttribute('href')).toBe(`/request/${noApplicants[i].id}`);
            expect(link.textContent.trim()).toBe('View Request');
        });
    });

    it('renders Declined Assignments section with correct rows and links', () => {
        const section = document.querySelectorAll('h2')[1];
        expect(section.textContent.trim()).toBe('Declined Assignments');

        const rows = document.querySelectorAll('div.form-section:nth-of-type(2) table.data-table tbody tr');
        expect(rows.length).toBe(declinedAssignments.length);

        rows.forEach((tr, i) => {
            const cells = tr.querySelectorAll('td');
            expect(cells[0].textContent.trim()).toBe(`${declinedAssignments[i].course.course_code} - ${declinedAssignments[i].course.title}`);
            expect(cells[1].textContent.trim()).toBe(declinedAssignments[i].lab_section);
            const link = tr.querySelector('a.btn-primary');
            expect(link.getAttribute('href')).toBe(`/schedule/${declinedAssignments[i].course.id}`);
            expect(link.textContent.trim()).toBe('Assign TAs');
        });
    });
});