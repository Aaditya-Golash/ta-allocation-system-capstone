import { describe, it, expect, beforeEach } from 'vitest'
import { toggleSections } from '../formToggle.js'

let userTypeSelect, studentSection, formWrapper

function createMockElement() {
  return {
    classList: {
      classes: new Set(['hidden']),
      add(cls) { this.classes.add(cls) },
      remove(cls) { this.classes.delete(cls) },
      toggle(cls, force) {
        if (force === undefined) {
          this.classes.has(cls) ? this.classes.delete(cls) : this.classes.add(cls)
        } else {
          force ? this.classes.add(cls) : this.classes.delete(cls)
        }
      },
      contains(cls) { return this.classes.has(cls) },
    }
  }
}

beforeEach(() => {
  userTypeSelect = { value: '', classList: { add: () => {}, remove: () => {} } }
  studentSection = createMockElement()
  formWrapper = createMockElement()
})

describe('toggleSections', () => {
  it('hides formWrapper and studentSection when no user type selected', () => {
    userTypeSelect.value = ''
    toggleSections(userTypeSelect, studentSection, formWrapper)

    expect(formWrapper.classList.contains('hidden')).toBe(true)
    expect(studentSection.classList.contains('hidden')).toBe(true)
  })

  it('shows formWrapper and studentSection when user type is student', () => {
    userTypeSelect.value = 'student'
    toggleSections(userTypeSelect, studentSection, formWrapper)

    expect(formWrapper.classList.contains('hidden')).toBe(false)
    expect(studentSection.classList.contains('hidden')).toBe(false)
    expect(formWrapper.classList.contains('max-h-80')).toBe(true)
    expect(formWrapper.classList.contains('overflow-y-auto')).toBe(true)
  })

  it('shows formWrapper but hides studentSection when user type is instructor', () => {
    userTypeSelect.value = 'instructor'
    toggleSections(userTypeSelect, studentSection, formWrapper)

    expect(formWrapper.classList.contains('hidden')).toBe(false)
    expect(studentSection.classList.contains('hidden')).toBe(true)
    expect(formWrapper.classList.contains('max-h-80')).toBe(false)
    expect(formWrapper.classList.contains('overflow-y-auto')).toBe(false)
  })
})
