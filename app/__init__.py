from flask import Flask, jsonify, send_from_directory, redirect, url_for, request, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_security import SQLAlchemyUserDatastore, current_user
import os
import mysql.connector
from pprint import pformat

import json as _json
import flask.json
flask.json.JSONEncoder = _json.JSONEncoder

from dotenv import load_dotenv
from app.backend.blueprints.routes import register_blueprints
from app.extensions import db, security, mail
from app.seed import seed
from app.models import User, Role
from app.backend.forms.signup_form import ExtendedRegisterForm
from app.backend.forms.reset_password_form import ExtendedResetForm

load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

basedir = os.path.abspath(os.path.dirname(__file__))
css_path = os.path.join(basedir, 'static', 'css')
js_path = os.path.join(basedir, 'static', 'js')
img_path = os.path.join(basedir, 'static', 'images')
project_root = os.path.dirname(basedir)


def create_app(test_config=None):

    app = Flask(
        __name__,
        static_folder=css_path,
        static_url_path='/static',
        template_folder='templates'
    )

    
    
    @app.route('/static/css/<path:filename>')
    def css_static(filename):
        return send_from_directory(css_path, filename)

    @app.route('/static/js/<path:filename>')
    def js_static(filename):
        return send_from_directory(js_path, filename)

    @app.route('/static/images/<path:filename>')
    def img_static(filename):
        return send_from_directory(img_path, filename)

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_secret')

    user = os.environ.get('MYSQL_USER')
    password = os.environ.get('MYSQL_PASSWORD')
    db_name = os.environ.get('MYSQL_DATABASE')
    db_host = os.environ.get('MYSQL_HOST')

    app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{user}:{password}@{db_host}/{db_name}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    app.config['UPLOAD_FOLDER'] = 'app/static/uploads'


    # ============ Flask-Security Configuration ============

    # set the system pepper and hashing
    app.config['SECURITY_PASSWORD_SALT'] = os.environ.get('SECURITY_PASSWORD_SALT')
    app.config['SECURITY_PASSWORD_HASH'] = 'pbkdf2_sha256'

    app.config['REMEMBER_COOKIE_SAMESITE'] = "strict"
    app.config['SESSION_COOKIE_SAMESITE'] = "strict"

    # Flask-Security service configs. Currently set to false for now
    app.config['SECURITY_SEND_REGISTER_EMAIL'] = False
    app.config['SECURITY_CHANGEABLE'] = False


    app.config['SECURITY_RECOVERABLE'] = True
    app.config['SECURITY_RESET_PASSWORD_TEMPLATE'] = 'security/custom_reset_password.html' 
    app.config['SECURITY_FORGOT_PASSWORD_TEMPLATE'] = 'security/custom_password_recovery.html'
    app.config['SECURITY_RESET_PASSWORD_FORM'] = ExtendedResetForm
    app.config['SECURITY_RESET_PASSWORD_WITHIN'] = "1 days"
    app.config['SECURITY_SEND_PASSWORD_RESET_EMAIL'] = True
    app.config['SECURITY_SEND_PASSWORD_RESET_NOTICE_EMAIL'] = True
    

    # Specifying custom templates
    app.config['SECURITY_LOGIN_USER_TEMPLATE'] = 'security/custom_login.html'
    app.config['SECURITY_POST_LOGIN_VIEW'] = 'auth.post_login_router'

    app.config['SECURITY_REGISTERABLE'] = True
    app.config['SECURITY_REGISTER_USER_TEMPLATE'] = 'security/custom_signup.html'
    app.config['SECURITY_REGISTER_FORM'] = ExtendedRegisterForm
    app.config['SECURITY_POST_REGISTER_HANDLER'] = 'app.backend.blueprints.auth.services.post_register_handler'


        # ─── MAIL CONFIG ───────────────────────────────────────────────────────
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')

    # mail config for Flask-Security
    app.config['SECURITY_EMAIL_SENDER'] = 'no-reply@localhost'

    print("\n" + "="*50)
    print("      !!! DEBUGGING FLASK-SECURITY CONFIG !!!")
    print(f"Reset Form in Config: {app.config.get('SECURITY_RESET_PASSWORD_FORM')}")
    print(f"Reset Template in Config: {app.config.get('SECURITY_RESET_PASSWORD_TEMPLATE')}")
    print("="*50 + "\n")



    # user_datastore is an object that Flask-Security uses to do its magic. It keeps track of the User and Role tables.
    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    # register user handler is being called in the init and not in the app config because the handler needs to interact with the user before it is saved
    security.init_app(app, user_datastore)

    # Apply test config if provided
    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    mail.init_app(app)
    register_blueprints(app)

        # ─── 404 ERROR HANDLER ────────────────────────────────────────────────────────
    # Renders a custom “Page Not Found” template, with a back‐link
    # that returns the user to the dashboard for whichever role
    # they’re currently using (falls back to login if none).
    @app.errorhandler(404)
    def page_not_found(err):
        from flask import session

        # Map each role key → (endpoint, label text)
        role_map = {
            'scheduler':  ('ta_coordinator.dashboard', 'Coordinator'),
            'instructor': ('instructors.dashboard',     'Instructor'),
            'student':    ('students.student_dashboard','Student'),
            'admin':      ('admin.admin_dashboard',     'Admin'),
        }

        # Determine the user’s “current_role” from the session
        role = session.get('current_role')
        if role in role_map:
            endpoint, label = role_map[role]
            back_url   = url_for(endpoint)
            role_label = label
        else:
            # Not logged in / no role set → send to login
            back_url   = url_for('security.login')
            role_label = 'Login'

        # Render the 404 page, passing back_url & role_label into the template
        return render_template(
            'error_pages/404.html',
            back_url   = back_url,
            role_label = role_label
        ), 404


    # ─── 403 FORBIDDEN HANDLER ────────────────────────────────────────────────────
    # Renders a “Forbidden” template with a back‐link that returns
    # the user to the dashboard of the role they’re actively using.
    @app.errorhandler(403)
    def forbidden(error):
        from flask_security import current_user

        # Same role→(endpoint, label) map as above
        role_map = {
            'scheduler':  ('ta_coordinator.dashboard', 'Coordinator'),
            'instructor': ('instructors.dashboard',     'Instructor'),
            'student':    ('students.student_dashboard','Student'),
            'admin':      ('admin.admin_dashboard',     'Admin'),
        }

        # Loop through roles; render the first one the user actually has
        for role, (endpoint, label) in role_map.items():
            if current_user.is_authenticated and current_user.has_role(role):
                return render_template(
                    'error_pages/403.html',
                    back_url   = url_for(endpoint),
                    role_label = label
                ), 403

        # Fallback: anonymous users go back to login
        return render_template(
            'error_pages/403.html',
            back_url   = url_for('security.login'),
            role_label = 'Login'
        ), 403



    # This decorator runs after every request. It is responsible for ensuring that pages that contain sensitive info, like
    # routes that require authentication and the login page, are not cached in the browser.
    # Pages stored in browser cache leave it open for anyone with access to the computer to view and is accessible through browser
    # back and forward buttons, so this prevents "access" (view) of pages that should be restricted from the user
    @app.after_request
    def add_nocache_header(response):
        if current_user and current_user.is_authenticated or request.endpoint == 'security.login':
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = 'no-cache'
            response.headers["Expires"] = '0'

        return response



    @app.route("/tas")
    def get_tas():
        conn = mysql.connector.connect(
            host=os.environ.get("DB_HOST", "localhost"),
            user=os.environ.get("DB_USER", "root"),
            password=os.environ.get("DB_PASSWORD", ""),
            database=os.environ.get("DB_NAME", "ta_allocation"),
            port=int(os.environ.get("DB_PORT", 3306))
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tas")
        tas = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(tas)
    
    create_database(app)

    return app

def create_database(app):
    with app.app_context():
        db.drop_all()
        print("Database dropped!")
        db.create_all()
        seed()

    print("Database created!")