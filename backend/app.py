from flask import Flask, jsonify
import mysql.connector
import os
from backend.blueprints.students.routes import students_bp
from backend.blueprints.instructors.routes import instructors_bp
from backend.blueprints.taCoordinators.routes import taCoordinator_bp
from backend.blueprints.admin.routes import admin_bp
from backend.blueprints.auth.routes import auth_bp

app = Flask(__name__)

app.register_blueprint(auth_bp)
app.register_blueprint(students_bp, url_prefix='/students')
app.register_blueprint(instructors_bp, url_prefix='/instructors')
app.register_blueprint(taCoordinator_bp, url_prefix='/coordinators')
app.register_blueprint(admin_bp, url_prefix='/admin')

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
