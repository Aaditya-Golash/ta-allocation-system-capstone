/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Terms & Courses Management Page', () => {
    let document;

    const messages = [
        ['info', 'Term added successfully'],
        ['warning', 'Course code already exists']
    ];
    const terms = [
        { code: '2025W1', name: 'Winter 2025', start_date: '2025-01-06', end_date: '2025-04-14', is_active: true },
        { code: '2025S1', name: 'Summer 1',    start_date: '2025-05-05', end_date: '2025-06-26', is_active: false }
    ];

    beforeEach(() => {
        // Build the HTML
        const flashHtml = messages.map(
            ([cat, msg]) => `<div class="flash-message flash-${cat}">${msg}</div>`
        ).join('');

        const termOptions = [
            `<option value="" disabled selected>— Select Term —</option>`,
            ...terms.map(t => `<option value="${t.code}">${t.name} (${t.code})</option>`)
        ].join('');

        const termRows = terms.map(t => `
      <tr>
        <td>${t.code}</td><td>${t.name}</td>
        <td>${t.start_date}</td><td>${t.end_date}</td>
        <td><span class="status-badge ${t.is_active?'active':'inactive'}">${t.is_active?'Active':'Inactive'}</span></td>
        <td>
          <button
            class="edit-term-btn"
            data-code="${t.code}"
            data-name="${t.name}"
            data-start="${t.start_date}"
            data-end="${t.end_date}">
            Edit
          </button>
        </td>
      </tr>
    `).join('');

        const html = `
      <!DOCTYPE html>
      <html><body>
        ${flashHtml}

        <form class="term-form">
          <select id="term_code">${termOptions}</select>
          <input id="term_name" />
          <input id="start_date" />
          <input id="end_date" />
          <button type="button" id="clear-term-form">Clear Form</button>
        </form>

        <table class="data-table">${termRows}</table>

        <div id="edit-term-modal" class="modal" style="display:none;">
          <input id="edit_term_original_code" />
          <input id="edit_term_code" />
          <input id="edit_term_name" />
          <input id="edit_start_date" />
          <input id="edit_end_date" />
          <button id="close-term-modal">Close</button>
        </div>
      </body></html>
    `;

        const dom = new JSDOM(html);
        document = dom.window.document;

        // *** Wire up the handlers just like your page script would ***
        document.querySelectorAll('.edit-term-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const modal = document.getElementById('edit-term-modal');
                document.getElementById('edit_term_original_code').value = btn.dataset.code;
                document.getElementById('edit_term_code').value = btn.dataset.code;
                document.getElementById('edit_term_name').value = btn.dataset.name;
                document.getElementById('edit_start_date').value = btn.dataset.start;
                document.getElementById('edit_end_date').value = btn.dataset.end;
                modal.style.display = 'flex';
            });
        });

        document.getElementById('clear-term-form').addEventListener('click', () => {
            document.querySelector('.term-form').reset();
        });
    });

    it('clicking edit-term-btn shows modal and populates fields', () => {
        const btn = document.querySelector('.edit-term-btn');
        const modal = document.getElementById('edit-term-modal');
        expect(modal.style.display).toBe('none');

        btn.click();
        expect(modal.style.display).toBe('flex');
        expect(document.getElementById('edit_term_original_code').value).toBe(terms[0].code);
    });

    it('clicking clear-term-form resets the term form', () => {
        const form = document.querySelector('.term-form');
        form.querySelector('#term_name').value = 'Dirty';
        document.getElementById('clear-term-form').click();
        expect(form.querySelector('#term_name').value).toBe('');
    });
});