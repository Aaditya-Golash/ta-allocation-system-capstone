from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, EmailField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length, Regexp
from app.models import User

class CreateUserForm(FlaskForm):
    def __init__(self, submit_label='Create User', *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.submit.label.text = submit_label
        
    firstname = StringField('First Name', validators=[DataRequired()])
    lastname = StringField('Last Name', validators=[DataRequired()])
    
    email = EmailField('Email', validators=[DataRequired(), Email()])
    confirm_email = EmailField('Confirm Email', validators=[DataRequired(), EqualTo('email', message='Emails must match.')])

    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8),
        Regexp(
            r'^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])(?=.*[@$!%*?&^#_~]).*$',
            message="Password must contain at least one lowercase letter, one uppercase letter, one number, and one special character."
        )
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    
    student_number = student_number = StringField(
        'Student Number',
        validators=[
            Regexp(r'^\d{8}$', message="Student number must be exactly 8 digits.")
        ]
    )

    student_program = student_program = SelectField(
        'Program',
        choices=[
            ('', 'Select your program'),
            ('Computer Science', 'Computer Science'),
            ('Software Engineering', 'Software Engineering'),
            ('Computer Engineering', 'Computer Engineering'),
            ('Mathematics', 'Mathematics'),
            ('Physics', 'Physics'),
            ('Statistics', 'Statistics'),
            ('Other', 'Other'),
        ],
        validators=[DataRequired()]
    )
    student_year = student_year = SelectField(
        'Year',
        choices=[
            ('', 'Select your year'),
            ('1', 'First Year'),
            ('2', 'Second Year'),
            ('3', 'Third Year'),
            ('4', 'Fourth Year'),
            ('5', 'Fifth Year'),
            ('Graduate', 'Graduate'),
        ],
        validators=[DataRequired()]
    )
    
    submit = SubmitField('Create User')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already in use. Please choose a different one.')