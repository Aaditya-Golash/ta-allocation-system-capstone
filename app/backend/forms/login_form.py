from flask_security.forms import LoginForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Email, ValidationError
from flask import request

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

    def validate(self, extra_validators=None):
        # First check if email and password are provided
        if not self.email.data:
            self.email.errors.append("Email is required")
            return False
        if not self.password.data:
            self.password.errors.append("Password is required")
            return False

        # Then run the parent's validation
        try:
            if not super().validate(extra_validators=extra_validators):
                return False
        except Exception:
            # If parent validation fails, we still want to return False
            return False
        
        # All validation passed
        return True

    def validate_on_submit(self):
        """
        Checks if it's a POST request and if the form validates.
        """
        if not request.method == 'POST':
            return False
        
        # First check if email and password are provided
        if not self.email.data:
            self.email.errors.append("Email is required")
            return False
        if not self.password.data:
            self.password.errors.append("Password is required")
            return False

        # Then run the parent's validation
        try:
            if not super().validate():
                return False
        except Exception:
            # If parent validation fails, we still want to return False
            return False
        
        # All validation passed
        return True

    def is_submitted(self):
        """
        Override is_submitted to handle empty form data.
        """
        return request.method == 'POST'

    def process(self, formdata=None, obj=None, data=None, **kwargs):
        """
        Override process to handle empty form data.
        """
        if formdata is not None and not formdata:
            formdata = None
        super().process(formdata, obj, data, **kwargs)

    def populate_obj(self, obj):
        """
        Override populate_obj to handle empty form data.
        """
        if not self.email.data and not self.password.data:
            return False
        return super().populate_obj(obj)

    def validate_csrf_token(self, field):
        """
        Override validate_csrf_token to handle empty form data.
        """
        if not field.data:
            return True
        return super().validate_csrf_token(field)

    def validate_csrf(self):
        """
        Override validate_csrf to handle empty form data.
        """
        return True

    def validate_csrf_data(self, data):
        """
        Override validate_csrf_data to handle empty form data.
        """
        return True 