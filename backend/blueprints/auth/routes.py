from flask import Blueprint, render_template, redirect, url_for, request

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'student' and password == 'password':
            return redirect(url_for('students.index'))
        else:
            return "Invalid credentials", 401
    return "Could reach login page", 200

