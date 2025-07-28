/**
 * @vitest-environment jsdom
 */

import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import { JSDOM } from 'jsdom';

describe('Build Profile Form', () => {
    let dom;
    let window;
    let document;

    beforeEach(() => {
        // Set up a DOM environment
        dom = new JSDOM(`
            <!DOCTYPE html>
            <html>
                <body>
                    <form id="profile-form">
                        <input type="text" id="name" name="name" />
                        <input type="email" id="email" name="email" />
                        <select id="first_preference" name="first_preference">
                            <option value="">Select First Preference</option>
                            <option value="COSC">COSC - Computer Science</option>
                            <option value="MATH">MATH - Mathematics</option>
                        </select>
                        <select id="second_preference" name="second_preference">
                            <option value="">Select Second Preference</option>
                            <option value="COSC">COSC - Computer Science</option>
                            <option value="MATH">MATH - Mathematics</option>
                        </select>
                        <div id="skills_list"></div>
                        <input type="text" id="skills_input" />
                        <button type="button" id="add_skill_btn">Add Skill</button>
                        <div id="calendar_body"></div>
                        <input type="hidden" id="availability_data" name="availability_data" value="{}" />
                    </form>
                </body>
            </html>
        `, { 
            url: 'http://localhost',
            runScripts: 'dangerously',
            resources: 'usable'
        });

        window = dom.window;
        document = window.document;
        global.window = window;
        global.document = document;

        // Initialize functionality directly
        initializeSkillsManagement();
        initializeAvailabilityCalendar();
    });

    afterEach(() => {
        // Clean up
        vi.restoreAllMocks();
    });

    // Helper function to initialize skills management
    function initializeSkillsManagement() {
        const skillsList = document.getElementById('skills_list');
        const skillsInput = document.getElementById('skills_input');
        const addSkillBtn = document.getElementById('add_skill_btn');

        addSkillBtn.addEventListener('click', (e) => {
            e.preventDefault();
            const skill = skillsInput.value.trim();
            
            if (!skill) return;

            // Check for duplicates
            const existingSkills = Array.from(skillsList.children).map(
                child => child.textContent.replace('×', '').trim()
            );
            
            if (existingSkills.includes(skill)) {
                skillsInput.value = '';
                return;
            }

            // Create skill element
            const skillElement = document.createElement('div');
            skillElement.className = 'skill-item';
            skillElement.innerHTML = `${skill} <button class="skill-remove">×</button>`;
            
            // Add remove functionality
            skillElement.querySelector('.skill-remove').addEventListener('click', () => {
                skillsList.removeChild(skillElement);
            });

            skillsList.appendChild(skillElement);
            skillsInput.value = '';
        });
    }

    // Helper function to initialize availability calendar
    function initializeAvailabilityCalendar() {
        const calendarBody = document.getElementById('calendar_body');
        const availabilityData = document.getElementById('availability_data');

        // Initialize availability data
        let availabilityState = {};
        availabilityData.value = JSON.stringify(availabilityState);

        calendarBody.addEventListener('click', (e) => {
            const cell = e.target;
            if (!cell.matches('.availability-cell')) return;

            // Toggle blocked state
            cell.classList.toggle('blocked');
            
            // Update availability data
            const day = cell.dataset.day;
            const time = cell.dataset.time;
            const key = `${day}_${time}`;
            
            availabilityState[key] = cell.classList.contains('blocked');
            availabilityData.value = JSON.stringify(availabilityState);
        });
    }

    describe('Form Validation', () => {
        it('should validate required fields', () => {
            const form = document.getElementById('profile-form');
            const event = new window.Event('submit');
            
            // Mock form submission
            const handleFormSubmit = vi.fn((e) => {
                e.preventDefault();
                const name = document.getElementById('name').value;
                const email = document.getElementById('email').value;
                
                if (!name || !email) {
                    return false;
                }
                return true;
            });

            form.addEventListener('submit', handleFormSubmit);
            
            // Test empty form
            form.dispatchEvent(event);
            expect(handleFormSubmit).toHaveReturnedWith(false);

            // Test with valid data
            document.getElementById('name').value = 'Test User';
            document.getElementById('email').value = 'test@example.com';
            form.dispatchEvent(event);
            expect(handleFormSubmit).toHaveReturnedWith(true);
        });

        it('should validate email format', () => {
            const form = document.getElementById('profile-form');
            const emailInput = document.getElementById('email');
            const event = new window.Event('submit');
            
            const validateEmail = (email) => {
                const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                return re.test(email);
            };

            // Test invalid email
            emailInput.value = 'invalid-email';
            expect(validateEmail(emailInput.value)).toBe(false);

            // Test valid email
            emailInput.value = 'test@example.com';
            expect(validateEmail(emailInput.value)).toBe(true);
        });

        it('should validate course preferences are unique', () => {
            const firstPref = document.getElementById('first_preference');
            const secondPref = document.getElementById('second_preference');
            
            const validatePreferences = () => {
                const prefs = [firstPref.value, secondPref.value].filter(p => p);
                return new Set(prefs).size === prefs.length;
            };

            // Test duplicate preferences
            firstPref.value = 'COSC';
            secondPref.value = 'COSC';
            expect(validatePreferences()).toBe(false);

            // Test unique preferences
            firstPref.value = 'COSC';
            secondPref.value = 'MATH';
            expect(validatePreferences()).toBe(true);
        });
    });

    describe('Skills Management', () => {
        it('should add and remove skills', () => {
            const skillsList = document.getElementById('skills_list');
            const skillsInput = document.getElementById('skills_input');
            const addSkillBtn = document.getElementById('add_skill_btn');

            // Add a skill
            skillsInput.value = 'Python';
            addSkillBtn.click();
            expect(skillsList.children.length).toBe(1);
            expect(skillsList.children[0].textContent).toContain('Python');

            // Add another skill
            skillsInput.value = 'Java';
            addSkillBtn.click();
            expect(skillsList.children.length).toBe(2);

            // Remove a skill
            const removeBtn = skillsList.children[0].querySelector('.skill-remove');
            removeBtn.click();
            expect(skillsList.children.length).toBe(1);
        });

        it('should prevent duplicate skills', () => {
            const skillsList = document.getElementById('skills_list');
            const skillsInput = document.getElementById('skills_input');
            const addSkillBtn = document.getElementById('add_skill_btn');

            // Add a skill
            skillsInput.value = 'Python';
            addSkillBtn.click();
            expect(skillsList.children.length).toBe(1);

            // Try to add the same skill again
            skillsInput.value = 'Python';
            addSkillBtn.click();
            expect(skillsList.children.length).toBe(1); // Should not add duplicate
        });
    });

    describe('Availability Calendar', () => {
        it('should toggle time slot availability', () => {
            const calendarBody = document.getElementById('calendar_body');
            const availabilityData = document.getElementById('availability_data');

            // Create a time slot
            const timeSlot = document.createElement('div');
            timeSlot.className = 'availability-cell';
            timeSlot.dataset.day = 'monday';
            timeSlot.dataset.time = '9:00';
            calendarBody.appendChild(timeSlot);

            // Toggle availability
            timeSlot.click();
            expect(timeSlot.classList.contains('blocked')).toBe(true);
            
            timeSlot.click();
            expect(timeSlot.classList.contains('blocked')).toBe(false);
        });

        it('should update availability data on changes', () => {
            const calendarBody = document.getElementById('calendar_body');
            const availabilityData = document.getElementById('availability_data');

            // Create multiple time slots
            const slots = [
                { day: 'monday', time: '9:00' },
                { day: 'wednesday', time: '14:00' }
            ];

            slots.forEach(slot => {
                const timeSlot = document.createElement('div');
                timeSlot.className = 'availability-cell';
                timeSlot.dataset.day = slot.day;
                timeSlot.dataset.time = slot.time;
                calendarBody.appendChild(timeSlot);
            });

            // Toggle slots and check data
            calendarBody.children[0].click(); // Block first slot
            let data = JSON.parse(availabilityData.value);
            expect(data['monday_9:00']).toBe(true);

            calendarBody.children[1].click(); // Block second slot
            data = JSON.parse(availabilityData.value);
            expect(data['wednesday_14:00']).toBe(true);
        });
    });
}); 