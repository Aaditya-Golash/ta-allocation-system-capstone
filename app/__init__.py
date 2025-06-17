from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
import os
import mysql.connector 
from dotenv import load_dotenv

from backend.blueprints.routes import register_blueprints
from app.extensions import db, jwt

load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'backend', '.env'))

#jwt = JWTManager()  # NEW: Initialize JWT manager

def create_app(test_config=None):
    app = Flask(__name__)

    # Default config
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'fallback_dev_key')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET', 'fallback_jwt_key')
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{os.environ.get('DB_USER', 'root')}:{os.environ.get('DB_PASSWORD', '')}"
        f"@{os.environ.get('DB_HOST', 'localhost')}:{os.environ.get('DB_PORT', '3306')}/{os.environ.get('DB_NAME', 'ta_allocation')}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Apply test config if provided
    if test_config is not None:
        app.config.update(test_config)

    db.init_app(app)
    jwt.init_app(app)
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

    return app