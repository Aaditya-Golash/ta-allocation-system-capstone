from flask import Flask, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_security import Security, SQLAlchemyUserDatastore, UserMixin, RoleMixin, login_required, roles_required, roles_accepted, current_user
import os
import mysql.connector

import json as _json
import flask.json
flask.json.JSONEncoder = _json.JSONEncoder

from dotenv import load_dotenv
from app.backend.blueprints.routes import register_blueprints
from app.extensions import db, security
from app.seed import seed
from app.models import User, Role

load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

basedir = os.path.abspath(os.path.dirname(__file__))
css_path = os.path.join(basedir, 'static', 'css')
js_path = os.path.join(basedir, 'static', 'js')
img_path = os.path.join(basedir, 'static', 'images')
project_root = os.path.dirname(basedir)
load_dotenv(os.path.join(project_root, '.env'))



def create_app(test_config=None):

    app = Flask(
        __name__,
        static_folder=css_path,
        static_url_path='/static',
        template_folder='templates'
    )

    try:
        import bcrypt
        print("--- !!! BCRYPT DEBUGGER !!! ---")
        print(f"PATH IS: {bcrypt.__file__}")
        print("--- !!! END DEBUGGER !!! ---")
    except Exception as e:
        print(f"--- !!! BCRYPT DEBUGGER FAILED: {e} !!! ---")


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

    # ============ Flask-Security Configuration ============

    # set the system pepper and hashing
    app.config['SECURITY_PASSWORD_SALT'] = os.environ.get('SECURITY_PASSWORD_SALT')
    app.config['SECURITY_PASSWORD_HASH'] = 'bcrypt'

    # Flask-Security service configs. Currently set to false for now
    app.config['SECURITY_REGISTERABLE'] = False
    app.config['SECURITY_SEND_REGISTER_EMAIL'] = False
    app.config['SECURITY_RECOVERABLE'] = False
    app.config['SECURITY_CHANGEABLE'] = False

    # Specifying custom templates
    # app.config['SECURITY_LOGIN_USER_TEMPLATE'] = 'custom_login.html'

    # user_datastore is an object that Flask-Security uses to do its magic. It keeps track of the User and Role tables.
    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, user_datastore)

    # Apply test config if provided
    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    register_blueprints(app)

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