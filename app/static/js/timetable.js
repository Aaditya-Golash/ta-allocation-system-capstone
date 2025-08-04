export function initializeAvailabilityCalendar(document) {
    const calendarBody = document.getElementById('calendar_body');
    const availabilityDataInput = document.getElementById('availability_data');
    const assignmentDataInput = document.getElementById('assignment_data');
    if (!calendarBody || !availabilityDataInput || !assignmentDataInput) return;

    let availabilityData = {};
    try {
        availabilityData = JSON.parse(availabilityDataInput.value || '{}');
    } catch {
        availabilityData = {};
    }

    let assignmentData = [];
    try {
        assignmentData = JSON.parse(assignmentDataInput.value || '[]');
    } catch {
        assignmentData = [];
    }

    // Group assignments by time slot key
    const groupedAssignments = {};
    assignmentData.forEach(item => {
        const slotKey = item.time;
        if (!groupedAssignments[slotKey]) {
            groupedAssignments[slotKey] = [];
        }
        groupedAssignments[slotKey].push(item);
    });

    const timeSlots = [
        '8:00 AM', '9:00 AM', '10:00 AM', '11:00 AM', '12:00 PM',
        '1:00 PM', '2:00 PM', '3:00 PM', '4:00 PM', '5:00 PM', '6:00 PM',
        '7:00 PM', '8:00 PM', '9:00 PM'
    ];
    const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday'];

    calendarBody.innerHTML = '';
    const labPositions = [];
    const sectionAssignments = [];

    timeSlots.forEach((time, rowIndex) => {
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

            const slotKey = `${day}_${time}`;
            if (availabilityData[slotKey]) {
                cell.classList.add('blocked');
            } else if (groupedAssignments[slotKey]) {
                cell.classList.add('lab');
                labPositions.push({ rowIndex, day });

                const assignments = groupedAssignments[slotKey];

                cell.innerHTML = '';

                assignments.forEach(assignment => {
                    const titleLabel = document.createElement('div');
                    titleLabel.className = 'lab-course-title';
                    titleLabel.textContent = assignment.course_title;
                    cell.appendChild(titleLabel);

                    sectionAssignments.push({
                        rowIndex,
                        day,
                        sectionName: assignment.section
                    });
                });
            }

            row.appendChild(cell);
        });

        calendarBody.appendChild(row);
    });

    // add section name
    sectionAssignments.forEach(({ rowIndex, day, sectionName }) => {
        const belowRow = calendarBody.children[rowIndex + 1];
        if (!belowRow) return;

        const belowCell = Array.from(belowRow.children).find(c => c.dataset.day === day);
        if (belowCell) {
            belowCell.classList.add('lab-section-cell');

            const sectionLabel = document.createElement('div');
            sectionLabel.className = 'lab-section-label';
            sectionLabel.textContent = sectionName;
            belowCell.appendChild(sectionLabel);
        }
    });

    // Add styling class lab-above to below row cells with sections
    labPositions.forEach(({ rowIndex, day }) => {
        const belowRow = calendarBody.children[rowIndex + 1];
        if (!belowRow) return;
        const belowCell = Array.from(belowRow.children).find(c => c.dataset.day === day);
        if (belowCell) {
            belowCell.classList.add('lab-above');
        }
    });

    availabilityDataInput.value = JSON.stringify(availabilityData);
}