from flask_security.forms import ResetPasswordForm
from wtforms.validators import Regexp, Length

class ExtendedResetForm(ResetPasswordForm):
    
    password = ResetPasswordForm.password

    new_password_validators = [
        Length(min=8, max=64, message="Password must be at least 8 characters."),
        Regexp(r'(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*\W)',message="Password must contain at least one digit, one lowercase letter, one uppercase letter, and one special character."),
    ]
    password.kwargs['validators'].extend(new_password_validators)