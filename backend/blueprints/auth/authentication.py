from flask import Blueprint, render_template, request, redirect, url_for
from backend.blueprints.auth.services import create_user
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

        if User.query.filter_by(email=email).first():
            return "Email already registered", 409

        if request.form['password'] != request.form.get('confirm_password'):
            return "Passwords do not match", 400

        try:
            create_user(request.form, request.files)
        except Exception as e:
            db.session.rollback()
            return str(e), 500

        return redirect(url_for('auth.index'))

    return render_template('signup.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    return render_template('login.html')


@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():

    return render_template('logout.html')