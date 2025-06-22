import pytest
from flask import url_for, Flask
from app.models import User
from app.extensions import db
from backend.blueprints.auth.authentication import auth_bp
from werkzeug.security import check_password_hash
import io
import os
import werkzeug

# Patch werkzeug version if needed (for older environments)
if not hasattr(werkzeug, "__version__"):
    werkzeug.__version__ = "3.1.3"


@pytest.fixture
def app():
    base_dir = os.path.abspath(os.path.dirname(__file__))
    template_path = os.path.abspath(
        os.path.join(base_dir, "../../app/templates")
    )
    app = Flask(__name__, template_folder=template_path)
    app.secret_key = 'test_secret_key'
    app.config['TESTING'] = True
    app.config['SERVER_NAME'] = 'localhost.localdomain'
    app.config['WTF_CSRF_ENABLED'] = False

    user = os.getenv('DB_USER')
    pwd = os.getenv('DB_PASSWORD')
    host = os.getenv('DB_HOST') or 'localhost'
    port = os.getenv('DB_PORT') or '3306'
    db_name = os.getenv('DB_DATABASE', 'ta_allocation')

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{user}:{pwd}@{host}:{port}/{db_name}"
    )

    app.register_blueprint(auth_bp, url_prefix='/auth')

    with app.app_context():
        db.init_app(app)
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def new_user():
    return User(
        firstname='Existing',
        lastname='User',
        email='existing@example.com',
        password_hash='hashed_password',
        role='student'
    )


def test_signup_get(client, app):
    with app.test_request_context():
        response = client.get(url_for('auth.signup'))
    assert response.status_code == 200
    assert b"signup" in response.data.lower()


def test_signup_post_success(client, app):
    data = {
        'firstName': 'John',
        'lastName': 'Doe',
        'email': 'john.doe@example.com',
        'password': 'password123',
        'student_number': '123456',
        'student_program': 'CS',
        'student_year': '4',
    }
    files = {
        'academic_record': (
            io.BytesIO(b"academic record content"),
            'record.pdf',
        ),
        'student_schedule': (io.BytesIO(b"schedule content"), 'schedule.pdf'),
        'student_profile_picture': (io.BytesIO(b"image content"), 'pic.jpg'),
    }

    with app.app_context():
        with app.test_request_context():
            response = client.post(
                url_for('auth.signup'),
                data={**data, **files},
                content_type='multipart/form-data',
                follow_redirects=True
            )

        assert response.status_code == 200
        assert b"signup" in response.data.lower()

        user = User.query.filter_by(email=data['email']).first()
        assert user is not None
        assert user.firstname == 'John'
        assert user.password_hash != 'password123'
        assert check_password_hash(user.password_hash, 'password123')


def test_signup_post_existing_user(client, app, new_user):
    with app.app_context():
        db.session.add(new_user)
        db.session.commit()

        data = {
            'firstName': 'Existing',
            'lastName': 'User',
            'email': new_user.email,
            'password': 'password123',
            'student_number': '123456',
            'student_program': 'Bachelor of Science',
            'student_year': '2',
        }
        files = {
            'academic_record': (io.BytesIO(b"dummy"), 'record.pdf'),
            'student_schedule': (io.BytesIO(b"dummy"), 'schedule.pdf'),
            'student_profile_picture': (io.BytesIO(b"dummy"), 'pic.jpg'),
        }

        with app.test_request_context():
            response = client.post(
                url_for('auth.signup'),
                data={**data, **files},
                content_type='multipart/form-data'
            )

        assert response.status_code == 200

        error_message = response.get_data(as_text=True)
        assert "User already exists" in error_message


def test_signup_invalid_file_types(client, app):
    data = {
        'firstName': 'Jane',
        'lastName': 'Doe',
        'email': 'jane.doe@example.com',
        'password': 'password456',
        'student_number': '789123',
        'student_program': 'Bachelor of Arts',
        'student_year': '1',
    }
    files = {
        'academic_record': (io.BytesIO(b"content"), 'record.txt'),
        'student_schedule': (io.BytesIO(b"content"), 'schedule.docx'),
        'student_profile_picture': (io.BytesIO(b"content"), 'pic.gif'),
    }

    with app.app_context():
        with app.test_request_context():
            response = client.post(
                url_for('auth.signup'),
                data={**data, **files},
                content_type='multipart/form-data',
                follow_redirects=False
            )

        assert response.status_code == 200
        error_message = response.get_data(as_text=True)
        assert (
            "Invalid file type for academic record."
            " Please upload a PDF."
        ) in error_message
        assert (
            "Invalid file type for schedule. "
            "Please upload a PDF."
        ) in error_message
        assert "Invalid file type for profile picture." in error_message


def test_signup_no_profile_picture(client, app):
    data = {
        'firstName': 'Kilo',
        'lastName': 'Meter',
        'email': 'kilo.meter@example.com',
        'password': 'password123456',
        'student_number': '987654',
        'student_program': 'Bachelor of Science',
        'student_year': '2',
    }
    files = {
        'academic_record': (io.BytesIO(b"academic"), 'record.pdf'),
        'student_schedule': (io.BytesIO(b"schedule"), 'schedule.pdf'),
    }

    with app.app_context():
        with app.test_request_context():
            response = client.post(
                url_for('auth.signup'),
                data={**data, **files},
                content_type='multipart/form-data',
                follow_redirects=True
            )

        assert response.status_code == 200
        success_message = response.get_data(as_text=True)
        assert "Signup successful!" in success_message

        user = User.query.filter_by(email=data['email']).first()
        assert user is not None
        assert user.profile_picture is None
