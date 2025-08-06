export function initializeAvailabilityCalendar() {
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
            }

            if (groupedAssignments[slotKey]) {
                cell.classList.add('assigned');
                labPositions.push({ rowIndex, day });
            }

            cell.addEventListener('click', () => {
                if (cell.classList.contains('assigned') || cell.classList.contains('assigned-above')) return;

                const key = `${cell.dataset.day}_${cell.dataset.time}`;
                const blocked = cell.classList.toggle('blocked');
                if (blocked) {
                    availabilityData[key] = true;
                } else {
                    delete availabilityData[key];
                }
                availabilityDataInput.value = JSON.stringify(availabilityData);
            });

            row.appendChild(cell);
        });

        calendarBody.appendChild(row);
    });

    labPositions.forEach(({ rowIndex, day }) => {
        const belowRow = calendarBody.children[rowIndex + 1];
        if (!belowRow) return;
        const belowCell = Array.from(belowRow.children).find(c => c.dataset.day === day);
        if (belowCell) {
            belowCell.classList.add('assigned-above');
        }
    });

    availabilityDataInput.value = JSON.stringify(availabilityData);
}
