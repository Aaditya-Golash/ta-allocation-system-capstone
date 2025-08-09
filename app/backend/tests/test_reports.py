import pytest
from flask import url_for

# Helper to login as admin
def login_as_admin(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'  # Adjust if different in your seeds
    }, follow_redirects=True)


def test_download_report_courses(client, mocker, sample_users):
    login_as_admin(client, sample_users)

    mocker.patch(
        'app.backend.blueprints.admin.admin.get_course_allocations',
        return_value=[type('obj', (object,), {
            'course_code': 'COSC101',
            'course_title': 'Intro CS',
            'ta_firstname': 'John',
            'ta_lastname': 'Doe'
        })]
    )

    response = client.get('/admin/reports/download/courses')
    assert response.status_code == 200
    data = response.data.decode('utf-8')
    assert "COSC101" in data
    assert "Intro CS" in data
    assert "John Doe" in data


def test_download_report_students(client, mocker, sample_users):
    login_as_admin(client, sample_users)

    mocker.patch(
        'app.backend.blueprints.admin.admin.get_student_assignments',
        return_value=[type('obj', (object,), {
            'firstname': 'Jane',
            'lastname': 'Doe',
            'email': 'jane@example.com',
            'course_code': 'COSC202'
        })]
    )

    response = client.get('/admin/reports/download/students')
    assert response.status_code == 200
    data = response.data.decode('utf-8')
    assert "Jane Doe" in data
    assert "jane@example.com" in data
    assert "COSC202" in data


def test_download_report_hours(client, mocker, sample_users):
    login_as_admin(client, sample_users)

    mocker.patch(
        'app.backend.blueprints.admin.admin.get_hours_summary',
        return_value=[type('obj', (object,), {
            'course_code': 'COSC303',
            'requested_count': 2,
            'assigned_count': 1
        })]
    )

    response = client.get('/admin/reports/download/hours')
    assert response.status_code == 200
    data = response.data.decode('utf-8')
    assert "COSC303" in data
    assert "2" in data
    assert "1" in data


def test_admin_reports_page(client, mocker, sample_users):
    login_as_admin(client, sample_users)

    mocker.patch('app.backend.blueprints.admin.admin.get_course_allocations', return_value=[])
    mocker.patch('app.backend.blueprints.admin.admin.get_student_assignments', return_value=[])
    mocker.patch('app.backend.blueprints.admin.admin.get_hours_summary', return_value=[])
    mocker.patch('app.backend.blueprints.admin.admin.get_unfilled_courses_count', return_value=5)
    mocker.patch('app.backend.blueprints.admin.admin.get_overbooked_students_count', return_value=2)

    response = client.get('/admin/reports')
    assert response.status_code == 200
    html = response.data.decode('utf-8')
    assert "Reports & Analytics" in html
    assert "Unfilled Courses" in html
    assert "Overbooked Students" in html
