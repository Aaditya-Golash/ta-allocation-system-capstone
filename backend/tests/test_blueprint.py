import pytest
from flask import Flask
from backend.blueprints.auth.authentication import auth_bp
from backend.blueprints.students.student import students_bp

import werkzeug
if not hasattr(werkzeug, "__version__"):
    werkzeug.__version__ = "3.1.3"

@pytest.fixture
def app():
    app = Flask(__name__)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(students_bp, url_prefix='/students')
    return app

@pytest.fixture
def client(app):
    return app.test_client()

def test_login_get(client):
    response = client.get('/auth/login')
    assert response.status_code == 200

def test_login_post_success(client):
    response = client.post('/auth/login', data={'username': 'student', 'password': 'password'}, follow_redirects=False) # follow_redirects=False -> does not automatically follow any HTTP redirects
    assert response.status_code == 302 # 302 is redirect
    assert '/students/' in response.headers['Location']

def test_login_post_failure(client):
    # invalid credentials returns 401
    response = client.post('/auth/login', data={'username': 'abcdefg', 'password': 'hijklmn'})
    assert response.status_code == 401
    assert b'Invalid credentials' in response.data

def test_students_index(client):
    # /students/ returns 200 and renders student.html
    response = client.get('/students/')
    assert response.status_code == 200

def test_get_student_by_name(client):
    response = client.get('/students/name/John')
    assert response.status_code == 200
    assert b'John' in response.data

def test_get_student_by_id(client):
    response = client.get('/students/id/123')
    assert response.status_code == 200
    assert b'123' in response.data

def test_get_student_by_name_and_id(client):
    response = client.get('/students/name/John/id/123')
    assert response.status_code == 200
    assert b'John' in response.data
    assert b'123' in response.data
