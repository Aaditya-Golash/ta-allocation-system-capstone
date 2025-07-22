from flask_security.forms import ResetPasswordForm
from wtforms import PasswordField
from wtforms.validators import DataRequired, Regexp, Length, EqualTo
from .validators.validators import new_password_required

class ExtendedResetForm(ResetPasswordForm):
    
    password = PasswordField('Password', validators=[
            DataRequired(message="You must create a password."),
            Regexp(r'(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*\W)',message="Password must contain at least one digit, one lowercase letter, one uppercase letter, and one special character."),
            Length(min=8, max=64, message="Password must be at least 8 characters."),
            new_password_required
        ])

    password_confirm = PasswordField('Confirm Password', validators=[
        DataRequired(message="You must confirm your password."),
        EqualTo('password', message="Passwords must match")
    ])
