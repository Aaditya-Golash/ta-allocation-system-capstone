from flask_security.forms import RegisterFormV2
from wtforms import StringField, SelectField, PasswordField
from flask_wtf.file import FileField, FileAllowed
from wtforms.validators import DataRequired, Length, Regexp, EqualTo, Email, ValidationError
from .validators.validators import FileSizeLimit
from app.models import User

# this form extends flask-security's built-in register form
class ExtendedRegisterForm(RegisterFormV2):
    # Override the email field with less strict validation
    email = StringField('Email', [
        DataRequired(message="Email is required"),
        Email(message="Invalid email format")
    ])

    firstname = StringField('First Name', [DataRequired()])
    lastname = StringField('Last Name', [DataRequired()])

    password = PasswordField('Password', [
            DataRequired(message="You must create a password."),
            Regexp(r'(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*\W)',message="Password must contain at least one digit, one lowercase letter, one uppercase letter, and one special character.")
        ])
    
    password_confirm = PasswordField('Confirm Password', [
        DataRequired(message="You must confirm your password."),
        EqualTo('password', message="Passwords must match")
    ])

    student_number = StringField('Student Number', [ 
        DataRequired(),
        Length(min=8, max=8, message="Student number must be exactly 8 digits."),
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
    ], render_kw={'required': False})

    def validate_email(self, field):
        # Strip whitespace from email
        if field.data:
            field.data = field.data.strip()
        
        if not field.data:
            raise ValidationError("Email is required")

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
        
        # First validate all fields
        if not super().validate(**kwargs):
            print(f"--- Built-in Validation Result: False ---")
            print(f"--- Validation Errors: {self.errors} ---")
            print("="*60 + "\n")
            return False

        # Then check for duplicate student number
        existing = User.query.filter_by(student_number=self.student_number.data).first()
        if existing:
            self.student_number.errors.append("This student number is already registered.")
            print(f"Duplicate student number found: {self.student_number.data}")
            return False
        
        print("--- Built-in Validation Result: True ---")
        print("="*60 + "\n")
        return True