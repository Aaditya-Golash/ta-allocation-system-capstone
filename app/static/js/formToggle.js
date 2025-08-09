export function toggleSections(userTypeSelect, studentSection, formWrapper) {
  const val = userTypeSelect.value;

  if (val) {
    formWrapper.classList.remove('hidden');
  } else {
    formWrapper.classList.add('hidden');
  }

  studentSection.classList.toggle('hidden', val !== 'student');
  const isStudent = val === 'student';
  formWrapper.classList.toggle('max-h-80', isStudent);
  formWrapper.classList.toggle('overflow-y-auto', isStudent);
}
