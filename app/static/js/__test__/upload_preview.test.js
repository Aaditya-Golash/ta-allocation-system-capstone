/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Upload Preview Page', () => {
    let dom, document;

    // sample context to simulate Jinja rendering
    const headers = ['Course Code', 'Title', 'Instructor'];
    const data = [
        { 'Course Code': 'COSC101', 'Title': 'Intro to CS', 'Instructor': 'Dr. Smith' },
        { 'Course Code': 'MATH201', 'Title': 'Calculus II' }  // missing Instructor
    ];
    const selectedTerm = '2025W1';
    const tempFilename = 'temp123.csv';

    beforeEach(() => {
        // Build a mock HTML string like Jinja would render
        const headerCells = headers.map(h => `<th>${h}</th>`).join('');
        const bodyRows = data.map(row => {
            const cells = headers.map(h => {
                const val = row[h] !== undefined ? row[h] : 'N/A';
                return `<td>${val}</td>`;
            }).join('');
            return `<tr>${cells}</tr>`;
        }).join('');

        const html = `
      <!DOCTYPE html>
      <html>
        <body>
          <h2 class="section-title">Preview Data:</h2>
          <p style="text-align: center">Please review the data below before import. The first 50 rows are shown.</p>
          
          <div class="form-container" style="margin-top: 2em; text-align: center">
            <strong>Importing courses for term: ${selectedTerm}</strong>
          </div>
          
          <div class="table-container">
            <table class="data-table">
              <thead><tr>${headerCells}</tr></thead>
              <tbody>${bodyRows}</tbody>
            </table>
            <form action="/coordinator/commit_file" method="post">
              <input type="hidden" name="filename" value="${tempFilename}">
              <button type="submit">Confirm Import</button>
            </form>
          </div>
        </body>
      </html>
    `;

        dom = new JSDOM(html, { url: 'http://localhost' });
        document = dom.window.document;
    });

    it('renders the section title and term', () => {
        const title = document.querySelector('.section-title').textContent.trim();
        expect(title).toBe('Preview Data:');

        const termText = document
            .querySelector('.form-container strong')
            .textContent.trim();
        expect(termText).toBe(`Importing courses for term: ${selectedTerm}`);
    });

    it('renders the correct headers in the table', () => {
        const ths = Array.from(document.querySelectorAll('.data-table thead th'))
            .map(el => el.textContent.trim());
        expect(ths).toEqual(headers);
    });

    it('renders the correct number of rows and cells, defaulting missing values to N/A', () => {
        const rows = document.querySelectorAll('.data-table tbody tr');
        expect(rows.length).toBe(data.length);

        rows.forEach((row, i) => {
            const cells = Array.from(row.querySelectorAll('td')).map(td => td.textContent.trim());
            // For row i, compare to expected cell values
            const expected = headers.map(h => data[i][h] ?? 'N/A');
            expect(cells).toEqual(expected);
        });
    });

    it('includes a hidden input with the temp filename and correct form action', () => {
        const form = document.querySelector('form');
        expect(form.getAttribute('action')).toContain('/coordinator/commit_file');
        expect(form.getAttribute('method').toLowerCase()).toBe('post');

        const hidden = form.querySelector('input[type="hidden"][name="filename"]');
        expect(hidden).toBeTruthy();
        expect(hidden.value).toBe(tempFilename);
    });
});