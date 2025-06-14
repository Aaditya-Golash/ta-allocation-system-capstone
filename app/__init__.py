from flask import Flask, jsonify
import os
import mysql.connector

db = SQLAlchemy()

from backend.blueprints.routes import register_blueprints

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:password@localhost/ta_allocation'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
register_blueprints(app)

@app.route("/tas")
def get_tas():
    conn = mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "yourdb"),
        port=int(os.environ.get("DB_PORT", 3306))
    )

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tas")
    tas = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(tas)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)
