import os
import mysql.connector
from pprint import pformat
from datetime import datetime
import json as _json
import flask.json

from flask import (
    Flask, jsonify, send_from_directory,
    redirect, url_for, request, render_template
)
from flask_sqlalchemy import SQLAlchemy
from flask_security import SQLAlchemyUserDatastore, current_user
from dotenv import load_dotenv

from app.extensions import db, security, mail
from app.models import User, Role
from app.seed import seed
from app.backend.forms.signup_form import ExtendedRegisterForm
from app.backend.blueprints.routes import register_blueprints

# ensure Flask’s JSON encoder is the standard one
flask.json.JSONEncoder = _json.JSONEncoder

# load environment from backend/.env
base = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(base, 'backend', '.env'))

def create_app(test_config=None):
    # —— Flask setup —————————————————————————————————————————————
    app = Flask(
        __name__,
        static_folder=os.path.join(base, 'static', 'css'),
        static_url_path='/static/css',
        template_folder='templates'
    )

    # serve JS & images from custom folders
    @app.route('/static/js/<path:fname>')
    def js_static(fname):
        return send_from_directory(os.path.join(base, 'static', 'js'), fname)

    @app.route('/static/images/<path:fname>')
    def img_static(fname):
        return send_from_directory(os.path.join(base, 'static', 'images'), fname)

    # —— Config —————————————————————————————————————————————————————
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_secret')

    mysql_user     = os.getenv('MYSQL_USER')
    mysql_pass     = os.getenv('MYSQL_PASSWORD')
    mysql_db       = os.getenv('MYSQL_DATABASE')
    mysql_host     = os.getenv('MYSQL_HOST', 'localhost')
    mysql_port     = os.getenv('MYSQL_PORT', '3306')

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{mysql_user}:{mysql_pass}"
        f"@{mysql_host}:{mysql_port}/{mysql_db}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join('app', 'static', 'uploads')

    # —— Flask-Security —————————————————————————————————————————————
    app.config['SECURITY_PASSWORD_SALT']      = os.getenv('SECURITY_PASSWORD_SALT')
    app.config['SECURITY_PASSWORD_HASH']      = 'pbkdf2_sha256'
    app.config['SECURITY_SEND_REGISTER_EMAIL']= False
    app.config['SECURITY_RECOVERABLE']        = False
    app.config['SECURITY_CHANGEABLE']         = False
    app.config['SECURITY_REGISTERABLE']       = True
    app.config['SECURITY_LOGIN_USER_TEMPLATE']= 'security/custom_login.html'
    app.config['SECURITY_POST_LOGIN_VIEW']    = 'auth.post_login_router'
    app.config['SECURITY_REGISTER_USER_TEMPLATE']= 'security/custom_signup.html'
    app.config['SECURITY_REGISTER_FORM']         = ExtendedRegisterForm
    app.config['SECURITY_POST_REGISTER_HANDLER']= 'app.backend.blueprints.auth.services.post_register_handler'
    app.config['REMEMBER_COOKIE_SAMESITE']    = "strict"
    app.config['SESSION_COOKIE_SAMESITE']     = "strict"

    # —— Mail —————————————————————————————————————————————————————
    app.config['MAIL_SERVER']       = 'smtp.gmail.com'
    app.config['MAIL_PORT']         = 587
    app.config['MAIL_USE_TLS']      = True
    app.config['MAIL_USERNAME']     = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD']     = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER']= os.getenv('MAIL_DEFAULT_SENDER')

    # init extensions
    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, user_datastore)
    db.init_app(app)
    mail.init_app(app)

    # register your blueprints
    register_blueprints(app)

    # apply test config overrides
    if test_config:
        app.config.update(test_config)

    # —— Error handlers ——————————————————————————————————————————
    @app.errorhandler(404)
    def page_not_found(err):
        from flask import session
        role_map = {
            'scheduler':  ('ta_coordinator.dashboard', 'Coordinator'),
            'instructor': ('instructors.dashboard',     'Instructor'),
            'student':    ('students.candidate_home',   'Student'),
            'admin':      ('admin.admin_dashboard',     'Admin'),
        }
        role = session.get('current_role')
        if role in role_map:
            endpoint, label = role_map[role]
            return render_template(
                'error_pages/404.html',
                back_url   = url_for(endpoint),
                role_label = label
            ), 404
        return redirect(url_for('security.login')), 404

    @app.errorhandler(403)
    def forbidden(err):
        role_map = {
            'scheduler':  ('ta_coordinator.dashboard', 'Coordinator'),
            'instructor': ('instructors.dashboard',     'Instructor'),
            'student':    ('students.candidate_home',   'Student'),
            'admin':      ('admin.admin_dashboard',     'Admin'),
        }
        for role, (endpoint, label) in role_map.items():
            if current_user.is_authenticated and current_user.has_role(role):
                return render_template(
                    'error_pages/403.html',
                    back_url   = url_for(endpoint),
                    role_label = label
                ), 403
        return render_template(
            'error_pages/403.html',
            back_url   = url_for('security.login'),
            role_label = 'Login'
        ), 403

    # —— No-cache headers —————————————————————————————————————————
    @app.after_request
    def add_nocache_header(response):
        if (current_user.is_authenticated or request.endpoint == 'security.login'):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"]        = "no-cache"
            response.headers["Expires"]       = "0"
        return response

    # —— TAS API endpoint —————————————————————————————————————————
    @app.route("/tas")
    def get_tas():
        conn = mysql.connector.connect(
            host     = mysql_host,
            user     = mysql_user,
            password = mysql_pass,
            database = mysql_db,
            port     = int(mysql_port)
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tas")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(rows)

    # —— Bootstrap (drops & recreates on each startup) ——————————————————
    create_database(app)

    return app


def create_database(app):
    with app.app_context():
        db.drop_all()
        print("Database dropped!")
        db.create_all()
        seed()
    print("Database created!")
