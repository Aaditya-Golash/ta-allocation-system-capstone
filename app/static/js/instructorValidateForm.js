export function validateForm(evt) {
  // 1) Native HTML5 validation for required fields
  if (!evt.target.checkValidity()) {
    return false;
  }

  // 2) Ensure at least one preferred-role checkbox is checked
  const checkboxes = Array.from(document.querySelectorAll('input[name="roles"]'));
  if (!checkboxes.some(cb => cb.checked)) {
    checkboxes[0].setCustomValidity('Please select at least one preferred role.');
    checkboxes[0].reportValidity();
    checkboxes[0].setCustomValidity('');
    return false;
  }

  const courseSelect = document.querySelector('select[name="selected_course_id"]');
  const request_course_name = courseSelect ? courseSelect.options[courseSelect.selectedIndex].text : '';

  // Confirmation prompt before submitting
  const confirmMsg = "Are you sure you want to submit/update TA request for " + request_course_name + "?";
  if (!confirm(confirmMsg)) {
    evt.preventDefault();
    return false;
  }

  return true;
}
