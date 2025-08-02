import pytest
import os
import pandas as pd
import io
from datetime import date, time
from flask import current_app
from app.models import User, Role, Term, Course, TAAssignment
from app.extensions import db
from datetime import time
from app.backend.blueprints.taCoordinators.services import parse_time_range, allowed_file, cleanup_temp_file, get_or_create_user, import_courses_from_csv, CSVDataParser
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


#===== GET_OR_CREATE_USER TESTS =====#


# Tests if the function finds the instructor user, and does not create a new one

def test_unit_get_or_create_user_finds_existing_instructor(app, mocker):
    mock_user = User(id=1, firstname="Jane", lastname="Doe")
    
    mock_query = mocker.patch('app.backend.blueprints.taCoordinators.services.db.session.query')

    mock_query.return_value.join.return_value.filter.return_value.first.return_value = mock_user
    
    mock_instructor_role = Role(id=1, name="instructor")
    cache = {}

    result = get_or_create_user("Jane Doe", by_student_number=False, role_obj=mock_instructor_role, cache=cache)

    assert result is not None, "Function should have returned the mocked user"
    assert result.id == mock_user.id
    assert result.id == 1

# Tests if the function does not find the instructor user and creates a new one

def test_unit_get_or_create_user_creates_new_instructor(app, mocker):
    
    mocker.patch(
        'app.backend.blueprints.taCoordinators.services.User.query'
    ).filter_by.return_value.first.return_value = None
    
    mock_instructor_role = Role(id=1, name="instructor")
    cache = {}
    
    result = get_or_create_user(
        "New Instructor", 
        by_student_number=False, 
        role_obj=mock_instructor_role, 
        cache=cache
    )

    assert isinstance(result, User)
    assert result.firstname == "New"
    assert result.lastname == "Instructor"
    assert mock_instructor_role in result.roles
    assert "New Instructor" in cache

# Tests if the function does not find the student user and creates a new one

def test_unit_get_or_create_user_creates_new_student(app, mocker):
    mocker.patch(
        'app.backend.blueprints.taCoordinators.services.User.query'
    ).filter_by.return_value.first.return_value = None
    
    mock_ta_role = Role(id=2, name="student")
    cache = {}

    result = get_or_create_user("12345678", by_student_number=True, role_obj=mock_ta_role, cache=cache)

    assert isinstance(result, User)
    assert result.student_number == "12345678"
    assert result.email.startswith("12345678@")
    assert mock_ta_role in result.roles
    assert "12345678" in cache

# Tests if the function finds the student user, and does not create a new one

def test_unit_get_or_create_user_finds_existing_student(app, mocker):
    
    mock_user = User(id=5, student_number="12345678", firstname="Jane", lastname="Doe")
    
    mocker.patch(
        'app.backend.blueprints.taCoordinators.services.User.query'
    ).filter_by.return_value.first.return_value = mock_user

    cache = {}

    result = get_or_create_user(
        identifier="12345678", 
        by_student_number=True,
        role_obj=None,
        cache=cache
    )

    assert result is not None, "Function should have returned the mocked user"
    assert result.id == mock_user.id
    assert result.student_number == "12345678"
    assert "12345678" in cache

    User.query.filter_by.assert_called_once_with(student_number="12345678")

#===== CSVDATAPARSER TESTS =====#

# provides mock objects and caches needed by the parser for unit tests.
@pytest.fixture
def parser_dependencies():
    mock_term = Term(code="2025F", name="2025 Fall", start_date=date(2025, 9, 1), end_date=date(2025, 12, 31))
    caches = {
        'existing_courses': set(),
        'parent_courses': {},
        'users': {},
        'roles': {'instructor': Role(id=1, name='Instructor'), 'student': Role(id=2, name='TA')},
        'new_objects': []
    }
    return mock_term, caches

def test_unit_parser_full_row(app, mocker, parser_dependencies):
    mock_term, caches = parser_dependencies
    mock_instructor = User(id=10, firstname="Ada", lastname="Lovelace")
    mock_ta = User(id=20, student_number="12345678", email="12345678@fake.ubc.ca")
    
    def user_side_effect(identifier, by_student_number, **kwargs):
        return mock_ta if by_student_number else mock_instructor
    
    mocker.patch('app.backend.blueprints.taCoordinators.services.get_or_create_user', side_effect=user_side_effect)

    raw_row = pd.Series({
        'Discipline': 'COSC_O', 'Course Code': '310', 'Section Code': '001',
        'Course Title': 'Data Structures', 'Instructor': 'Ada Lovelace',
        'Days': 'Mon Wed', 'Times': '2:00 p.m. - 3:30 p.m.', 'Assigned TAs': '(12345678)'
    })

    parser = CSVDataParser(raw_row, mock_term, caches)
    parser.parse()

    assert len(caches['new_objects']) == 4 # 1 Course, 2 CourseSchedules, 1 TAAssignment
    
    course_obj = next(obj for obj in caches['new_objects'] if isinstance(obj, Course))
    assert course_obj.course_code == "COSC310"
    assert course_obj.category == "Computer Science"
    assert course_obj.instructor == mock_instructor

#===== FULL INTEGRATION TESTS =====#

      
# Tests the full functionality and user flow
def test_integration_import_correct_path(client, auth, db_session):
    instructor_role = Role.query.filter_by(name='instructor').first()
    ta_role = Role.query.filter_by(name='student').first()
    assert instructor_role is not None
    assert ta_role is not None

    term_code = "2025W2"
    term = Term.query.filter_by(code=term_code).first()
    if not term:
        term = Term(code=term_code, name="Fall 2025", start_date=date(2028, 9, 1), end_date=date(2028, 12, 31), is_active=True)
        db_session.add(term)
        db_session.commit()
    
    csv_course_code = "MATH200"
    csv_instructor_name = "Grace Hopper"
    csv_ta_student_number = "98765432"

    csv_content = (
        "Discipline,Course Code,Section Code,Course Title,Instructor,Assigned TAs\n"
        f"MATH,{csv_course_code[4:]},{'1'},Calculus II,{csv_instructor_name},({csv_ta_student_number})"
    )
    csv_file = io.BytesIO(csv_content.encode('utf-8'))

    data = {'term_id': term.code, 'file': (csv_file, 'test_import.csv')}
    client.post('/coordinator/upload_courses', data=data, content_type='multipart/form-data')
    commit_response = client.post('/coordinator/commit_file', follow_redirects=True)

    assert b"CSV data successfully processed!" in commit_response.data

    new_course = Course.query.filter_by(course_code=csv_course_code, term=term.code).first()
    assert new_course is not None, f"Course '{csv_course_code}' should have been created."
    assert new_course.title == "Calculus II"
    
    assert new_course.instructor is not None, "Instructor should be linked to the course."
    assert new_course.instructor.firstname == "Grace"
    assert new_course.instructor.lastname == "Hopper"
    
    new_ta = User.query.filter_by(student_number=csv_ta_student_number).first()
    assert new_ta is not None, f"TA with student number '{csv_ta_student_number}' should have been created."
    assert "student" in [role.name for role in new_ta.roles]

    assignment = TAAssignment.query.filter_by(student_id=new_ta.id, course_id=new_course.id).first()
    assert assignment is not None, "A TAAssignment record should link the student and the course."


# Tests that duplicate courses are skipped, but other courses are still added
def test_integration_import_skips_duplicate_course(client, auth, db_session):
    instructor_role = Role.query.filter_by(name='instructor').first()
    assert instructor_role is not None

    term = Term(code="2029W1", name="Winter 2029", start_date=date(2029, 1, 1), end_date=date(2029, 4, 30), is_active=True)
    
    existing_course = Course(
        course_code="COSC101", 
        section="1", 
        term=term.code, 
        title="Original Title"
    )
    db.session.add_all([term, existing_course])
    db.session.commit()

    csv_content = (
        "Discipline,Course Code,Section Code,Course Title\n"
        "COSC,101,1,Duplicate Title Should Be Ignored\n"
        "COSC,102,1,New Course To Be Added"
    )
    csv_file = io.BytesIO(csv_content.encode('utf-8'))

    course_count_before = Course.query.count()

    data = {'term_id': term.code, 'file': (csv_file, 'dupe_test.csv')}
    client.post('/coordinator/upload_courses', data=data, content_type='multipart/form-data')
    commit_response = client.post('/coordinator/commit_file', follow_redirects=True)

    assert b"CSV data successfully processed!" in commit_response.data

    assert Course.query.count() == course_count_before + 1
    
    original_course = Course.query.filter_by(course_code="COSC101", term=term.code).first()
    assert original_course.title == "Original Title", "The title of the existing course should not have been updated."

    new_course = Course.query.filter_by(course_code="COSC102", term=term.code).first()
    assert new_course is not None, "The new, non-duplicate course should have been created."
    assert new_course.title == "New Course To Be Added"