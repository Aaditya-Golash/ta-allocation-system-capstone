// Skills Management
function initializeSkillsManagement() {
    const skillsList = document.getElementById('skills_list');
    const skillsInput = document.getElementById('skills_input');
    const addSkillBtn = document.getElementById('add_skill_btn');

    if (!skillsList || !skillsInput || !addSkillBtn) return;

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

// Availability Calendar
function initializeAvailabilityCalendar() {
    const calendarBody = document.getElementById('calendar_body');
    const availabilityData = document.getElementById('availability_data');

    if (!calendarBody || !availabilityData) return;

    // Initialize availability data
    let availabilityState = {};
    availabilityData.value = JSON.stringify(availabilityState);

    calendarBody.addEventListener('click', (e) => {
        const cell = e.target.closest('.availability-cell');
        if (!cell) return;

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

// Initialize all functionality when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    initializeSkillsManagement();
    initializeAvailabilityCalendar();
}); 