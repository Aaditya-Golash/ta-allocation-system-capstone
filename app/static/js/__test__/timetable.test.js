import { describe, it, expect, beforeEach } from 'vitest'
import { JSDOM } from 'jsdom'
import { initializeAvailabilityCalendar } from '../timetable.js'

describe('initializeAvailabilityCalendar', () => {
  let dom
  let document
  let calendarBody, availabilityDataInput, assignmentDataInput

  beforeEach(() => {
    dom = new JSDOM(`
      <div id="calendar_body"></div>
      <input type="hidden" id="availability_data" value="{}">
      <input type="hidden" id="assignment_data" value="[]">
    `)
    document = dom.window.document
    calendarBody = document.getElementById('calendar_body')
    availabilityDataInput = document.getElementById('availability_data')
    assignmentDataInput = document.getElementById('assignment_data')
  })

  it('returns early if required elements are missing', () => {
    const fakeDoc = {
      getElementById: () => null,
    }
    expect(initializeAvailabilityCalendar(fakeDoc)).toBeUndefined()
  })

  it('renders empty calendar when no availability or assignments', () => {
    availabilityDataInput.value = '{}'
    assignmentDataInput.value = '[]'

    initializeAvailabilityCalendar(document)

    // Expect calendarBody to have rows for each time slot (14 rows)
    expect(calendarBody.children.length).toBe(14)

    // Each row should have 6 cells (1 time cell + 5 days)
    for (const row of calendarBody.children) {
      expect(row.children.length).toBe(6)
    }

    // No blocked or lab classes
    const blockedCells = calendarBody.querySelectorAll('.blocked')
    const labCells = calendarBody.querySelectorAll('.lab')
    expect(blockedCells.length).toBe(0)
    expect(labCells.length).toBe(0)
  })

  it('renders blocked cells from availabilityData', () => {
    // Mark Monday 9:00 AM as unavailable
    availabilityDataInput.value = JSON.stringify({ 'monday_9:00 AM': true })
    assignmentDataInput.value = '[]'

    initializeAvailabilityCalendar(document)

    const blockedCells = calendarBody.querySelectorAll('.blocked')
    expect(blockedCells.length).toBe(1)

    // Check that the blocked cell has data attributes matching
    const cell = blockedCells[0]
    expect(cell.dataset.day).toBe('monday')
    expect(cell.dataset.time).toBe('9:00 AM')
  })

  it('renders lab cells from assignmentData and includes course titles and section labels', () => {
    const assignments = [
      { time: 'tuesday_10:00 AM', course_title: 'Course 101', section: 'A' },
      { time: 'tuesday_10:00 AM', course_title: 'Course 102', section: 'B' }, // multiple assignments same slot
    ]
    assignmentDataInput.value = JSON.stringify(assignments)
    availabilityDataInput.value = '{}'

    initializeAvailabilityCalendar(document)

    const labCells = calendarBody.querySelectorAll('.lab')
    expect(labCells.length).toBe(1)

    const labCell = labCells[0]

    // Should contain two course titles
    const titles = labCell.querySelectorAll('.lab-course-title')
    expect(titles.length).toBe(2)
    expect(titles[0].textContent).toBe('Course 101')
    expect(titles[1].textContent).toBe('Course 102')

    // The row below the lab cell should have the section labels
    const rowIndex = Array.from(calendarBody.children).findIndex(row => Array.from(row.children).includes(labCell))
    const belowRow = calendarBody.children[rowIndex + 1]
    expect(belowRow).toBeDefined()

    // Find the cell below that matches the day
    const belowCell = Array.from(belowRow.children).find(c => c.dataset.day === 'tuesday')
    expect(belowCell).toBeDefined()
    expect(belowCell.classList.contains('lab-section-cell')).toBe(true)

    // There should be two section labels inside belowCell
    const sectionLabels = belowCell.querySelectorAll('.lab-section-label')
    // if two assignments with different sections, both should appear. (TO BE HANDLED)
    expect(sectionLabels.length).toBe(2)
    expect(sectionLabels[0].textContent).toBe('A')
    expect(sectionLabels[1].textContent).toBe('B')

    // belowCell should have 'lab-above' class from labPositions
    expect(belowCell.classList.contains('lab-above')).toBe(true)
  })

  it('handles invalid JSON in hidden inputs gracefully', () => {
    availabilityDataInput.value = 'invalid json'
    assignmentDataInput.value = 'also invalid json'

    expect(() => initializeAvailabilityCalendar(document)).not.toThrow()

    // Calendar should still be rendered with no blocked or lab cells
    expect(calendarBody.children.length).toBe(14)
  })
})
