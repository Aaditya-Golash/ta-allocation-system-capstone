from flask_security.forms import LoginForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Email, ValidationError

class ExtendedLoginForm(LoginForm):
    email = StringField('Email', [
        DataRequired(message="Email is required"),
        Email(message="Invalid email format")
    ])
    
    password = PasswordField('Password', [
        DataRequired(message="Password is required")
    ])

    def validate_email(self, field):
        # Strip whitespace from email
        if field.data:
            field.data = field.data.strip()
        
        if not field.data:
            raise ValidationError("Email is required")

    def validate_password(self, field):
        # Strip whitespace from password
        if field.data:
            field.data = field.data.strip()
        
        if not field.data:
            raise ValidationError("Password is required") 