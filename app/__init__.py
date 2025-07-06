from flask import Flask, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import os
import mysql.connector

import json as _json
import flask.json
flask.json.JSONEncoder = _json.JSONEncoder

from app.models import User
from app.extensions import login_manager

from dotenv import load_dotenv
from app.backend.blueprints.routes import register_blueprints
from app.extensions import db, jwt
from app.seed import seed

# Load blueprint‐specific env first, then root .env
load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))
project_root = os.path.dirname(os.path.abspath(os.path.dirname(__file__)))
load_dotenv(os.path.join(project_root, '.env'))

basedir = os.path.abspath(os.path.dirname(__file__))
css_path = os.path.join(basedir, 'static', 'css')
js_path  = os.path.join(basedir, 'static', 'js')
img_path = os.path.join(basedir, 'static', 'images')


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

    # Application config
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_secret')

    user    = os.environ.get('MYSQL_USER')
    password= os.environ.get('MYSQL_PASSWORD')
    db_name = os.environ.get('MYSQL_DATABASE')
    db_host = os.environ.get('MYSQL_HOST')

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f'mysql+pymysql://{user}:{password}@{db_host}/{db_name}'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    if test_config is not None:
        app.config.update(test_config)

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    login_manager.init_app(app)

    # Register all blueprints
    register_blueprints(app)

    @app.route("/tas")
    def get_tas():
        conn = mysql.connector.connect(
            host=os.environ.get("MYSQL_HOST", "mysql-server"),
            user=os.environ.get("MYSQL_USER", "root"),
            password=os.environ.get("MYSQL_PASSWORD", ""),
            database=os.environ.get("MYSQL_DATABASE", "ta_allocation"),
            port=int(os.environ.get("DB_PORT", 3306))
        )
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM tas")
        tas = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(tas)

    # Create or reset database & seed
    create_database(app)

    return app


def create_database(app):
    with app.app_context():
        db.drop_all()
        print("Database dropped!")
        db.create_all()
        seed()
    print("Database created!")
    
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))