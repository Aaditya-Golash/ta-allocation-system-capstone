// Helper function to find exam assignments
function findExamAssignment(day, time, examAssignments) {
    // Convert day to proper format for comparison (case-insensitive)
    const dayMap = {
        'monday': 'Monday',
        'tuesday': 'Tuesday', 
        'wednesday': 'Wednesday',
        'thursday': 'Thursday',
        'friday': 'Friday'
    };
    
    const dayName = dayMap[day.toLowerCase()];
    if (!dayName) return null;
    
    // Convert time string to hour for comparison (e.g., "2:00 PM" -> 14)
    const timeMatch = time.match(/(\d+):(\d+)\s*(AM|PM)/);
    if (!timeMatch) return null;
    
    let hour = parseInt(timeMatch[1]);
    const period = timeMatch[3];
    
    // Convert to 24-hour format
    if (period === 'PM' && hour !== 12) {
        hour += 12;
    } else if (period === 'AM' && hour === 12) {
        hour = 0;
    }
    
    // Find exam assignments that match this day and time
    const result = examAssignments.find(exam => {
        // Check if day matches
        if (exam.day_of_week !== dayName) return false;
        // Check if time slot matches (within the hour)
        if (exam.start_hour === hour) return true;
        return false;
    });
    
    return result || null; // Return null instead of undefined
}

// Main calendar initialization function
function initializeCalendarView(isGraduate) {
    const calendarBody = document.getElementById('calendar_body');
    const examAssignmentsInput = document.getElementById('exam_assignments_data');
    const unavailableInput = document.getElementById('unavailable_data');
    
    // Check if required DOM elements exist
    if (!calendarBody) {
        console.error('Calendar body element not found');
        return;
    }
    
    // Load exam assignments data
    let examAssignments = [];
    try {
        examAssignments = JSON.parse(examAssignmentsInput?.value || '[]');
        if (!isGraduate) {
            examAssignments = examAssignments.filter(exam => exam.type !== 'Final');
        }
    } catch (e) {
        console.error('Error parsing exam assignments:', e);
    }
    
    // Load unavailable slots data
    let unavailableSlots = {};
    try {
        unavailableSlots = JSON.parse(unavailableInput?.value || '{}');
    } catch (e) {
        console.error('Error parsing unavailable slots:', e);
    }
    
    const timeSlots = [
        '8:00 AM', '9:00 AM', '10:00 AM', '11:00 AM', '12:00 PM',
        '1:00 PM', '2:00 PM', '3:00 PM', '4:00 PM', '5:00 PM', '6:00 PM',
        '7:00 PM', '8:00 PM', '9:00 PM'
    ];
    
    const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'];
    
    timeSlots.forEach(time => {
        const row = document.createElement('div');
        row.className = 'calendar-row';
        
        const timeCell = document.createElement('div');
        timeCell.className = 'time-cell';
        timeCell.textContent = time;
        row.appendChild(timeCell);
        
        days.forEach(day => {
            const cell = document.createElement('div');
            cell.className = 'availability-cell';
            cell.dataset.day = day;
            cell.dataset.time = time;
            
            // Check if this slot has an exam assignment
            const examAssignment = findExamAssignment(day, time, examAssignments);
            if (examAssignment) {
                cell.classList.add('has-exam', examAssignment.type.toLowerCase());
                cell.textContent = examAssignment.type.charAt(0).toUpperCase();
                
                // Add tooltip
                const tooltip = document.createElement('div');
                tooltip.className = 'exam-tooltip';
                tooltip.innerHTML = `
                    <h4>${examAssignment.title}</h4>
                    <p><strong>Course:</strong> ${examAssignment.course_code}</p>
                    <p><strong>Time:</strong> ${examAssignment.start_time} - ${examAssignment.end_time}</p>
                    ${examAssignment.location ? `<p><strong>Location:</strong> ${examAssignment.location}</p>` : ''}
                `;
                cell.appendChild(tooltip);
            } else {
                // Check if this slot is unavailable
                const timeMatch = time.match(/(\d+):(\d+)\s*(AM|PM)/);
                if (timeMatch) {
                    let hour = parseInt(timeMatch[1]);
                    const period = timeMatch[3];
                    
                    // Convert to 24-hour format
                    if (period === 'PM' && hour !== 12) {
                        hour += 12;
                    } else if (period === 'AM' && hour === 12) {
                        hour = 0;
                    }
                    
                    // Format with leading zero
                    const formattedHour = hour.toString().padStart(2, '0');
                    const slotKey = `${day.charAt(0).toUpperCase() + day.slice(1)}_${formattedHour}00`;
                    
                    if (unavailableSlots[slotKey]) {
                        cell.classList.add('blocked');
                    }
                }
            }
            row.appendChild(cell);
        });
        calendarBody.appendChild(row);
    });
}

// Export for tests (ES6 modules)
export { findExamAssignment, initializeCalendarView };

// Make available globally for browser usage
if (typeof window !== 'undefined') {
    window.findExamAssignment = findExamAssignment;
    window.initializeCalendarView = initializeCalendarView;
} 