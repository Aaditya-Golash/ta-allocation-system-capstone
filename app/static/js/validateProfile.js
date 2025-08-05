export function validatePreferencesAndAvailability() {
  const prefIds = ['first_preference', 'second_preference', 'third_preference'];
  const selected = prefIds
    .map(id => document.getElementById(id))
    .filter(Boolean)
    .map(el => el.value)
    .filter(v => v !== '');

  const unique = [...new Set(selected)];
  if (unique.length !== selected.length) {
    alert("Please select different courses for each preference.");
    return false;
  }

  const availabilityInput = document.getElementById('availability_data');
  const availability = availabilityInput?.value?.trim();
  if (!availability || availability === '{}' || availability === '[]') {
    alert("Please set your weekly availability before submitting your profile.");
    return false;
  }

  return true;
}
