export function validateDates({ termStart, termEnd, appStart, appEnd, selectedYear }) {
  let error = "";

  if (termStart && termEnd && termEnd <= termStart) {
    error += "Academic term end date must be after start date.\n";
  }

  if (appStart && appEnd && appEnd <= appStart) {
    error += "Application end date must be after start date.\n";
  }

  if (
    termStart.getFullYear() !== selectedYear ||
    termEnd.getFullYear() !== selectedYear
  ) {
    error += `Academic term dates must be within the selected year (${selectedYear}).\n`;
  }

  const appStartYear = appStart.getFullYear();
  const appEndYear = appEnd.getFullYear();
  if (
    (appStartYear !== selectedYear && appStartYear !== selectedYear - 1) ||
    (appEndYear !== selectedYear && appEndYear !== selectedYear - 1)
  ) {
    error += `Application dates must be in ${selectedYear} or ${selectedYear - 1}.\n`;
  }

  return error;
}
