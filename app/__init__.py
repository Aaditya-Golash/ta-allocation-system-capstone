from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
import mysql.connector 
from dotenv import load_dotenv
from backend.blueprints.routes import register_blueprints
from app.extensions import db

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.secret_key = os.getenv('SECRET_KEY')

    if not app.secret_key:
        raise RuntimeError("SECRET_KEY environment variable not set")
    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{os.environ.get('DB_USER', 'root')}:{os.environ.get('DB_PASSWORD', '')}"
        f"@{os.environ.get('DB_HOST', 'localhost')}:{os.environ.get('DB_PORT', '3306')}/{os.environ.get('DB_NAME', 'ta_allocation')}"
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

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

    return app
