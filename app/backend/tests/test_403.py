import pytest
from flask import url_for

@pytest.fixture
def login_helper(client):
    """
    Helper to log in a user via the Flask-Security /login endpoint.
    Returns the response object.
    """
    def _login(email, password):
        return client.post(
            '/login',
            data={'email': email, 'password': password},
            follow_redirects=True
        )
    return _login

@pytest.mark.parametrize(
    "email,password,forbidden_url,role,endpoint",
    [
        # student: cannot access coordinator → back to Student Dashboard
        ("aaa@gmail.com", "dummyhash1", "/coordinator/",      "Student",     "students.student_dashboard"),
        # instructor: cannot access admin → back to Instructor Dashboard
        ("zzz@gmail.com", "dummyhash2", "/admin/",            "Instructor",  "instructors.dashboard"),
        # coordinator: cannot access student → back to Coordinator Dashboard
        ("bbb@gmail.com", "dummyhash3", "/students/dashboard","Coordinator","ta_coordinator.dashboard"),
        # admin: cannot access instructor → back to Admin Dashboard
        ("ccc@gmail.com", "dummyhash4", "/instructors/",      "Admin",       "admin.admin_dashboard"),
    ]
)
def test_role_based_403(client, db_session, app, login_helper, sample_users,
                        email, password, forbidden_url, role, endpoint):
    # 1) log in
    resp = login_helper(email, password)
    assert resp.status_code in (200, 302)

    # 2) hit forbidden URL
    resp = client.get(forbidden_url, follow_redirects=False)
    assert resp.status_code == 403

    html = resp.get_data(as_text=True)
    # page header
    assert "403" in html and "Forbidden" in html
    # correct link text
    assert f"Return to {role} Dashboard" in html

    # correct target URL
    with app.test_request_context():
        back_url = url_for(endpoint)
    assert f'href="{back_url}"' in html

def test_anonymous_403_redirects_to_login(client, app):
    # anonymous user hits a protected page
    resp = client.get("/coordinator/", follow_redirects=False)
    assert resp.status_code == 403

    html = resp.get_data(as_text=True)
    # should offer “Return to Login”
    assert "Return to Login" in html

    # and link to Flask-Security login
    with app.test_request_context():
        login_url = url_for('security.login')
    assert f'href="{login_url}"' in html
