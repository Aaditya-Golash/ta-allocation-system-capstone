export function validateTermDates({
  year,
  session,
  term,
  termStart,
  termEnd,
  appStart,
  appEnd
}) {
  let error = "";

  function stripTime(date) {
    return (
      date.getFullYear() + "-" +
      ("0" + (date.getMonth() + 1)).slice(-2) + "-" +
      ("0" + date.getDate()).slice(-2)
    );
  }

  const parts = year.split('/');
  if (parts.length !== 2) {
    error += "Year format must be YYYY/YY, e.g. 2025/26.\n";
    return error;
  }

  const leftYear = parseInt(parts[0], 10);
  const rightYear = parts[1];

  if (isNaN(leftYear)) {
    error += "Invalid left part of year; must be a 4-digit number.\n";
    return error;
  }

  let correctRightYear = (leftYear + 1) % 100;
  correctRightYear = correctRightYear < 10 ? '0' + correctRightYear : correctRightYear.toString();

  if (rightYear !== correctRightYear) {
    error += `Right side of year must be last two digits of (${leftYear} + 1), i.e. ${correctRightYear}.\n`;
  }

  let selectedYear;
  if (session === "Winter" && term === "T1") {
    selectedYear = leftYear;
  } else if (session === "Winter" && term === "T2") {
    selectedYear = leftYear + 1;
  } else if (session === "Summer") {
    selectedYear = leftYear;
  } else {
    error += "Invalid session or term selection.\n";
    return error;
  }

  if (stripTime(termEnd) <= stripTime(termStart)) {
    error += "Academic term end date must be after start date.\n";
  }
  if (stripTime(appEnd) <= stripTime(appStart)) {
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
    error += `Application years must be in ${selectedYear} or ${selectedYear - 1}.\n`;
  }
  if (stripTime(appEnd) >= stripTime(termStart)) {
    error += `Application end dates must be before ${stripTime(termStart)}.\n`;
  }

  return error;
}
