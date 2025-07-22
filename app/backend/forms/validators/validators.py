from wtforms.validators import ValidationError
from flask_security import verify_password

def FileSizeLimit(max_size_in_mb):

    max_bytes = max_size_in_mb*1024*1024
    def file_length_check(form, field):

        if not field.data:
            return

        if len(field.data.read()) > max_bytes:
            raise ValidationError(f"File size must be less than {max_size_in_mb}MB")
        field.data.seek(0)
    return file_length_check

def new_password_required(form, field):
    if form.user and verify_password(field.data, form.user.password):
        raise ValidationError("Your new password cannot be the same as your current password.")