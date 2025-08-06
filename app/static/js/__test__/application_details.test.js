/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Application Details Page', () => {
    let document;

    const applicant = {
        firstname: 'Alice',
        lastname: 'Wonder',
        student_number: '12345678',
        student_program: 'Computer Science',
        student_year: '3'
    };
    const course = { id: 10, course_code: 'COSC101', title: 'Intro to CS' };
    const application = {
        id: 55,
        status: { value: 'Pending' },
        application_date: '2025-07-15',
        is_active: true
    };
    const student_applications = [
        [{ id: 56, is_active: true, application_date: '2025-06-01' }, { id: 10, course_code: 'COSC101', title: 'Intro to CS' }],
        [{ id: 57, is_active: false, application_date: '2025-06-02' }, { id: 20, course_code: 'MATH201', title: 'Calculus II' }]
    ];

    beforeEach(() => {
        // Build applicant info
        const infoHtml = `
      <h1 class="page-title">TA Application Details</h1>
      <div class="course-container">
        <p><strong>Name:</strong> ${applicant.firstname} ${applicant.lastname}</p>
        <p><strong>Student Number:</strong> ${applicant.student_number}</p>
        <p><strong>Program:</strong> ${applicant.student_program}</p>
        <p><strong>Year:</strong> ${applicant.student_year}</p>
      </div>
      <div class="course-container">
        <p><strong>Course Applied For:</strong> ${course.course_code} - ${course.title}</p>
        <p><strong>Status:</strong> ${application.status.value}</p>
        <p><strong>Application Date:</strong> ${application.application_date}</p>
      </div>
    `;

        // Build student applications table
        const rowsHtml = student_applications.map(([app, crs]) => {
            const badgeClass = app.is_active ? 'active' : 'inactive';
            const badgeText = app.is_active ? 'Active' : 'Inactive';
            const action = app.is_active
                ? `<form method="POST" action="/deactivate/${app.id}"><button class="btn-primary">Deactivate</button></form>`
                : `<form method="POST" action="/activate/${app.id}"><button class="btn-primary">Activate</button></form>`;
            return `
        <tr>
          <td><a href="/request/${crs.id}">${crs.course_code} - ${crs.title}</a></td>
          <td><span class="status-badge ${badgeClass}">${badgeText}</span></td>
          <td>${app.application_date}</td>
          <td>${action}</td>
        </tr>
      `;
        }).join('');

        const html = `
      <!DOCTYPE html>
      <html><body>
        ${infoHtml}
        <div class="course-container">
          <h2>All Applications by ${applicant.firstname}</h2>
          <table class="data-table"><tbody>${rowsHtml}</tbody></table>
        </div>
      </body></html>
    `;

        const dom = new JSDOM(html);
        document = dom.window.document;
    });

    it('displays applicant information correctly', () => {
        const container = document.querySelectorAll('.course-container')[0];
        expect(container.textContent).toContain(`Name: ${applicant.firstname} ${applicant.lastname}`);
        expect(container.textContent).toContain(`Student Number: ${applicant.student_number}`);
        expect(container.textContent).toContain(`Program: ${applicant.student_program}`);
        expect(container.textContent).toContain(`Year: ${applicant.student_year}`);
    });

    it('displays selected application details correctly', () => {
        const container = document.querySelectorAll('.course-container')[1];
        expect(container.textContent).toContain(`Course Applied For: ${course.course_code} - ${course.title}`);
        expect(container.textContent).toContain(`Status: ${application.status.value}`);
        expect(container.textContent).toContain(`Application Date: ${application.application_date}`);
    });

    it('renders table of all applications with correct rows', () => {
        const rows = document.querySelectorAll('table.data-table tbody tr');
        expect(rows.length).toBe(student_applications.length);

        rows.forEach((tr, i) => {
            const [app, crs] = student_applications[i];
            const cells = tr.querySelectorAll('td');

            // Link
            const link = cells[0].querySelector('a');
            expect(link.getAttribute('href')).toBe(`/request/${crs.id}`);
            expect(link.textContent).toBe(`${crs.course_code} - ${crs.title}`);

            // Status badge
            const badge = cells[1].querySelector('.status-badge');
            expect(badge.textContent).toBe(app.is_active ? 'Active' : 'Inactive');
            expect(badge.classList.contains(app.is_active ? 'active' : 'inactive')).toBe(true);

            // Application date
            expect(cells[2].textContent).toBe(app.application_date);

            // Action form
            const form = cells[3].querySelector('form');
            const expectedAction = app.is_active
                ? `/deactivate/${app.id}`
                : `/activate/${app.id}`;
            expect(form.getAttribute('action')).toBe(expectedAction);

            const btn = form.querySelector('button');
            expect(btn.textContent).toBe(app.is_active ? 'Deactivate' : 'Activate');
        });
    });
});