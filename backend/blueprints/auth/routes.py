from flask import Blueprint, render_template, request, redirect, url_for
from werkzeug.security import generate_password_hash
from app.models import User
from app.extensions import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    return render_template('index.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        password_hash = generate_password_hash(password)

        new_user = User(email=email, password_hash=password_hash, role='student')
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('auth.index'))

    return render_template('signup.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    return render_template('login.html')


@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():

    return render_template('logout.html')