import { describe, it, expect, beforeEach, vi } from 'vitest';
import { initializeCalendarView, findExamAssignment } from '../timetable';

describe('Timetable Component', () => {
    let container;
    let mockExamAssignments;
    let mockUnavailableSlots;

    beforeEach(() => {
        // Setup DOM
        document.body.innerHTML = `
            <div id="calendar_body"></div>
            <input type="hidden" id="exam_assignments_data" value="[]">
            <input type="hidden" id="unavailable_data" value="{}">
        `;
        container = document.getElementById('calendar_body');

        // Mock data
        mockExamAssignments = [
            {
                title: 'Test Lab',
                course_code: 'COSC 101',
                type: 'Lab',
                day_of_week: 'Monday',
                start_time: '10:00',
                end_time: '11:00',
                location: 'Room 101',
                start_hour: 10
            },
            {
                title: 'Final Exam',
                course_code: 'COSC 102',
                type: 'Final',
                day_of_week: 'Tuesday',
                start_time: '14:00',
                end_time: '15:00',
                location: 'Room 102',
                start_hour: 14
            }
        ];

        mockUnavailableSlots = {
            'Monday_0900': true,
            'Wednesday_1400': true
        };
    });

    describe('Time Conversion', () => {
        it('should convert AM times correctly', () => {
            const result = findExamAssignment('monday', '9:00 AM', mockExamAssignments);
            expect(result).toBe(null); // No assignment at 9 AM
        });

        it('should convert PM times correctly', () => {
            const result = findExamAssignment('tuesday', '2:00 PM', mockExamAssignments);
            expect(result).toBeDefined();
            expect(result.type).toBe('Final');
        });

        it('should handle 12 PM correctly', () => {
            const result = findExamAssignment('monday', '12:00 PM', mockExamAssignments);
            expect(result).toBe(null);
        });

        it('should handle 12 AM correctly', () => {
            const result = findExamAssignment('monday', '12:00 AM', mockExamAssignments);
            expect(result).toBe(null);
        });
    });

    describe('Day Mapping', () => {
        it('should match case-insensitive day names', () => {
            const result = findExamAssignment('MONDAY', '10:00 AM', mockExamAssignments);
            expect(result).toBeDefined();
            expect(result.type).toBe('Lab');
        });

        it('should handle all weekdays', () => {
            const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'];
            days.forEach(day => {
                const result = findExamAssignment(day, '10:00 AM', mockExamAssignments);
                expect(typeof result).toBe('object'); // Could be null or assignment
            });
        });
    });

    describe('Calendar Initialization', () => {
        it('should create correct number of time slots', () => {
            initializeCalendarView(true);
            const rows = container.querySelectorAll('.calendar-row');
            expect(rows.length).toBe(14); // 8 AM to 9 PM = 14 slots
        });

        it('should create correct number of days', () => {
            initializeCalendarView(true);
            const firstRow = container.querySelector('.calendar-row');
            const cells = firstRow.querySelectorAll('.availability-cell');
            expect(cells.length).toBe(5); // Monday to Friday
        });

        it('should mark unavailable slots correctly', () => {
            document.getElementById('unavailable_data').value = JSON.stringify(mockUnavailableSlots);
            initializeCalendarView(true);
            const blockedCells = container.querySelectorAll('.availability-cell.blocked');
            expect(blockedCells.length).toBe(2);
        });
    });

    describe('Graduate vs Undergraduate View', () => {
        beforeEach(() => {
            document.getElementById('exam_assignments_data').value = JSON.stringify(mockExamAssignments);
        });

        it('should show final exams for graduate students', () => {
            initializeCalendarView(true);
            const finalExams = container.querySelectorAll('.has-exam.final');
            expect(finalExams.length).toBe(1);
        });

        it('should hide final exams for undergraduate students', () => {
            initializeCalendarView(false);
            const finalExams = container.querySelectorAll('.has-exam.final');
            expect(finalExams.length).toBe(0);
        });

        it('should show other assignments for both graduate and undergraduate students', () => {
            // Test for graduate student
            initializeCalendarView(true);
            let labAssignments = container.querySelectorAll('.has-exam.lab');
            expect(labAssignments.length).toBe(1);

            // Test for undergraduate student
            container.innerHTML = '';
            initializeCalendarView(false);
            labAssignments = container.querySelectorAll('.has-exam.lab');
            expect(labAssignments.length).toBe(1);
        });
    });

    describe('Tooltip Functionality', () => {
        beforeEach(() => {
            document.getElementById('exam_assignments_data').value = JSON.stringify(mockExamAssignments);
            initializeCalendarView(true);
        });

        it('should create tooltips for assignments', () => {
            const assignmentCell = container.querySelector('.has-exam');
            const tooltip = assignmentCell.querySelector('.exam-tooltip');
            expect(tooltip).toBeDefined();
            expect(tooltip.innerHTML).toContain('COSC 101');
        });

        it('should include all required information in tooltip', () => {
            const tooltip = container.querySelector('.exam-tooltip');
            expect(tooltip.innerHTML).toContain('Test Lab');
            expect(tooltip.innerHTML).toContain('COSC 101');
            expect(tooltip.innerHTML).toContain('10:00');
            expect(tooltip.innerHTML).toContain('Room 101');
        });
    });

    describe('Error Handling', () => {
        it('should handle invalid JSON in exam assignments', () => {
            document.getElementById('exam_assignments_data').value = 'invalid json';
            expect(() => initializeCalendarView(true)).not.toThrow();
        });

        it('should handle invalid JSON in unavailable slots', () => {
            document.getElementById('unavailable_data').value = 'invalid json';
            expect(() => initializeCalendarView(true)).not.toThrow();
        });

        it('should handle missing DOM elements gracefully', () => {
            document.body.innerHTML = '<div></div>';
            expect(() => initializeCalendarView(true)).not.toThrow();
        });
    });
}); 