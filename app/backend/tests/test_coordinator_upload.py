import pytest
import os
from flask import current_app
from datetime import time
from app.backend.blueprints.taCoordinators.services import parse_time_range, allowed_file, cleanup_temp_file
# --- fixtures and test setup ---#

@pytest.fixture(autouse=True)
def initialize_database():
    """
    create_app() calls create_database(), which drops/creates
    and then seeds your scheduler user.
    No further setup/teardown needed.
    """
    yield

@pytest.fixture
def auth(client, sample_users):
    scheduler = sample_users["coordinator"]
    # Log in as the seeded scheduler (ghi@gmail.com / dummyhash3)
    rv = client.post(
        "/login",
        data={"email": scheduler.email, "password": "dummyhash3"},
        follow_redirects=True
    )
    assert rv.status_code == 200
    return client


#===== ALLOWED_FILE TESTS =====#

# Tests allowed filenames

# parameters for test
@pytest.mark.parametrize("filename, expected_result", [
    ("2025W-UBCO.csv", True),
    ("CSV_of_courses.csv", True),
    ("NotACSV.pdf", False),
    ("DisguisedFile.csv.exe", False),
    ("Not Even a File", False)
])
def test_allowed_file(filename, expected_result):
    assert allowed_file(filename) == expected_result


#===== CLEANUP_TEMP_FILE TESTS =====#

# Tests if the method removes the file

def test_cleanup_temp_file(app):
    with app.app_context():
        target_directory = current_app.config['UPLOAD_FOLDER']
        file_name = "new_file.csv"

        full_path = os.path.join(target_directory, file_name)

        open(full_path, 'x')

        assert os.path.exists(full_path)

        cleanup_temp_file(file_name)

        assert not os.path.exists(full_path)


#===== PARSE_TIME_RANGE TESTS =====#

# Tests correctly formatted time ranges

# parameters for test
@pytest.mark.parametrize("input_str, expected_start, expected_end", [
    ("5:00 p.m. - 6:00 p.m.", time(17, 0), time(18, 0)), # PM times
    ("8:00 a.m. - 9:00 a.m.", time(8, 0), time(9, 0)), # AM times
    ("11:00 a.m. - 1:00 p.m.", time(11, 0), time(13, 0)), # mixed times
    ("11:00 a.m. - 1:30 p.m.", time(11, 0), time(13, 30)), # times with minutes
    ("10:30 a.m. - 12:00 p.m.", time(10, 30), time(12, 0)), # test noon
])
def test_parse_time_range_valid(input_str, expected_start, expected_end):
    start, end = parse_time_range(input_str)
    assert start == expected_start
    assert end == expected_end

# Tests incorrectly formatted time ranges

# parameters for test
@pytest.mark.parametrize("invalid_input", [
    "5:00 p.m. 6:00 p.m.", # missing hyphen
    "invalid string", # improper format
    "", # empty string
])
def test_parse_time_range_invalid(invalid_input):
    with pytest.raises(ValueError, match="Invalid input"):
        parse_time_range(invalid_input)

# specific test for missig am/pm marker
def test_parse_time_missing_ampm():
    with pytest.raises(ValueError, match="Both start and end times must have an 'a.m.' or 'p.m.'"):
        parse_time_range("5:00 - 6:00 p.m.")
