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
        #TO DO: Check Signup Form for name of the fields
        first_name = request.form['firstname']
        last_name = request.form['lastname'] 
        email = request.form['email'] 
        password = request.form['password'] 
        student_number = request.form['student_number'] 
        student_program = request.form['student_program'] 
        student_year = request.form['student_year'] 

        #TO DO: Check Signup Form for name of the fields
        student_academic_record = request.form['student_academic_record'] 
        student_schedule = request.form['student_schedule'] 
        student_profile_picture = request.form['student_profile_picture'] 
        password_hash = generate_password_hash(password)

        # Check if the user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template('signup.html', error='User already exists') #Check Signup Form
        
        # Create a new user
        new_user = User(firstname=first_name, lastname=last_name, email=email, password_hash=password_hash, role='student')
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