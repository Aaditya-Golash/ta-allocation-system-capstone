import pytest

@pytest.fixture
def student_auth(client):
    rv = client.post(
        "/login",
        data={"email": "student3@gmail.com", "password": "password"},
        follow_redirects=True
    )
    assert rv.status_code == 200
    return client

def test_view_assigned_lab_slots(student_auth, sample_ta_assignment):
    rv = student_auth.get(f"/students/position/{sample_ta_assignment.course_id}")
    assert rv.status_code == 200
