from flask import Flask, jsonify, send_from_directory, url_for, request, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_security import SQLAlchemyUserDatastore, current_user
import os
import mysql.connector
import time
from pprint import pformat
from zoneinfo import ZoneInfo
from datetime import datetime, timedelta
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from apscheduler.schedulers.background import BackgroundScheduler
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

from dotenv import load_dotenv
from app.backend.blueprints.routes import register_blueprints
from app.extensions import db, security, mail
from app.seed import seed
from app.models import User, Role
from app.backend.forms.signup_form import ExtendedRegisterForm
from app.backend.forms.reset_password_form import ExtendedResetForm
from app.backend.notifications import notifications_bp
from app.backend.notification_stream import stream_bp
from app.backend.deadlines import remind_application_deadlines

from apscheduler.schedulers.background import BackgroundScheduler
import atexit

# ---------------------------------------------------------------------
# Load env
# ---------------------------------------------------------------------
load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

basedir      = os.path.abspath(os.path.dirname(__file__))
css_path     = os.path.join(basedir, 'static', 'css')
js_path      = os.path.join(basedir, 'static', 'js')
img_path     = os.path.join(basedir, 'static', 'images')
project_root = os.path.dirname(basedir)

PACIFIC = ZoneInfo("America/Vancouver")


def create_app(test_config=None):
    # —— Flask setup —————————————————————————————————————————————
    app = Flask(
        __name__,
        static_folder=os.path.join(basedir, 'static'),
        static_url_path='/static',
        template_folder='templates'
    )

    # ---------------- Static asset helpers ----------------
    @app.route('/static/css/<path:filename>')
    def css_static(filename):
        return send_from_directory(css_path, filename)

    @app.route('/static/images/<path:fname>')
    def img_static(fname):
        return send_from_directory(os.path.join(base, 'static', 'images'), fname)

    # ---------------- Base config ----------------
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_secret')

    user     = os.environ.get('MYSQL_USER')
    password = os.environ.get('MYSQL_PASSWORD')
    db_name  = os.environ.get('MYSQL_DATABASE')
    db_port = os.environ.get('MYSQL_PORT', '3306') 
    db_host  = os.environ.get('MYSQL_HOST')

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{user}:{password}"
        f"@{db_host}:{db_port}/{db_name}"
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

    # Flask-Security
    app.config['SECURITY_PASSWORD_SALT'] = os.environ.get('SECURITY_PASSWORD_SALT')
    app.config['SECURITY_PASSWORD_HASH'] = 'pbkdf2_sha256'
    app.config['REMEMBER_COOKIE_SAMESITE'] = "strict"
    app.config['SESSION_COOKIE_SAMESITE'] = "strict"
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
    # user_datastore is an object that Flask-Security uses to do its magic. It keeps track of the User and Role tables.
    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    # register user handler is being called in the init and not in the app config because the handler needs to interact with the user before it is saved
    security.init_app(app, user_datastore)

    # Apply test config if provided
    if test_config is not None:
        app.config.update(test_config)
    app.testing = app.config.get("TESTING", False)

    # Init extensions
    db.init_app(app)
    mail.init_app(app)

    # ----- Flask-Security init (guard against double registration) -----
    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    if 'security' not in app.blueprints:
        security.init_app(app, user_datastore)
    else:
        # blueprint already registered elsewhere; just ensure datastore is set
        security.datastore = user_datastore
    # -------------------------------------------------------------------

    # Register project blueprints
    register_blueprints(app)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(stream_bp)

    # -------- Wait until DB responds --------
    def _wait_for_db(timeout=60, interval=1):
        start = time.time()
        while time.time() - start < timeout:
            try:
                with app.app_context():
                    db.session.execute(text("SELECT 1"))
                return
            except Exception:
                time.sleep(interval)
        raise RuntimeError("Database never became available")

    _wait_for_db()

    # -------- Create / seed DB --------
    create_database(app)

    # -------- APScheduler (skip in tests) --------
    start_jobs = (
        not app.testing and
        not app.config.get("DISABLE_SCHEDULER") and
        (not app.debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true")
    )

    if start_jobs:
        scheduler = BackgroundScheduler(daemon=True, timezone=PACIFIC)

        def _deadline_job():
            try:
                with app.app_context():
                    remind_application_deadlines(days_before=2)
            except OperationalError:
                app.logger.warning("Deadline job skipped; DB not ready yet.")

        # Delay first run 6s so seed + initial polling finish
        first_run = datetime.now(PACIFIC) + timedelta(seconds=6)

        scheduler.add_job(
            _deadline_job,
            trigger='interval',
            minutes=5,
            id='deadline_reminder',
            replace_existing=True,
            next_run_time=first_run,
            misfire_grace_time=120,
            coalesce=True
        )
        scheduler.start()
        app.extensions['scheduler'] = scheduler
        atexit.register(lambda: scheduler.shutdown(wait=False))

    # ---------------- Error handlers ----------------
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
            back_url   = url_for(endpoint)
            role_label = label
        else:
            back_url   = url_for('security.login')
            role_label = 'Login'
        return render_template('error_pages/404.html', back_url=back_url, role_label=role_label), 404

    @app.errorhandler(403)
    def forbidden(error):
        from flask_security import current_user as fs_user
        role_map = {
            'scheduler':  ('ta_coordinator.dashboard', 'Coordinator'),
            'instructor': ('instructors.dashboard',     'Instructor'),
            'student':    ('students.candidate_home',   'Student'),
            'admin':      ('admin.admin_dashboard',     'Admin'),
        }
        for role, (endpoint, label) in role_map.items():
            if fs_user.is_authenticated and fs_user.has_role(role):
                return render_template('error_pages/403.html', back_url=url_for(endpoint), role_label=label), 403
        return render_template('error_pages/403.html', back_url=url_for('security.login'), role_label='Login'), 403

    # ---------------- Cache headers ----------------
    @app.after_request
    def add_nocache_header(response):
        if (current_user.is_authenticated or request.endpoint == 'security.login'):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = 'no-cache'
            response.headers["Expires"] = '0'
        return response

    # ---------------- Example route ----------------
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
        return jsonify(tas)

    return app


def create_database(app):
    with app.app_context():
        db.drop_all()
        print("Database dropped!")
        db.create_all()
        seed()
    print("Database created!")
