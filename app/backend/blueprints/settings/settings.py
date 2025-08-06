# settings.py (Flask blueprint)

from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from flask_security.utils import hash_password, verify_password
from app.extensions import db
from flask import send_file, abort
from io import BytesIO
from app.models import User, ActionType
from app.backend.blueprints.admin.admin import log_action
import re
from datetime import datetime
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Vancouver")

settings_bp = Blueprint('settings', __name__)

PASSWORD_REGEX = re.compile(r'(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*\W)')

@settings_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        form_type = request.form.get('form_type')

        if form_type == 'profile_form':
            # Update profile
            first = request.form.get('firstname', '').strip()
            last = request.form.get('lastname', '').strip()
            email = request.form.get('email', '').strip()
            theme = request.form.get('theme', 'Light')

            user = User.query.filter_by(email=email).first()
            if user and user.id != current_user.id:
                flash('Email is already in use. Please use a different one.', 'error')
                return redirect(url_for('settings.settings'))

            profile_photo = request.files.get('profile_photo')
            
            MAX_FILE_SIZE_MB = 2  # 2 MB
            ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png', 'image/jpg'}

            if profile_photo and profile_photo.filename:
                if profile_photo.mimetype not in ALLOWED_MIME_TYPES:
                    flash('Invalid file type. Only JPG, PNG, and JPG are allowed.', 'error')
                    return redirect(url_for('settings.settings'))

                profile_photo.seek(0, 2)
                file_size = profile_photo.tell()
                profile_photo.seek(0)

                if file_size > MAX_FILE_SIZE_MB * 1024 * 1024:
                    flash(f'File too large. Maximum size is {MAX_FILE_SIZE_MB}MB.', 'error')
                    return redirect(url_for('settings.settings'))

                current_user.profile_picture_data = profile_photo.read()
                current_user.profile_picture_mimetype = profile_photo.mimetype

            current_user.firstname = first
            current_user.lastname = last
            current_user.email = email
            current_user.theme = theme

            db.session.commit()
            flash('Profile updated successfully.', 'success')
            log_action(
                current_user.id,
                datetime.now(PACIFIC),
                ActionType.UPDATE_ACCOUNT,
                f"User \"ID{current_user.id} {current_user.firstname} {current_user.lastname}\" 's account information is updated."
            )
            return redirect(url_for('settings.settings'))

        elif form_type == 'password_form':
            # Password update
            old = request.form.get('old_password')
            new = request.form.get('new_password')
            confirm = request.form.get('confirm_password')
            errors = []
            if not current_user.password:
                errors.append("Stored password is missing or invalid.")
            elif not verify_password(old, current_user.password):
                errors.append("Old password incorrect.")
            elif old == new:
                errors.append("New password cannot be the same as the old password.")
            elif new != confirm:
                errors.append("New passwords do not match.")
            elif len(new) < 8:
                errors.append("Password must be at least 8 characters long.")
            elif not PASSWORD_REGEX.match(new):
                errors.append("Password must contain at least one digit, one lowercase letter, one uppercase letter, and one special character.")

            if errors:
                for e in errors:
                    flash(e, 'error')
                return redirect(url_for('settings.settings'))

            current_user.password = hash_password(new)
            db.session.commit()
            flash('Password changed successfully.', 'success')
            log_action(
                current_user.id,
                datetime.now(PACIFIC),
                ActionType.UPDATE_ACCOUNT,
                f"User \"ID{current_user.id} {current_user.firstname} {current_user.lastname}\" 's account information is updated."
            )
            return redirect(url_for('settings.settings'))

    return render_template('settings.html', user=current_user)


@settings_bp.route('/user_profile_pic/<int:user_id>')
@login_required
def user_profile_pic(user_id):
    user = User.query.get(user_id)
    # if user:
    #     print(f"User found: {user.email}")
    # else:
    #     print("User not found")
    if user and user.profile_picture_data:
        return send_file(
            BytesIO(user.profile_picture_data),
            mimetype='image/png'
        )
    else:
        print("No picture found, aborting")
        abort(404)
