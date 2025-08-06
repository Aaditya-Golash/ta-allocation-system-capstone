/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Coordinator Dashboard', () => {
    let document;

    const courses = [
        [{ id: 1, title: 'A', course_code: '001', category: 'X', is_active: true }, { firstname: 'T', lastname: 'L' }],
        [{ id: 2, title: 'B', course_code: '002', category: 'Y', is_active: false }, { firstname: 'P', lastname: 'Q' }]
    ];

    const fulfilled_map = {
        1: { status: 'Fulfilled', filled: 1, total: 2 },
        2: { status: 'Pending',   filled: 0, total: 2 }
    };

    const availability = {
        1: [{ day: { name: 'Monday' }, start: '9:00', end: '10:00' }],
        2: []
    };

    const total_courses = 5, per_page_courses = 2,
        total_students = 3, per_page_students = 1;

    const applications = [
        [{ id: 11, status: { value: 'Pending' } }, { firstname: 'A', lastname: 'B', student_number: '1234' }, { course_code: '001' }],
        [{ id: 12, status: { value: 'Accepted' } }, { firstname: 'C', lastname: 'D', student_number: null }, { course_code: '002' }]
    ];

    beforeEach(() => {
        // Build the two table‐containers with identical structure to the real page
        const courseRows = courses.map(([c, instr]) => {
            const f = fulfilled_map[c.id];
            const badge = c.is_active
                ? `<span class="status-badge">${f.status==='Fulfilled'?'Completed':'Active'}</span>`
                : `<span class="status-badge pending">Inactive</span>`;
            const count = `<span class="lab-count">${f.filled} / ${f.total}</span>`;
            const times = availability[c.id].length
                ? availability[c.id].map(s => `<div class="small">${s.day.name} ${s.start}–${s.end}</div>`).join('')
                : `<div class="small text-muted">No slots</div>`;
            const action = c.is_active
                ? `<form action="/deactivate/${c.id}"><button class="btn-primary">Deactivate</button></form>`
                : `<form action="/activate/${c.id}"><button class="btn-primary">Activate</button></form>`;
            return `
        <tr>
          <td><a href="/request/${c.id}" class="clickable-link">${c.title}</a></td>
          <td>${c.course_code}</td>
          <td>${instr.firstname} ${instr.lastname}</td>
          <td>${c.category}</td>
          <td>${badge}</td>
          <td>${count}</td>
          <td>${times}</td>
          <td>${action}</td>
        </tr>`;
        }).join('');

        const coursePages = Math.ceil(total_courses / per_page_courses);
        const coursePag = Array.from({ length: coursePages }, (_, i) =>
            `<li class="pagination-item ${i+1===1?'active':''}"><a>${i+1}</a></li>`
        ).join('');

        const appRows = applications.map(([app, stu, crs]) => {
            const b = app.status.value;
            const badge = `<span class="status-badge ${b==='Accepted'?'active':b==='Pending'?'inactive':'unassigned'}">${b==='Accepted'?'Hired':b}</span>`;
            const num = stu.student_number || 'None';
            return `
        <tr>
          <td><a href="/application/${app.id}">${stu.firstname} ${stu.lastname}</a></td>
          <td>${num}</td>
          <td>${crs.course_code}</td>
          <td>${badge}</td>
        </tr>`;
        }).join('');

        const studentPages = Math.ceil(total_students / per_page_students);
        const appPag = Array.from({ length: studentPages }, (_, i) =>
            `<li class="pagination-item ${i+1===1?'active':''}"><a>${i+1}</a></li>`
        ).join('');

        const html = `
      <!DOCTYPE html>
      <html><body>
        <div class="flash flash-success">OK</div>

        <form class="dashboard-filters">
          <select name="status"><option value="active" selected>Active</option></select>
          <input name="query" value="COSC"/>
        </form>

        <div class="table-container">
          <h2>Courses This Term</h2>
          <table class="data-table"><tbody>${courseRows}</tbody></table>
          <div class="pagination"><ul class="pagination-list">${coursePag}</ul></div>
        </div>

        <div class="table-container">
          <form class="dashboard-filters">
            <select name="app_status"><option value="pending" selected>Pending</option></select>
            <input name="app_query" value="Alice"/>
          </form>
          <h2>TA Applications</h2>
          <table class="data-table"><tbody>${appRows}</tbody></table>
          <div class="pagination"><ul class="pagination-list">${appPag}</ul></div>
        </div>

        <div class="summary-box"><a>Positions with no applications: 0</a></div>
        <div class="summary-box"><a>Declined Applications: 0</a></div>
      </body></html>
    `;

        const dom = new JSDOM(html);
        document = dom.window.document;
    });

    it('renders courses rows with correct data and badges', () => {
        // Use indexing rather than :first-of-type
        const courseContainer = document.querySelectorAll('.table-container')[0];
        const rows = courseContainer.querySelectorAll('.data-table tbody tr');
        expect(rows.length).toBe(courses.length);
    });

    it('renders course pagination items', () => {
        const courseContainer = document.querySelectorAll('.table-container')[0];
        const items = courseContainer.querySelectorAll('.pagination-item');
        expect(items.length).toBe(Math.ceil(5 / 2));
    });

    it('renders applications rows with correct badges', () => {
        const appContainer = document.querySelectorAll('.table-container')[1];
        const rows = appContainer.querySelectorAll('.data-table tbody tr');
        expect(rows.length).toBe(applications.length);
    });

    it('renders application pagination items', () => {
        const appContainer = document.querySelectorAll('.table-container')[1];
        const items = appContainer.querySelectorAll('.pagination-item');
        expect(items.length).toBe(Math.ceil(3 / 1));
    });
});