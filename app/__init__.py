from flask import Flask, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import os
import mysql.connector 
from dotenv import load_dotenv
from flask_migrate import Migrate
from backend.blueprints.routes import register_blueprints
from app.extensions import db, jwt, migrate
from app.models import User  # ✅ Add this

load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

basedir = os.path.abspath(os.path.dirname(__file__))
css_path = os.path.join(basedir, 'static', 'css')
js_path = os.path.join(basedir, 'static', 'js')
img_path = os.path.join(basedir, 'images')
project_root = os.path.dirname(basedir)
load_dotenv(os.path.join(project_root, '.env'))

def create_app(test_config=None):
    app = Flask(
        __name__,
        static_folder=css_path,
        static_url_path='/static'
    )

    # ✅ Make `user` available to all templates
    @app.context_processor
    def inject_user():
        try:
            user = User.query.get(1)  # TEMP: Replace with get_jwt_identity() later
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

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{os.environ.get('DB_USER', 'root')}:{os.environ.get('DB_PASSWORD', '')}"
        f"@{os.environ.get('DB_HOST', 'localhost')}:{os.environ.get('DB_PORT', '3306')}/{os.environ.get('DB_NAME', 'ta_allocation')}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    jwt.init_app(app)
    register_blueprints(app)
    migrate.init_app(app, db)

    print("Routes loaded:")
    with app.app_context():
        for rule in app.url_map.iter_rules():
            print(rule)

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

    return app
