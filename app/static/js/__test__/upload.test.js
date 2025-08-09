/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Upload Page', () => {
    let dom, document;

    // Sample context variables
    const messages = [
        ['success', 'File uploaded successfully.'],
        ['error', 'Invalid CSV format.']
    ];
    const terms = [
        { code: '2025W1' },
        { code: '2025S1' }
    ];
    const tempFilename = 'upload123.csv';
    const uploadAction = '/coordinator/upload_courses';
    const templateHref = '/static/csv_templates/courses_template.csv';

    beforeEach(() => {
        // Build flash messages HTML
        const flashHtml = messages.map(
            ([cat, msg]) => `<div class="flash-message flash-${cat}">${msg}</div>`
        ).join('');

        // Build term options
        const termOptions = [
            `<option value=""> -- Please select a term --</option>`,
            ...terms.map(t => `<option value="${t.code}">${t.code}</option>`)
        ].join('');

        // Render minimal HTML
        const html = `
      <!DOCTYPE html>
      <html>
        <body>
          ${flashHtml}
          <h2 class="section-title" id="upload-title">Upload Courses & Assignments</h2>
          
          <form 
            method="POST" 
            action="${uploadAction}" 
            enctype="multipart/form-data"
          >
            <h2 class="form-title">Upload Courses</h2>
            
            <input type="file" name="file" accept=".csv">
            
            <details class="csv-instructions">
              <summary>Click to view expected CSV format</summary>
              <div class="instructions-content">
                <p>Ensure format as specified</p>
              </div>
            </details>
            
            <a href="${templateHref}" class="template-link" download>Download CSV Template</a>
            
            <select name="term_id" id="term_select" required>
              ${termOptions}
            </select>
            
            <input type="hidden" name="filename" value="${tempFilename}">
            <button type="submit">Preview Upload</button>
          </form>
        </body>
      </html>
    `;

        dom = new JSDOM(html, { url: 'http://localhost' });
        document = dom.window.document;
    });

    it('displays flashed messages with proper classes', () => {
        const flashEls = document.querySelectorAll('.flash-message');
        expect(flashEls.length).toBe(messages.length);

        messages.forEach(([cat, msg], i) => {
            const el = flashEls[i];
            expect(el.classList.contains(`flash-${cat}`)).toBe(true);
            expect(el.textContent.trim()).toBe(msg);
        });
    });

    it('renders the correct section and form titles', () => {
        expect(document.getElementById('upload-title').textContent.trim())
            .toBe('Upload Courses & Assignments');
        expect(document.querySelector('.form-title').textContent.trim())
            .toBe('Upload Courses');
    });

    it('has a form with correct method, action, and enctype', () => {
        const form = document.querySelector('form');
        expect(form.getAttribute('method')).toBe('POST');
        expect(form.getAttribute('action')).toBe(uploadAction);
        expect(form.getAttribute('enctype')).toBe('multipart/form-data');
    });

    it('includes a file input accepting .csv', () => {
        const fileInput = document.querySelector('input[type="file"][name="file"]');
        expect(fileInput).toBeTruthy();
        expect(fileInput.getAttribute('accept')).toBe('.csv');
    });

    it('renders the CSV instructions details block', () => {
        const details = document.querySelector('details.csv-instructions');
        expect(details).toBeTruthy();
        expect(details.querySelector('summary').textContent.trim())
            .toBe('Click to view expected CSV format');
        expect(details.querySelector('.instructions-content')).toBeTruthy();
    });

    it('includes a download link for the CSV template', () => {
        const link = document.querySelector('a.template-link');
        expect(link).toBeTruthy();
        expect(link.getAttribute('href')).toBe(templateHref);
        expect(link.hasAttribute('download')).toBe(true);
        expect(link.textContent.trim()).toBe('Download CSV Template');
    });

    it('populates the term select with provided terms', () => {
        const select = document.getElementById('term_select');
        const options = Array.from(select.options).map(o => o.value);
        // The first empty option, then each term code
        expect(options).toEqual(['', ...terms.map(t => t.code)]);
    });

    it('sets the hidden filename input correctly', () => {
        const hidden = document.querySelector('input[type="hidden"][name="filename"]');
        expect(hidden).toBeTruthy();
        expect(hidden.value).toBe(tempFilename);
    });
});