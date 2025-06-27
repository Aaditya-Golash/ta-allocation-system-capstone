from flask import Flask, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
import os
import mysql.connector 
from dotenv import load_dotenv

from backend.blueprints.routes import register_blueprints
from app.extensions import db, jwt, migrate
from app.models import User
from app.seed import seed

# Load envs
project_root = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(project_root, '..', 'backend', '.env'))
load_dotenv(os.path.join(project_root, '.env'))  # fallback if needed

# Asset paths
basedir = os.path.abspath(os.path.dirname(__file__))
css_path = os.path.join(basedir, 'static', 'css')
js_path = os.path.join(basedir, 'static', 'js')
img_path = os.path.join(basedir, 'images')

def create_app(test_config=None):
    app = Flask(
        __name__,
        static_folder=css_path,
        static_url_path='/static'
    )

    # Make dev user available to templates (TEMP)
    @app.context_processor
    def inject_user():
        try:
            user = User.query.get(1)
            return dict(user=user)
        except:
            return dict(user=None)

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

    # Prefer docker vars if available
    if os.getenv('MYSQL_DATABASE'):
        user = os.getenv('MYSQL_USER')
        password = os.getenv('MYSQL_PASSWORD')
        db_name = os.getenv('MYSQL_DATABASE')
        db_host = os.getenv('DB_HOST', 'mysql-server')
        app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{user}:{password}@{db_host}/{db_name}'
    else:
        app.config['SQLALCHEMY_DATABASE_URI'] = (
            f"mysql+pymysql://{os.getenv('DB_USER', 'root')}:{os.getenv('DB_PASSWORD', '')}"
            f"@{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '3306')}/{os.getenv('DB_NAME', 'ta_allocation')}"
        )

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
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
