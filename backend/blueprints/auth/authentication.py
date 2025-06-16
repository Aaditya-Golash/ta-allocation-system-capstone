from flask import Blueprint, render_template, request, redirect, url_for, flash
from backend.blueprints.auth.services import create_user
from app.models import User
from app.extensions import db
import os

auth_bp = Blueprint('auth', __name__)

UPLOAD_FOLDER = 'app/static/uploads'
# auth_bp.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Ensure the upload folder exists

@auth_bp.route('/')
def index():
    return render_template('index.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        
        email = request.form['email'] 

        # Check if the user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('User already exists', 'danger')
            return render_template('signup.html')
        
        try:
            user, errors = create_user(request.form, request.files)
            if errors:
                for error in errors:
                    flash(error, 'danger')
                return render_template('signup.html')
        except Exception as e:
            db.session.rollback()
            # print(e)
            flash('An unexpected error occurred. Please try again.', 'danger')
            return render_template('signup.html')
        
        flash('Signup successful!', 'success')
        return redirect(url_for('auth.index'))

    return render_template('signup.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    return render_template('login.html')


@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():

    return render_template('logout.html')