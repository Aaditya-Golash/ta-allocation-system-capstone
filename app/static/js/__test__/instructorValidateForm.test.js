import { describe, it, expect, beforeEach, vi } from 'vitest'
import { validateForm } from '../instructorValidateForm'

describe('validateForm', () => {
  let form, event, confirmMock

  beforeEach(() => {
    // Setup a fake DOM structure
    document.body.innerHTML = `
      <form id="form">
        <select name="selected_course_id">
          <option value="1">Course 1</option>
          <option value="2" selected>Course 2</option>
        </select>
        <input type="checkbox" name="roles" value="Grading" />
        <input type="checkbox" name="roles" value="Office Hours" />
      </form>
    `
    form = document.getElementById('form')

    event = {
      target: form,
      preventDefault: vi.fn(),
    }

    // Mock checkValidity to always return true for now
    form.checkValidity = vi.fn(() => true)

    // Mock confirm global
    confirmMock = vi.fn(() => true)
    global.confirm = confirmMock
  })

  it('returns false if native HTML5 validation fails', () => {
    form.checkValidity = vi.fn(() => false)
    expect(validateForm(event)).toBe(false)
  })

  it('returns false if no roles checkbox is checked', () => {
    // No checkboxes checked
    expect(validateForm(event)).toBe(false)
  })

  it('returns true if at least one role checkbox is checked and confirm returns true', () => {
    // Check first checkbox
    const checkboxes = document.querySelectorAll('input[name="roles"]')
    checkboxes[0].checked = true

    confirmMock.mockReturnValue(true)
    expect(validateForm(event)).toBe(true)
    expect(confirmMock).toHaveBeenCalled()
  })

  it('returns false and prevents default if confirm returns false', () => {
    const checkboxes = document.querySelectorAll('input[name="roles"]')
    checkboxes[0].checked = true

    confirmMock.mockReturnValue(false)
    expect(validateForm(event)).toBe(false)
    expect(event.preventDefault).toHaveBeenCalled()
  })
})
