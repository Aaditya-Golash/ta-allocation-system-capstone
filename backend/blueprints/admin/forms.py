from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, EmailField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length
from app.models import User, RoleEnum

class CreateUserForm(FlaskForm):
    firstname = StringField('First Name', validators=[DataRequired()])
    lastname = StringField('Last Name', validators=[DataRequired()])
    
    email = EmailField('Email', validators=[DataRequired(), Email()])
    confirm_email = EmailField('Confirm Email', validators=[DataRequired(), EqualTo('email', message='Emails must match.')])
    
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8, message='Password must be at least 8 characters long.')])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match.')])
    
    role = SelectField('Role', choices=[(role.name, role.value) for role in RoleEnum], validators=[DataRequired()])
    
    submit = SubmitField('Create User')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is already in use. Please choose a different one.')