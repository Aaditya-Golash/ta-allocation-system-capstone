import pytest
from app.models import StudentProfile

@pytest.mark.parametrize("override_fields, expected", [
    # completely empty → False
    ({}, False),

    # missing *one* required string field → False
    ({"name": "Joe"}, False),
    ({"name":"Joe", "student_number":"123","year_of_study":"4",
      "program":"CS","degree":"BSc","faculty":"Sci"}, False),

    # missing one of the three JSON prefs → False
    ({"name":"n","student_number":"s","year_of_study":"y","program":"p","degree":"d","faculty":"f",
      "course_pref":{"first_preference":"A","second_preference":"B"} ,
      "availability":{"Mon":True}}, False),

    # everything present → True
    ({"name":"n","student_number":"s","year_of_study":"y","program":"p","degree":"d","faculty":"f",
      "course_pref":{"first_preference":"A","second_preference":"B","third_preference":"C"},
      "availability":{"Mon":True}}, True),
])
def test_student_profile_is_complete(override_fields, expected):
    p = StudentProfile(**override_fields)
    assert p.is_complete() is expected
