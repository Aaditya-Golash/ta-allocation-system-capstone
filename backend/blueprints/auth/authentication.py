from flask import Blueprint, render_template, request, redirect, url_for
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from app.models import User
from app.extensions import db
import os

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    return render_template('index.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form.get('confirm_password')
        student_number = request.form.get('student_number')
        program = request.form.get('program')
        year = request.form.get('year')
        resume = request.files.get('resume')
        schedule = request.files.get('schedule')
        profile_photo = request.files.get('profile_photo')

        if password != confirm_password:
            return "Passwords do not match", 400

        return redirect(url_for('auth.index'))

    return render_template('signup.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    return render_template('login.html')


@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():

    return render_template('logout.html')