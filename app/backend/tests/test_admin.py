import pytest
from app.models import User
from app.extensions import db
from werkzeug.security import check_password_hash
from backend.blueprints.admin.admin import admin_bp
from flask import Flask
from app.models import User
from app.extensions import db
from werkzeug.security import check_password_hash
import os
from werkzeug.security import generate_password_hash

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

    app.register_blueprint(admin_bp, url_prefix='/admin')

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
def editable_user(app):
    with app.app_context():
        user = User(
            firstname='Edit',
            lastname='Target',
            email='edit@example.com',
            password_hash=generate_password_hash('oldpass123'),
            role='admin'
        )
        db.session.add(user)
        db.session.commit()
        # Re-fetch the user so it's bound to the current session
        user = db.session.get(User,user.id)
        return user

def test_admin_edit_user_post(client, app, editable_user):

        # Use Flask test client to simulate POST
        new_data = {
            'new_email': 'updated@example.com',
            'confirm_email': 'updated@example.com',
            'password': 'newpass123',
            'confirm_password': 'newpass123',
        }

        response = client.post(
            f'/admin/user/{editable_user.id}/edit',
            data=new_data,
            follow_redirects=True
        )

        assert response.status_code == 200

        # Verify database changes
        updated_user = db.session.get(User, editable_user.id)
        assert updated_user.email == 'updated@example.com'
        assert check_password_hash(updated_user.password_hash, 'newpass123')
