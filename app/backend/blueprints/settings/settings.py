# settings.py (Flask blueprint)

from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from flask_security.utils import hash_password, verify_password
from app.extensions import db
from flask import send_file, abort
from io import BytesIO
from app.models import User
import re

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
            if profile_photo and profile_photo.filename:
                current_user.profile_picture_data = profile_photo.read()
                current_user.profile_picture_mimetype = profile_photo.mimetype

            current_user.firstname = first
            current_user.lastname = last
            current_user.email = email
            current_user.theme = theme

            db.session.commit()
            flash('Profile updated successfully.', 'success')
            return redirect(url_for('settings.settings'))

        elif form_type == 'password_form':
            # Password update
            old = request.form.get('old_password')
            new = request.form.get('new_password')
            confirm = request.form.get('confirm_password')

            if old == new:
                flash('New password cannot be the same as the old password.', 'error')
                return redirect(url_for('settings.settings'))

            if not current_user.password:
                flash('Stored password is missing or invalid.', 'error')
                return redirect(url_for('settings.settings'))

            if not verify_password(old, current_user.password):
                flash('Old password incorrect.', 'error')
                return redirect(url_for('settings.settings'))

            if new != confirm:
                flash('New passwords do not match.', 'error')
                return redirect(url_for('settings.settings'))
            
            if not PASSWORD_REGEX.match(new):
                flash("Password must contain at least one digit, one lowercase letter, one uppercase letter, and one special character.", 'error')
                return redirect(url_for('settings.settings'))

            current_user.password = hash_password(new)
            db.session.commit()
            flash('Password changed successfully.', 'success')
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
