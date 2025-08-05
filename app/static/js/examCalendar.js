export function initializeExamCalendar() {
  const calendarDays = document.getElementById('calendar-days');
  const currentMonthElement = document.getElementById('current-month');
  const prevBtn = document.getElementById('prev-month');
  const nextBtn = document.getElementById('next-month');
  const examAvailabilityDataInput = document.getElementById('exam_availability_data');
  if (!calendarDays || !currentMonthElement || !prevBtn || !nextBtn || !examAvailabilityDataInput) return;

  let currentDate = new Date();
  let currentMonth = currentDate.getMonth();
  let currentYear = currentDate.getFullYear();

  let examAvailabilityData = [];
  try {
    examAvailabilityData = JSON.parse(examAvailabilityDataInput.value || '[]');
  } catch {
    examAvailabilityData = [];
  }

  const examPeriods = [
    { start: new Date(2025, 11, 8), end: new Date(2025, 11, 19), term: 'Winter 2' }
  ];

  function renderCalendar() {
    const firstDay = new Date(currentYear, currentMonth, 1);
    const startDate = new Date(firstDay);
    startDate.setDate(startDate.getDate() - firstDay.getDay());

    currentMonthElement.textContent = new Date(currentYear, currentMonth).toLocaleDateString('en-US', {
      month: 'long',
      year: 'numeric'
    });

    calendarDays.innerHTML = '';

    for (let i = 0; i < 42; i++) {
      const date = new Date(startDate);
      date.setDate(startDate.getDate() + i);
      const iso = date.toISOString().split('T')[0];

      const dayElement = document.createElement('div');
      dayElement.className = 'calendar-day';
      dayElement.dataset.date = iso;

      if (date.getMonth() === currentMonth) {
        dayElement.textContent = date.getDate();

        const isExamPeriod = examPeriods.some(period =>
          date >= period.start && date <= period.end
        );

        if (isExamPeriod) {
          dayElement.classList.add('exam-period');
          if (examAvailabilityData.includes(iso)) {
            dayElement.classList.add('available');
          } else {
            dayElement.classList.add('unavailable');
          }

          dayElement.addEventListener('click', () => {
            if (dayElement.classList.contains('available')) {
              dayElement.classList.replace('available', 'unavailable');
              examAvailabilityData = examAvailabilityData.filter(d => d !== iso);
            } else {
              dayElement.classList.replace('unavailable', 'available') ||
              dayElement.classList.add('available');
              examAvailabilityData.push(iso);
            }
            updateAvailabilityData();
          });
        }
      } else {
        dayElement.classList.add('other-month');
      }

      calendarDays.appendChild(dayElement);
    }
  }

  function updateAvailabilityData() {
    const availableDays = Array.from(document.querySelectorAll('.calendar-day.available'))
      .map(el => el.dataset.date);
    examAvailabilityDataInput.value = JSON.stringify(availableDays);
  }

  prevBtn.addEventListener('click', () => {
    currentMonth--;
    if (currentMonth < 0) {
      currentMonth = 11;
      currentYear--;
    }
    renderCalendar();
  });

  nextBtn.addEventListener('click', () => {
    currentMonth++;
    if (currentMonth > 11) {
      currentMonth = 0;
      currentYear++;
    }
    renderCalendar();
  });

  renderCalendar();
}
