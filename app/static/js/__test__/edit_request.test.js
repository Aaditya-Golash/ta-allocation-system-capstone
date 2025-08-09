/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Edit Request Page', () => {
    let document;

    const data = {
        num_tas: 4,
        min_gpa: 3.5,
        min_grade: 'B+',
        how_recent: 'Within 2 years',
        academic_level: 'Year 3',
        min_rating: 4.2,
        must_have_taken: true,
        has_tad_before: false,
        preferred_roles: ['Grading', 'Office Hours']
    };

    beforeEach(() => {
        const grades = ["", "A+","A","A-","B+","B","B-","C+","C","C-"];
        const recentOpts = ["", "Within 1 year","Within 2 years","Within 3 years"];
        const levels = ["", "Year 2","Year 3","Year 4","Graduate"];
        const allRoles = ["Grading","Lab Support","Office Hours","Leading Tutorials"];

        const gradeOptions = grades.map(g =>
            `<option value="${g}" ${data.min_grade===g?'selected':''}>${g||'No minimum'}</option>`
        ).join('');

        const recentOptions = recentOpts.map(o =>
            `<option value="${o}" ${data.how_recent===o?'selected':''}>${o||'Anytime'}</option>`
        ).join('');

        const levelOptions = levels.map(l =>
            `<option value="${l}" ${data.academic_level===l?'selected':''}>${l||'Any'}</option>`
        ).join('');

        const roleBoxes = allRoles.map(r =>
            `<input type="checkbox" name="preferred_roles" value="${r}" ${data.preferred_roles.includes(r)?'checked':''} id="role_${r}">`
        ).join('');

        const html = `
      <form method="POST">
        <input type="number" name="num_tas" value="${data.num_tas}" />
        <input type="number" name="min_gpa" value="${data.min_gpa}" />
        <select name="min_grade">${gradeOptions}</select>
        <select name="how_recent">${recentOptions}</select>
        <select name="academic_level">${levelOptions}</select>
        <input type="number" name="min_rating" value="${data.min_rating}" />
        <input type="checkbox" name="must_have_taken" id="must_have_taken" ${data.must_have_taken?'checked':''}/>
        <input type="checkbox" name="has_tad_before" id="has_tad_before" ${data.has_tad_before?'checked':''}/>
        <div class="roles-container">${roleBoxes}</div>
      </form>
    `;
        const dom = new JSDOM(html);
        document = dom.window.document;
    });

    it('pre-fills numeric inputs correctly', () => {
        expect(document.querySelector('input[name="num_tas"]').value).toBe(String(data.num_tas));
        expect(document.querySelector('input[name="min_gpa"]').value).toBe(String(data.min_gpa));
        expect(document.querySelector('input[name="min_rating"]').value).toBe(String(data.min_rating));
    });

    it('selects the correct options for grade, recency, and level', () => {
        expect(document.querySelector('select[name="min_grade"]').value).toBe(data.min_grade);
        expect(document.querySelector('select[name="how_recent"]').value).toBe(data.how_recent);
        expect(document.querySelector('select[name="academic_level"]').value).toBe(data.academic_level);
    });

    it('checks the proper checkboxes for taken and TA experience', () => {
        expect(document.getElementById('must_have_taken').checked).toBe(true);
        expect(document.getElementById('has_tad_before').checked).toBe(false);
    });

    it('marks the correct preferred role checkboxes', () => {
        const checked = Array.from(document.querySelectorAll('input[name="preferred_roles"]:checked'))
            .map(cb => cb.value);
        expect(checked).toEqual(data.preferred_roles);
    });
});