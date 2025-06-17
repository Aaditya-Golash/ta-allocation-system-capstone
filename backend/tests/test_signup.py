import pytest
from flask import url_for, Flask
from app.models import User
from app.extensions import db
from backend.blueprints.auth.authentication import auth_bp
from werkzeug.security import check_password_hash
import io, os
import werkzeug

# Patch werkzeug version if needed (for older environments)
if not hasattr(werkzeug, "__version__"):
    werkzeug.__version__ = "3.1.3"

@pytest.fixture
def app():
    base_dir = os.path.abspath(os.path.dirname(__file__))
    template_path = os.path.abspath(os.path.join(base_dir, '../../app/templates'))

    app = Flask(__name__, template_folder=template_path)
    app.secret_key = 'test_secret_key'
    app.config['TESTING'] = True
    app.config['SERVER_NAME'] = 'localhost.localdomain'
    app.config['WTF_CSRF_ENABLED'] = False

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_TEST_NAME')}"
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
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.doe@example.com',
        'password': 'password123',
        'student_number': '123456',
        'student_program': 'CS',
        'student_year': '4',
    }
    files = {
        'student_academic_record': (io.BytesIO(b"academic record content"), 'record.pdf'),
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
            'firstname': 'Existing',
            'lastname': 'User',
            'email': new_user.email,
            'password': 'password123',
            'student_number': '123456',
            'student_program': 'Bachelor of Science',
            'student_year': '2',
        }
        files = {
            'student_academic_record': (io.BytesIO(b"dummy"), 'record.pdf'),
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
        with client.session_transaction() as session:
            flashes = session.get('_flashes', [])
            assert ('danger', 'User already exists') in flashes

def test_signup_invalid_file_types(client, app):
    data = {
        'firstname': 'Jane',
        'lastname': 'Doe',
        'email': 'jane.doe@example.com',
        'password': 'password456',
        'student_number': '789123',
        'student_program': 'Bachelor of Arts',
        'student_year': '1',
    }
    files = {
        'student_academic_record': (io.BytesIO(b"content"), 'record.txt'),
        'student_schedule': (io.BytesIO(b"content"), 'schedule.docx'),
        'student_profile_picture': (io.BytesIO(b"content"), 'pic.gif'),
    }

    with app.app_context():
        with app.test_request_context():
            response = client.post(
                url_for('auth.signup'),
                data={**data, **files},
                content_type='multipart/form-data'
            )

        assert response.status_code == 200
        with client.session_transaction() as session:
            flashes = session.get('_flashes', [])
            assert ('danger', 'Invalid file type for academic record. Please upload a PDF.') in flashes
            assert ('danger', 'Invalid file type for schedule. Please upload a PDF.') in flashes
            assert ('danger', "Invalid file type for profile picture. Allowed types: 'jpeg', 'jpg', 'png'.") in flashes

def test_signup_no_profile_picture(client, app):
    data = {
        'firstname': 'Kilo',
        'lastname': 'Meter',
        'email': 'kilo.meter@example.com',
        'password': 'password123456',
        'student_number': '987654',
        'student_program': 'Bachelor of Science',
        'student_year': '2',
    }
    files = {
        'student_academic_record': (io.BytesIO(b"academic"), 'record.pdf'),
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
        with client.session_transaction() as session:
            flashes = session.get('_flashes', [])
            assert ('success', 'Signup successful!') in flashes

        user = User.query.filter_by(email=data['email']).first()
        assert user is not None
        assert user.profile_picture is None
