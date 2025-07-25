import os
import time
import atexit
import mysql.connector
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pprint import pformat

from flask import Flask, jsonify, send_from_directory, url_for, request, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_security import SQLAlchemyUserDatastore, current_user
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from apscheduler.schedulers.background import BackgroundScheduler
import flask.json
import json as _json
from dotenv import load_dotenv

from app.extensions import db, security, mail
from app.models import User, Role
from app.seed import seed
from app.backend.forms.signup_form import ExtendedRegisterForm
from app.backend.forms.reset_password_form import ExtendedResetForm
from app.backend.blueprints.routes import register_blueprints
from app.backend.notifications import notifications_bp
from app.backend.notification_stream import stream_bp
from app.backend.deadlines import remind_application_deadlines

# Ensure Flask’s JSON encoder is the standard one
flask.json.JSONEncoder = _json.JSONEncoder

# ---------------------------------------------------------------------
# Load environment variables
# ---------------------------------------------------------------------
load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

basedir = os.path.abspath(os.path.dirname(__file__))
css_path = os.path.join(basedir, 'static', 'css')
js_path = os.path.join(basedir, 'static', 'js')
img_path = os.path.join(basedir, 'static', 'images')
project_root = os.path.dirname(basedir)

PACIFIC = ZoneInfo("America/Vancouver")


def create_app(test_config=None):
    """Application factory."""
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

    @app.route('/static/js/<path:filename>')
    def js_static(filename):
        return send_from_directory(js_path, filename)

    @app.route('/static/images/<path:filename>')
    def img_static(filename):
        return send_from_directory(img_path, filename)

    # ---------------- Base Config ----------------
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_secret')

    mysql_user = os.getenv('MYSQL_USER')
    mysql_pass = os.getenv('MYSQL_PASSWORD')
    mysql_db = os.getenv('MYSQL_DATABASE')
    mysql_host = os.getenv('MYSQL_HOST', 'localhost')
    mysql_port = os.getenv('MYSQL_PORT', '3306')

    app.config['SQLALCHEMY_DATABASE_URI'] = f"mysql+pymysql://{mysql_user}:{mysql_pass}@{mysql_host}:{mysql_port}/{mysql_db}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join('app', 'static', 'uploads')

    # ---------------- Flask-Security ----------------
    app.config.update(
        SECURITY_PASSWORD_SALT=os.getenv('SECURITY_PASSWORD_SALT'),
        SECURITY_PASSWORD_HASH='pbkdf2_sha256',
        SECURITY_SEND_REGISTER_EMAIL=False,
        SECURITY_REGISTERABLE=True,
        SECURITY_CHANGEABLE=False,
        SECURITY_RECOVERABLE=True,
        SECURITY_LOGIN_USER_TEMPLATE='security/custom_login.html',
        SECURITY_POST_LOGIN_VIEW='auth.post_login_router',
        SECURITY_REGISTER_USER_TEMPLATE='security/custom_signup.html',
        SECURITY_REGISTER_FORM=ExtendedRegisterForm,
        SECURITY_POST_REGISTER_HANDLER='app.backend.blueprints.auth.services.post_register_handler',
        SECURITY_RESET_PASSWORD_TEMPLATE='security/custom_reset_password.html',
        SECURITY_FORGOT_PASSWORD_TEMPLATE='security/custom_password_recovery.html',
        SECURITY_RESET_PASSWORD_FORM=ExtendedResetForm,
        SECURITY_RESET_PASSWORD_WITHIN="1 days",
        SECURITY_SEND_PASSWORD_RESET_EMAIL=True,
        SECURITY_SEND_PASSWORD_RESET_NOTICE_EMAIL=True,
        REMEMBER_COOKIE_SAMESITE="strict",
        SESSION_COOKIE_SAMESITE="strict",
        SECURITY_EMAIL_SENDER='no-reply@localhost'
    )

    # ---------------- Mail Config ----------------
    app.config.update(
        MAIL_SERVER='smtp.gmail.com',
        MAIL_PORT=587,
        MAIL_USE_TLS=True,
        MAIL_USERNAME=os.getenv('MAIL_USERNAME'),
        MAIL_PASSWORD=os.getenv('MAIL_PASSWORD'),
        MAIL_DEFAULT_SENDER=os.getenv('MAIL_DEFAULT_SENDER')
    )

    # ---------------- Initialize Extensions ----------------
    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, user_datastore)
    db.init_app(app)
    mail.init_app(app)

    # Apply test config if provided
    if test_config:
        app.config.update(test_config)
    app.testing = app.config.get("TESTING", False)

    # ---------------- Blueprints ----------------
    register_blueprints(app)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(stream_bp)

    # ---------------- Wait for DB ----------------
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
    create_database(app)

    # ---------------- APScheduler ----------------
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

    # ---------------- Error Handlers ----------------
    @app.errorhandler(404)
    def page_not_found(err):
        from flask import session
        role_map = {
            'scheduler': ('ta_coordinator.dashboard', 'Coordinator'),
            'instructor': ('instructors.dashboard', 'Instructor'),
            'student': ('students.build_profile', 'Student'),
            'admin': ('admin.admin_dashboard', 'Admin'),
        }
        role = session.get('current_role')
        endpoint, label = role_map.get(role, ('security.login', 'Login'))
        return render_template('error_pages/404.html', back_url=url_for(endpoint), role_label=label), 404

    @app.errorhandler(403)
    def forbidden(error):
        from flask_security import current_user as fs_user
        role_map = {
            'scheduler': ('ta_coordinator.dashboard', 'Coordinator'),
            'instructor': ('instructors.dashboard', 'Instructor'),
            'student': ('students.candidate_home', 'Student'),
            'admin': ('admin.admin_dashboard', 'Admin'),
        }
        for role, (endpoint, label) in role_map.items():
            if fs_user.is_authenticated and fs_user.has_role(role):
                return render_template('error_pages/403.html', back_url=url_for(endpoint), role_label=label), 403
        return render_template('error_pages/403.html', back_url=url_for('security.login'), role_label='Login'), 403

    @app.after_request
    def add_nocache_header(response):
        if current_user.is_authenticated or request.endpoint == 'security.login':
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = 'no-cache'
            response.headers["Expires"] = '0'
        return response

    # ---------------- Example route ----------------
    @app.route("/tas")
    def get_tas():
        conn = mysql.connector.connect(
            host=mysql_host,
            user=mysql_user,
            password=mysql_pass,
            database=mysql_db,
            port=int(mysql_port)
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tas")
        tas = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(tas)

    return app


def create_database(app):
    """Drop and create all tables, then seed."""
    with app.app_context():
        db.drop_all()
        print("Database dropped!")
        db.create_all()
        seed()
    print("Database created!")
