from flask_security.forms import RegisterFormV2
from wtforms import StringField, SelectField, PasswordField
from flask_wtf.file import FileField, FileAllowed
from wtforms.validators import DataRequired, Length, Regexp, EqualTo
from .validators.validators import FileSizeLimit

# this form extends flask-security's built-in register form
class ExtendedRegisterForm(RegisterFormV2):
    firstname = StringField('First Name', [DataRequired()])
    lastname = StringField('Last Name', [DataRequired()])

    password = PasswordField('Password', 
        [DataRequired(message="You must create a password."),
        Length(min=8, message="Password must be at least 8 characters long."),
        Regexp(r'(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*\W)',message="Password must contain at least one digit, one lowercase letter, one uppercase letter, and one special character.")
    ])
    
    password_confirm = PasswordField('Confirm Password', [
        DataRequired(message="You must confirm your password."),
        EqualTo('password', message="Passwords must match")
    ])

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
        FileAllowed(['jpg', 'jpeg', 'png'], 'Only jpg, jpeg, or png images are allowed.'),
        FileSizeLimit(max_size_in_mb=5)
    ])

    # printing to see if the form validates properly
    def validate(self, **kwargs):
        print("\n" + "="*20 + " FORM VALIDATE METHOD CALLED " + "="*20)
        print("--- Form Data Before Validation ---")
        # Print the data for each field to see what was populated
        print(f"Firstname: {self.firstname.data}")
        print(f"Lastname: {self.lastname.data}")
        print(f"Email: {self.email.data}")
        print(f"Student Number: {self.student_number.data}")
        # Add prints for any other fields you want to inspect
        print("--- End Form Data ---")
        
        rv = super().validate(**kwargs)
        
        print(f"--- Built-in Validation Result: {rv} ---")
        if not rv:
            print(f"--- Validation Errors: {self.errors} ---")
        print("="*60 + "\n")
        
        return rv