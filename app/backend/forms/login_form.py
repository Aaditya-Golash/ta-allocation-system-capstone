from wtforms import Form, StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, ValidationError

class ExtendedLoginForm(Form):
    email = StringField('Email', [
        DataRequired(message="Email is required"),
        Email(message="Invalid email format")
    ])
    
    password = PasswordField('Password', [
        DataRequired(message="Password is required")
    ])
    
    remember = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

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