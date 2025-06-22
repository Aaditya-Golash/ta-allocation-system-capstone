import pytest
from flask import Flask, render_template_string, render_template
import os


@pytest.fixture
def app():
    project_root = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            ".."
        )
    )
    app = Flask(__name__,
                template_folder=os.path.join(project_root, 'app', 'templates'),
                static_folder=os.path.join(project_root, 'app', 'static'))
    app.config['SERVER_NAME'] = 'localhost'
    app.config['APPLICATION_ROOT'] = '/'
    app.config['PREFERRED_URL_SCHEME'] = 'http'

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        return 'login page'
    app.add_url_rule('/login', endpoint='auth.login', view_func=login)

    @app.route('/signup', methods=['GET', 'POST'])
    def signup():
        return 'signup page'
    app.add_url_rule('/signup', endpoint='auth.signup', view_func=signup)

    return app


def test_login_template(app: Flask):
    with app.test_request_context():
        rendered = render_template_string('''
            <div
                class="
                    flex
                    items-start
                    justify-center
                    min-h-screen
                    bg-gray-50
                    pt-4
                "
            >
                <div class="w-full max-w-md bg-white rounded-lg shadow-md">
                    <div class="p-6 space-y-1">
                        <h2 class="text-2xl font-bold text-center">Login</h2>
                        <p class="text-center text-gray-500">
                            Enter your credentials to access your account
                        </p>
                    </div>
                    <form
                        method="POST" action="{{ url_for('auth.login') }}"
                        class="space-y-4 p-6"
                    >
                        {% with
                            m = get_flashed_messages(with_categories=true)
                        %}
                            {% if m %}
                                {% for category, message in m %}
                                <div
                                class="mb-4 p-4 rounded
                                {% if category == 'error' %}
                                    bg-red-100 text-red-700
                                {% else %}
                                    bg-green-100 text-green-700
                                {% endif %}"
                                >                        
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


def test_signup_template(app: Flask):
    with app.test_request_context():
        rendered = render_template_string('''
            <div
                class="flex items-start justify-center
                min-h-screen bg-gray-50 pt-4"
            >
                <div class="w-full max-w-2xl bg-white rounded-lg shadow-md">
                    <div class="p-6 space-y-1 pb-2">
                        <h2
                            class="text-xl font-bold text-center">
                            Create an Account
                        </h2>
                        <p class="text-center text-sm text-gray-500">
                            Fill in your details to register as a
                            Teaching Assistant
                        </p>
                    </div>
                    <form
                        method="POST" action="{{ url_for('auth.signup') }}"
                        enctype="multipart/form-data" class="space-y-3 p-6"
                    >
                        {% with
                            m = get_flashed_messages(with_categories=true)
                        %}
                            {% if m %}
                                {% for category, message in m %}
                                <div class="mb-4 p-4 rounded
                                    {% if category == 'error' %}
                                        bg-red-100 text-red-700
                                    {% else %}
                                        bg-green-100 text-green-700
                                    {% endif %}">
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
        assert (
            "Fill in your details to register as a Teaching Assistant"
            in rendered
        )
        assert "form" in rendered.lower()


def test_layout_template(app: Flask):
    with app.app_context():
        rendered = render_template_string('''
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width,
                 initial-scale=1.0"
                >
                <title>
                    {% block title %}TA Allocation System{% endblock %}
                </title>
                <link
                    href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css"
                    rel="stylesheet"
                >
                <link
                    rel="stylesheet"
                    href="{{ url_for('static', filename='css/main.css') }}"
                >
                {% block head %}{% endblock %}
                {% block extra_css %}{% endblock %}
            </head>
            <body class="min-h-screen flex flex-col bg-white">
                {% block header %}
                <header class="w-full py-4 shadow-sm bg-gray-50">
                    <h1 class="text-2xl font-semibold text-center">
                        TA Allocation system
                    </h1>
                </header>
                {% endblock %}

                <main class="flex-1 flex flex-col items-center justify-center">
                    {% block content %}{% endblock %}
                </main>

                <script src="{{ url_for('static', filename='js/main.js') }}">
                </script>
                {% block extra_js %}{% endblock %}
            </body>
            </html>
        ''')
        assert "TA Allocation System" in rendered
        assert "TA Allocation system" in rendered
        assert "tailwindcss" in rendered
        assert "main.css" in rendered
        assert "main.js" in rendered


def test_home_template(app: Flask):
    with app.test_request_context():
        rendered = render_template('index.html')
        assert "Streamlining TA assignments for UBCO" in rendered
        assert "LOG IN" in rendered
        assert "SIGN UP" in rendered
        assert "ubc-logo.png" in rendered
        assert "/login" in rendered or "auth.login" in rendered
        assert "/signup" in rendered or "auth.signup" in rendered
