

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
    "email,password,path,role_label,endpoint",
    [
        # student: 404 under /students → back to student dashboard
        ("aaa@gmail.com", "dummyhash1", "/students/does-not-exist", "Student", "students.student_dashboard"),
        # instructor: 404 under /instructors → back to instructor dashboard
        ("zzz@gmail.com", "dummyhash2", "/instructors/404page",       "Instructor", "instructors.dashboard"),
        # coordinator: 404 under /coordinator → back to coordinator dashboard
        ("bbb@gmail.com", "dummyhash3", "/coordinator/missing",       "Coordinator", "ta_coordinator.dashboard"),
        # admin: 404 under /admin → back to admin dashboard
        ("ccc@gmail.com", "dummyhash4", "/admin/notfound",            "Admin",       "admin.admin_dashboard"),
    ]
)
def test_role_based_404(client, db_session, app, login_helper, sample_users,
                        email, password, path, role_label, endpoint):
    # 1) log in
    resp = login_helper(email, password)
    assert resp.status_code in (200, 302)

    # 2) hit a non-existent URL under each blueprint
    resp = client.get(path, follow_redirects=False)
    assert resp.status_code == 404

    html = resp.get_data(as_text=True)
    # page header / title
    assert "404" in html and "Page Not Found" in html
    # friendly message
    assert "Oops! We can’t find the page" in html
    # correct “Return to X” link text
    assert f"Return to {role_label}" in html

    # correct back_url target
    with app.test_request_context():
        back_url = url_for(endpoint)
    assert f'href="{back_url}"' in html

def test_anonymous_404_redirects_to_login(client, app):
    # anonymous user hits some random path
    resp = client.get("/totally-missing", follow_redirects=False)
    assert resp.status_code == 404

    html = resp.get_data(as_text=True)
    # should offer “Return to Login”
    assert "Return to Login" in html

    # and link to Flask-Security login
    with app.test_request_context():
        login_url = url_for('security.login')
    assert f'href="{login_url}"' in html
