from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, EmailField, FieldList, FormField
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length, Regexp
from app.models import User, UserRole, Role
import re

class RoleFieldForm(FlaskForm):
    role = SelectField(
        choices=[
            ('1', 'Student'),
            ('2', 'Instructor'),
            ('3', 'TA Coordinator'),
            ('4', 'Admin'),
        ],
        validators=[DataRequired()],
        label=''
    )

class CreateUserForm(FlaskForm):
    def __init__(self, user_id=None, submit_label='Create User', role_name=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_id = user_id
        self.submit.label.text = submit_label
        self.original_role = role_name
        if self.user_id is not None:
            self.password.validators = []
            self.confirm_password.validators = []

    roles = FieldList(FormField(RoleFieldForm), min_entries=1, label='User Roles')
        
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
    )

    student_program = student_program = SelectField(
        'Program',
        choices=[
            ('', 'Select your program'),
            ('Computer Science', 'Computer Science'),
            ('Data Science', 'Data Science'),
            ('Environmental Analytics', 'Environmental Analytics'),
            ('Mathematics', 'Mathematics'),
            ('Physics', 'Physics'),
            ('Statistics', 'Statistics'),
            ('Other', 'Other'),
        ],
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
        ]
    )
    
    submit = SubmitField('Create User')

    def validate_email(self, email):
        # when update with same email don't check this
        user = User.query.filter_by(email=email.data).first()
        if user and user.id != self.user_id:
            raise ValidationError('That email is already in use. Please choose a different one.')
        
    def validate(self, extra_validators=None):
        if not super().validate():
            return False

        role_check = UserRole.query.filter_by(user_id = self.user_id, role_id=self.role.data).first()
        role_object = Role.query.filter_by(name=self.original_role).first()

        if role_check is not None:
            if int(self.role.data) != role_object.id:
                self.role.errors.append('User already has this role.')
                return False
        
        if self.role.data == '1':  # If Student
            # Validate student_number presence and pattern
            if self.user_id is None:
                if not self.student_number.data:
                    self.student_number.errors.append('Student number is required for students.')
                    return False
                if not re.fullmatch(r'\d{8}', self.student_number.data):
                    self.student_number.errors.append('Student number must be exactly 8 digits.')
                    return False
            
            # Validate student_program presence
            if not self.student_program.data or self.student_program.data == '':
                self.student_program.errors.append('Program is required for students.')
                return False
            
            # Validate student_year presence
            if not self.student_year.data or self.student_year.data == '':
                self.student_year.errors.append('Year is required for students.')
                return False
        
        return True