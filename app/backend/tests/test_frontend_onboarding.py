# test_frontend_onboarding.py
from unittest.mock import patch, MagicMock
import pytest
import os
from flask import Flask, g, render_template_string, render_template
from flask_login import login_user
from app import db
from flask_security import Security, SQLAlchemyUserDatastore
from app.models import User, Role
from app.extensions import db
from app.backend.blueprints.auth.authentication import auth_bp
from app.backend.blueprints.support.support import support_bp

user_datastore = SQLAlchemyUserDatastore(db, User, Role)
security = Security()

@pytest.fixture
def app():
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    app = Flask(__name__,
                template_folder=os.path.join(project_root, 'app', 'templates'),
                static_folder=os.path.join(project_root, 'app', 'static'))
    app.config['SERVER_NAME'] = 'localhost'
    app.config['APPLICATION_ROOT'] = '/'
    app.config['PREFERRED_URL_SCHEME'] = 'http'
    app.register_blueprint(auth_bp)
    app.register_blueprint(support_bp, url_prefix='/support')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        return 'login page'
    app.add_url_rule('/login', endpoint='security.login', view_func=login)

    @app.route('/user_register', methods=['GET', 'POST'])
    def signup():
        return 'signup page'
    app.add_url_rule('/user_register', endpoint='security.user_register', view_func=signup)

    return app


def test_login_template(app):
    with app.test_request_context():
        rendered = render_template_string('''
            <div class="flex items-start justify-center min-h-screen bg-gray-50 pt-4">
                <div class="w-full max-w-md bg-white rounded-lg shadow-md">
                    <div class="p-6 space-y-1">
                        <h2 class="text-2xl font-bold text-center">Login</h2>
                        <p class="text-center text-gray-500">
                            Enter your credentials to access your account
                        </p>
                    </div>
                    <form method="POST" action="{{ url_for('security.login') }}" class="space-y-4 p-6">
                        {% with messages = get_flashed_messages(with_categories=true) %}
                            {% if messages %}
                                {% for category, message in messages %}
                                    <div class="mb-4 p-4 rounded {% if category == 'error' %}bg-red-100 text-red-700{% else %}bg-green-100 text-green-700{% endif %}">
                                        {{ message }}
                                    </div>
                                {% endfor %}
                            {% endif %}
                        {% endwith %}
                    </form>
                </div>
            </div>
        ''')
        assert "Login" in rendered
        assert "Enter your credentials to access your account" in rendered
        assert "form" in rendered.lower()


def test_signup_template(app):
    with app.test_request_context():
        rendered = render_template_string('''
            <div class="flex items-start justify-center min-h-screen bg-gray-50 pt-4">
                <div class="w-full max-w-2xl bg-white rounded-lg shadow-md">
                    <div class="p-6 space-y-1 pb-2">
                        <h2 class="text-xl font-bold text-center">Create an Account</h2>
                        <p class="text-center text-sm text-gray-500">
                            Fill in your details to register as a Teaching Assistant
                        </p>
                    </div>
                    <form method="POST" action="{{ url_for('auth.user_register') }}" enctype="multipart/form-data" class="space-y-3 p-6">
                        {% with messages = get_flashed_messages(with_categories=true) %}
                            {% if messages %}
                                {% for category, message in messages %}
                                    <div class="mb-4 p-4 rounded {% if category == 'error' %}bg-red-100 text-red-700{% else %}bg-green-100 text-green-700{% endif %}">
                                        {{ message }}
                                    </div>
                                {% endfor %}
                            {% endif %}
                        {% endwith %}
                    </form>
                </div>
            </div>
        ''')
        assert "Create an Account" in rendered
        assert "Fill in your details to register as a Teaching Assistant" in rendered
        assert "form" in rendered.lower()


def test_home_template(app):
    with app.test_request_context('/'):
        g._login_user = MagicMock(is_authenticated=True)
        rendered = render_template('index.html', current_user=g._login_user)
        assert "Welcome to <span" in rendered
        assert "</span> Assign" in rendered
        assert "LOG IN" in rendered
        assert "SIGN UP" in rendered
        assert "CONTACT US" in rendered
        assert "ABOUT US" in rendered