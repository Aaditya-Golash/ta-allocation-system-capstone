from flask_security.forms import RegisterForm
from wtforms import StringField, SelectField
from flask_wtf.file import FileField, FileAllowed
from wtforms.validators import DataRequired, Length, Regexp

# this form extends flask-security's built-in register form
class ExtendedRegisterForm(RegisterForm):
    firstname = StringField('First Name', [DataRequired()])
    lastname = StringField('Last Name', [DataRequired()])

    student_number = StringField('Student Number', [ 
    DataRequired(),
    Length(min=8, max=8, message="Student number must be 8 digits."),
    Regexp(r'^\d+$', message="Student number must contain only digits.")
    ])

    student_program = SelectField('Program', choices=[
        ('Computer Science', 'Computer Science'),
        ('Software Engineering', 'Software Engineering'),
        ('Computer Engineering', 'Computer Engineering'),
        ('Mathematics', 'Mathematics'),
        ('Physics', 'Physics'),
        ('Statistics', 'Statistics'),
        ('Other', 'Other')
    ], validators=[DataRequired()])

    student_year = SelectField('Year', choices=[
        ('1', 'First Year'),
        ('2', 'Second Year'),
        ('3', 'Third Year'),
        ('4', 'Fourth Year'),
        ('5', 'Fifth Year'),
        ('Graduate', 'Graduate')
    ], validators=[DataRequired()])

    student_profile_picture = FileField('Profile Photo (Optional)', validators=[
        FileAllowed(['jpg', 'jpeg', 'png'], 'Only jpg, jpeg, or png images are allowed.')
    ])